"""Parakeet-MLX transcription backend."""

from pathlib import Path
from typing import Any

from diarizeit.core.transcribe import TranscriptionResult
from diarizeit.exceptions import ModelNotFoundError, TranscriptionError


class ParakeetTranscriber:
    """
    Parakeet-MLX transcription backend.

    Uses NVIDIA's Parakeet ASR model optimized for Apple Silicon via MLX.
    Supports 25 European languages with automatic language detection.
    """

    DEFAULT_MODEL = "mlx-community/parakeet-tdt-0.6b-v3"

    def __init__(self, model_name: str | None = None) -> None:
        """
        Initialize the Parakeet transcriber.

        Args:
            model_name: HuggingFace model name. Defaults to parakeet-tdt-0.6b-v3.
        """
        self.model_name = model_name or self.DEFAULT_MODEL
        self._model: Any = None

    @property
    def name(self) -> str:
        """Backend name for display."""
        return f"parakeet-mlx ({self.model_name})"

    def _load_model(self) -> Any:
        """Lazy load the model."""
        if self._model is None:
            try:
                from parakeet_mlx import from_pretrained
            except ImportError as e:
                raise ModelNotFoundError(
                    "parakeet-mlx is not installed. Install with: pip install parakeet-mlx"
                ) from e

            try:
                self._model = from_pretrained(self.model_name)
            except Exception as e:
                raise ModelNotFoundError(f"Failed to load model {self.model_name}: {e}") from e

        return self._model

    def transcribe(
        self,
        audio_path: Path,
        *,
        language: str | None = None,  # noqa: ARG002 - Parakeet auto-detects
    ) -> TranscriptionResult:
        """
        Transcribe audio to text with timestamps.

        Args:
            audio_path: Path to the audio file.
            language: Language code (ignored - Parakeet auto-detects).

        Returns:
            TranscriptionResult with transcribed text and segments.

        Raises:
            TranscriptionError: If transcription fails.
        """
        try:
            model = self._load_model()
            # Use chunked processing for long audio files to avoid GPU memory issues
            # Process in 60-second chunks with 15-second overlap
            result = model.transcribe(str(audio_path), chunk_duration=60.0, overlap_duration=15.0)

            # Convert Parakeet result to TranscriptionResult
            segments: list[dict[str, str | float]] = []

            for sentence in result.sentences:
                words = []
                if hasattr(sentence, "tokens"):
                    words = [
                        {"start": w.start, "end": w.end, "word": w.text} for w in sentence.tokens
                    ]

                segments.append(
                    {
                        "start": sentence.start,
                        "end": sentence.end,
                        "text": sentence.text,
                        "words": words,
                    }
                )

            # Calculate duration from last segment
            duration = result.sentences[-1].end if result.sentences else 0.0

            return TranscriptionResult(
                text=result.text,
                segments=segments,
                language="auto",  # Parakeet auto-detects
                duration=duration,
            )

        except (ModelNotFoundError, TranscriptionError):
            raise
        except Exception as e:
            raise TranscriptionError(f"Transcription failed: {e}") from e
