"""Combined transcription and diarization pipeline."""

import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from diarizeit.backends.base import Diarizer, Transcriber
from diarizeit.backends.diarization.pyannote import PyAnnoteDiarizer
from diarizeit.backends.transcription.parakeet import ParakeetTranscriber
from diarizeit.config import Settings
from diarizeit.core.alignment import AlignedResult, align_segments
from diarizeit.core.diarize import DiarizationResult
from diarizeit.core.transcribe import TranscriptionResult


@dataclass
class PipelineTimings:
    """Timing information for each pipeline stage in seconds."""

    transcription: float
    diarization: float
    alignment: float
    total: float


@dataclass
class PipelineResult:
    """Combined result of transcription and diarization."""

    transcription: TranscriptionResult
    diarization: DiarizationResult
    aligned: AlignedResult
    timings: PipelineTimings


def create_transcriber(settings: Settings) -> Transcriber:
    """
    Create transcriber based on settings.

    Args:
        settings: Application settings.

    Returns:
        Transcriber instance.
    """
    if settings.transcription_backend == "whisper":
        from diarizeit.backends.transcription.whisper import WhisperTranscriber

        return WhisperTranscriber(settings.transcription_model)

    return ParakeetTranscriber(settings.transcription_model)


def create_diarizer(settings: Settings) -> Diarizer:
    """
    Create diarizer based on settings.

    Args:
        settings: Application settings.

    Returns:
        Diarizer instance.
    """
    return PyAnnoteDiarizer(
        pipeline_name=settings.diarization_model,
        hf_token=settings.hf_token,
    )


def process_audio(
    audio_path: Path,
    settings: Settings,
    *,
    progress_callback: Callable[[str], None] | None = None,
) -> PipelineResult:
    """
    Process an audio file with transcription and diarization.

    Pipeline:
    1. Transcribe audio to text with timestamps
    2. Diarize audio to identify speaker segments
    3. Align transcription segments with speaker segments

    Args:
        audio_path: Path to the audio file.
        settings: Application settings.
        progress_callback: Optional callback for progress updates.

    Returns:
        PipelineResult with transcription, diarization, and aligned segments.
    """
    start_total = time.perf_counter()

    transcriber = create_transcriber(settings)
    diarizer = create_diarizer(settings)

    # Step 1: Transcribe
    if progress_callback:
        progress_callback(f"Transcribing with {transcriber.name}...")
    start = time.perf_counter()
    transcription = transcriber.transcribe(audio_path)
    time_transcription = time.perf_counter() - start

    # Step 2: Diarize
    if progress_callback:
        progress_callback(f"Diarizing with {diarizer.name}...")
    start = time.perf_counter()
    diarization = diarizer.diarize(
        audio_path,
        min_speakers=settings.min_speakers,
        max_speakers=settings.max_speakers,
        num_speakers=settings.num_speakers,
    )
    time_diarization = time.perf_counter() - start

    # Step 3: Align
    if progress_callback:
        progress_callback("Aligning segments...")
    start = time.perf_counter()
    aligned = align_segments(
        transcription,
        diarization,
        merge_same_speaker=settings.merge_segments,
        max_gap_to_merge=settings.max_gap_to_merge,
    )
    time_alignment = time.perf_counter() - start

    timings = PipelineTimings(
        transcription=time_transcription,
        diarization=time_diarization,
        alignment=time_alignment,
        total=time.perf_counter() - start_total,
    )

    return PipelineResult(
        transcription=transcription,
        diarization=diarization,
        aligned=aligned,
        timings=timings,
    )
