"""Custom exceptions for diarize-it."""


class DiarizeItError(Exception):
    """Base exception for diarize-it."""


class AudioLoadError(DiarizeItError):
    """Failed to load audio file."""


class TranscriptionError(DiarizeItError):
    """Transcription failed."""


class DiarizationError(DiarizeItError):
    """Diarization failed."""


class AlignmentError(DiarizeItError):
    """Segment alignment failed."""


class ModelNotFoundError(DiarizeItError):
    """Requested model not available."""
