"""pyannote.audio diarization backend."""

import os
from pathlib import Path
from typing import Any

from diarizeit.core.diarize import DiarizationResult, DiarizationSegment, Speaker
from diarizeit.exceptions import DiarizationError, ModelNotFoundError


class PyAnnoteDiarizer:
    """
    pyannote.audio diarization backend.

    Uses state-of-the-art speaker diarization from pyannote.audio.
    Requires a HuggingFace token for model access.
    """

    DEFAULT_PIPELINE = "pyannote/speaker-diarization-community-1"

    def __init__(
        self,
        pipeline_name: str | None = None,
        hf_token: str | None = None,
    ) -> None:
        """
        Initialize the pyannote diarizer.

        Args:
            pipeline_name: pyannote pipeline name. Defaults to community-1.
            hf_token: HuggingFace token. Falls back to HF_TOKEN env variable.
        """
        self.pipeline_name = pipeline_name or self.DEFAULT_PIPELINE
        self.hf_token = hf_token or os.environ.get("HF_TOKEN")
        self._pipeline: Any = None

    @property
    def name(self) -> str:
        """Backend name for display."""
        return f"pyannote ({self.pipeline_name})"

    def _load_pipeline(self) -> Any:
        """Lazy load the diarization pipeline."""
        if self._pipeline is None:
            if not self.hf_token:
                raise ModelNotFoundError(
                    "HuggingFace token required for pyannote.audio. "
                    "Set HF_TOKEN environment variable or pass hf_token parameter. "
                    "Get your token at: https://huggingface.co/settings/tokens"
                )

            try:
                from pyannote.audio import Pipeline
            except ImportError as e:
                raise ModelNotFoundError(
                    "pyannote.audio is not installed. Install with: pip install pyannote.audio"
                ) from e

            try:
                # Fix for PyTorch 2.6+ weights_only security change
                # Register pyannote and omegaconf classes as safe for unpickling
                import torch

                safe_globals = []
                try:
                    from pyannote.audio.core.task import Problem, Resolution, Specifications

                    safe_globals.extend([Problem, Resolution, Specifications])
                except ImportError:
                    pass

                try:
                    from omegaconf import DictConfig, ListConfig

                    safe_globals.extend([ListConfig, DictConfig])
                except ImportError:
                    pass

                if safe_globals and hasattr(torch.serialization, "add_safe_globals"):
                    torch.serialization.add_safe_globals(safe_globals)

                self._pipeline = Pipeline.from_pretrained(
                    self.pipeline_name,
                    token=self.hf_token,
                )

                # Use MPS (Metal) if available on Apple Silicon
                try:
                    import torch

                    if torch.backends.mps.is_available():
                        self._pipeline.to(torch.device("mps"))
                except Exception:
                    pass  # Fall back to CPU if MPS fails

            except Exception as e:
                raise ModelNotFoundError(
                    f"Failed to load pipeline {self.pipeline_name}: {e}"
                ) from e

        return self._pipeline

    def diarize(
        self,
        audio_path: Path,
        *,
        min_speakers: int | None = None,
        max_speakers: int | None = None,
        num_speakers: int | None = None,
    ) -> DiarizationResult:
        """
        Identify speakers in audio.

        Args:
            audio_path: Path to the audio file.
            min_speakers: Minimum expected number of speakers.
            max_speakers: Maximum expected number of speakers.
            num_speakers: Exact number of speakers (overrides min/max).

        Returns:
            DiarizationResult with identified speakers and segments.

        Raises:
            DiarizationError: If diarization fails.
        """
        try:
            pipeline = self._load_pipeline()

            # Build kwargs for pipeline
            kwargs: dict[str, int] = {}
            if num_speakers is not None:
                kwargs["num_speakers"] = num_speakers
            else:
                if min_speakers is not None:
                    kwargs["min_speakers"] = min_speakers
                if max_speakers is not None:
                    kwargs["max_speakers"] = max_speakers

            # Load audio with torchaudio to avoid sample rate issues
            # pyannote expects 16kHz mono audio
            import torch
            import torchaudio

            waveform, sample_rate = torchaudio.load(str(audio_path))

            # Resample to 16kHz if needed
            if sample_rate != 16000:
                resampler = torchaudio.transforms.Resample(sample_rate, 16000)
                waveform = resampler(waveform)
                sample_rate = 16000

            # Convert to mono if stereo
            if waveform.shape[0] > 1:
                waveform = torch.mean(waveform, dim=0, keepdim=True)

            output = pipeline(
                {"waveform": waveform, "sample_rate": sample_rate}, **kwargs
            )

            # pyannote.audio 4.x returns DiarizeOutput, annotation is in .speaker_diarization
            # pyannote.audio 3.x returns Annotation directly
            if hasattr(output, "speaker_diarization"):
                diarization = output.speaker_diarization
            else:
                diarization = output

            # Build speakers and segments from diarization result
            speaker_map: dict[str, Speaker] = {}
            segments: list[DiarizationSegment] = []

            for turn, _, speaker_label in diarization.itertracks(yield_label=True):
                # Create speaker if not seen before
                if speaker_label not in speaker_map:
                    speaker_id = f"SPEAKER_{len(speaker_map):02d}"
                    speaker_map[speaker_label] = Speaker(
                        id=speaker_id,
                        label=f"Speaker {len(speaker_map) + 1}",
                    )

                segments.append(
                    DiarizationSegment(
                        start=turn.start,
                        end=turn.end,
                        speaker=speaker_map[speaker_label],
                    )
                )

            # Calculate duration from last segment
            duration = max(s.end for s in segments) if segments else 0.0

            return DiarizationResult(
                speakers=list(speaker_map.values()),
                segments=segments,
                duration=duration,
            )

        except (ModelNotFoundError, DiarizationError):
            raise
        except Exception as e:
            raise DiarizationError(f"Diarization failed: {e}") from e
