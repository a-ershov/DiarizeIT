"""Protocol definitions for transcription and diarization backends."""

from pathlib import Path
from typing import Protocol, runtime_checkable

from diarizeit.core.diarize import DiarizationResult
from diarizeit.core.transcribe import TranscriptionResult


@runtime_checkable
class Transcriber(Protocol):
    """Protocol for transcription backends."""

    @property
    def name(self) -> str:
        """Backend name for display."""
        ...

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
        """
        ...


@runtime_checkable
class Diarizer(Protocol):
    """Protocol for diarization backends."""

    @property
    def name(self) -> str:
        """Backend name for display."""
        ...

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
        """
        ...
