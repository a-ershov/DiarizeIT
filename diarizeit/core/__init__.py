"""Core functionality for diarize-it."""

from diarizeit.core.alignment import AlignedResult, AlignedSegment, align_segments
from diarizeit.core.diarize import DiarizationResult, DiarizationSegment, Speaker, diarize_audio
from diarizeit.core.pipeline import PipelineResult, process_audio
from diarizeit.core.transcribe import TranscriptionResult, transcribe_audio

__all__ = [
    # Transcription
    "TranscriptionResult",
    "transcribe_audio",
    # Diarization
    "Speaker",
    "DiarizationSegment",
    "DiarizationResult",
    "diarize_audio",
    # Alignment
    "AlignedSegment",
    "AlignedResult",
    "align_segments",
    # Pipeline
    "PipelineResult",
    "process_audio",
]
