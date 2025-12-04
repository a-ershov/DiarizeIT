"""Audio transcription functionality."""

from dataclasses import dataclass
from pathlib import Path


@dataclass
class TranscriptionResult:
    """Result of audio transcription."""

    text: str
    segments: list[dict[str, str | float]]  # List of {start, end, text} segments
    language: str
    duration: float


def transcribe_audio(
    audio_path: Path,
    *,
    model_name: str = "parakeet-mlx",
    language: str | None = None,
) -> TranscriptionResult:
    """
    Transcribe an audio file to text.

    Args:
        audio_path: Path to the audio file.
        model_name: Name of the transcription model to use.
        language: Language code (e.g., 'en', 'ru'). Auto-detected if None.

    Returns:
        TranscriptionResult with transcribed text and metadata.

    Raises:
        NotImplementedError: Transcription is not yet implemented.
    """
    raise NotImplementedError("Transcription functionality not yet implemented.")
