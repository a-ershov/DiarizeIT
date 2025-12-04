"""MLX-Whisper transcription backend (fallback for non-European languages)."""

from pathlib import Path
from typing import Any

from diarizeit.core.transcribe import TranscriptionResult
from diarizeit.exceptions import ModelNotFoundError, TranscriptionError


class WhisperTranscriber:
    """
    MLX-Whisper transcription backend.

    Fallback transcriber for languages not supported by Parakeet.
    Supports 100+ languages via OpenAI's Whisper model.
    """

    DEFAULT_MODEL = "mlx-community/whisper-large-v3-turbo"

    def __init__(self, model_name: str | None = None) -> None:
        """
        Initialize the Whisper transcriber.

        Args:
            model_name: HuggingFace model name. Defaults to whisper-large-v3-turbo.
        """
        self.model_name = model_name or self.DEFAULT_MODEL

    @property
    def name(self) -> str:
        """Backend name for display."""
        return f"mlx-whisper ({self.model_name})"

    def transcribe(
        self,
        audio_path: Path,
        *,
        language: str | None = None,
    ) -> TranscriptionResult:
        """
        Transcribe audio to text with timestamps.

        Args:
            audio_path: Path to the audio file.
            language: Language code (e.g., 'en', 'ru'). Auto-detected if None.

        Returns:
            TranscriptionResult with transcribed text and segments.

        Raises:
            TranscriptionError: If transcription fails.
            ModelNotFoundError: If mlx-whisper is not installed.
        """
        try:
            import mlx_whisper
        except ImportError as e:
            raise ModelNotFoundError(
                "mlx-whisper is not installed. Install with: pip install mlx-whisper"
            ) from e

        try:
            result: dict[str, Any] = mlx_whisper.transcribe(
                str(audio_path),
                path_or_hf_repo=self.model_name,
                language=language,
                word_timestamps=True,
            )

            segments: list[dict[str, str | float]] = []

            for seg in result.get("segments", []):
                words = []
                for w in seg.get("words", []):
                    words.append(
                        {
                            "start": w.get("start", 0.0),
                            "end": w.get("end", 0.0),
                            "word": w.get("word", ""),
                        }
                    )

                segments.append(
                    {
                        "start": seg.get("start", 0.0),
                        "end": seg.get("end", 0.0),
                        "text": seg.get("text", ""),
                        "words": words,
                    }
                )

            # Calculate duration from last segment
            duration = segments[-1]["end"] if segments else 0.0

            return TranscriptionResult(
                text=result.get("text", ""),
                segments=segments,
                language=result.get("language", language or "auto"),
                duration=float(duration),
            )

        except ModelNotFoundError:
            raise
        except Exception as e:
            raise TranscriptionError(f"Transcription failed: {e}") from e
