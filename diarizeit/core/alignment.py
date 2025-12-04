"""Segment alignment algorithm for matching transcription with diarization."""

from dataclasses import dataclass

from diarizeit.core.diarize import DiarizationResult, DiarizationSegment, Speaker
from diarizeit.core.transcribe import TranscriptionResult
from diarizeit.exceptions import AlignmentError


@dataclass
class AlignedSegment:
    """Transcription segment with speaker assignment."""

    start: float
    end: float
    text: str
    speaker: Speaker
    confidence: float  # Overlap confidence (0.0 - 1.0)


@dataclass
class AlignedResult:
    """Result of alignment between transcription and diarization."""

    segments: list[AlignedSegment]
    speakers: list[Speaker]
    duration: float


def align_segments(
    transcription: TranscriptionResult,
    diarization: DiarizationResult,
    *,
    merge_same_speaker: bool = True,
    max_gap_to_merge: float = 1.0,
) -> AlignedResult:
    """
    Align transcription segments with speaker segments.

    Algorithm:
    1. For each transcription segment, find overlapping diarization segments
    2. Assign speaker with maximum overlap ratio
    3. If no overlap found, assign to nearest speaker
    4. Optionally merge consecutive segments from same speaker

    Args:
        transcription: Transcription result with text segments.
        diarization: Diarization result with speaker segments.
        merge_same_speaker: Merge consecutive segments from same speaker.
        max_gap_to_merge: Maximum gap (seconds) for merging same-speaker segments.

    Returns:
        AlignedResult with speaker-assigned segments.

    Raises:
        AlignmentError: If alignment fails.
    """
    if not transcription.segments:
        return AlignedResult(
            segments=[],
            speakers=diarization.speakers,
            duration=max(transcription.duration, diarization.duration),
        )

    if not diarization.segments:
        # No diarization - assign all to unknown speaker
        unknown_speaker = Speaker(id="SPEAKER_00", label="Speaker 1")
        aligned = [
            AlignedSegment(
                start=float(seg.get("start", 0.0)),
                end=float(seg.get("end", 0.0)),
                text=str(seg.get("text", "")),
                speaker=unknown_speaker,
                confidence=0.0,
            )
            for seg in transcription.segments
        ]
        return AlignedResult(
            segments=aligned,
            speakers=[unknown_speaker],
            duration=transcription.duration,
        )

    try:
        aligned: list[AlignedSegment] = []

        for trans_seg in transcription.segments:
            t_start = float(trans_seg.get("start", 0.0))
            t_end = float(trans_seg.get("end", 0.0))
            t_text = str(trans_seg.get("text", ""))

            # Find best matching speaker based on overlap
            best_speaker = _find_best_speaker(t_start, t_end, diarization.segments)
            trans_duration = t_end - t_start
            overlap = _calculate_best_overlap(t_start, t_end, diarization.segments)
            confidence = overlap / trans_duration if trans_duration > 0 else 0.0

            aligned.append(
                AlignedSegment(
                    start=t_start,
                    end=t_end,
                    text=t_text,
                    speaker=best_speaker,
                    confidence=min(confidence, 1.0),
                )
            )

        # Merge consecutive segments from same speaker
        if merge_same_speaker:
            aligned = _merge_consecutive_segments(aligned, max_gap_to_merge)

        return AlignedResult(
            segments=aligned,
            speakers=diarization.speakers,
            duration=max(transcription.duration, diarization.duration),
        )

    except Exception as e:
        raise AlignmentError(f"Segment alignment failed: {e}") from e


def _calculate_overlap(
    s1_start: float,
    s1_end: float,
    s2_start: float,
    s2_end: float,
) -> float:
    """Calculate overlap duration between two time segments."""
    overlap_start = max(s1_start, s2_start)
    overlap_end = min(s1_end, s2_end)
    return max(0.0, overlap_end - overlap_start)


def _calculate_best_overlap(
    start: float,
    end: float,
    diar_segments: list[DiarizationSegment],
) -> float:
    """Find the best overlap duration across all diarization segments."""
    best_overlap = 0.0
    for diar_seg in diar_segments:
        overlap = _calculate_overlap(start, end, diar_seg.start, diar_seg.end)
        if overlap > best_overlap:
            best_overlap = overlap
    return best_overlap


def _find_best_speaker(
    start: float,
    end: float,
    diar_segments: list[DiarizationSegment],
) -> Speaker:
    """Find the speaker with maximum overlap for a given time range."""
    best_speaker = diar_segments[0].speaker
    best_overlap = 0.0

    for diar_seg in diar_segments:
        overlap = _calculate_overlap(start, end, diar_seg.start, diar_seg.end)
        if overlap > best_overlap:
            best_overlap = overlap
            best_speaker = diar_seg.speaker

    # If no overlap found, find nearest speaker by midpoint
    if best_overlap == 0.0:
        best_speaker = _find_nearest_speaker(start, end, diar_segments)

    return best_speaker


def _find_nearest_speaker(
    start: float,
    end: float,
    segments: list[DiarizationSegment],
) -> Speaker:
    """Find speaker of nearest diarization segment by midpoint distance."""
    mid = (start + end) / 2
    nearest = min(segments, key=lambda s: abs((s.start + s.end) / 2 - mid))
    return nearest.speaker


def _merge_consecutive_segments(
    segments: list[AlignedSegment],
    max_gap: float,
) -> list[AlignedSegment]:
    """Merge consecutive segments from the same speaker."""
    if not segments:
        return segments

    merged: list[AlignedSegment] = []
    current = segments[0]

    for next_seg in segments[1:]:
        gap = next_seg.start - current.end
        same_speaker = current.speaker.id == next_seg.speaker.id

        if same_speaker and gap <= max_gap:
            # Merge segments
            current = AlignedSegment(
                start=current.start,
                end=next_seg.end,
                text=current.text.rstrip() + " " + next_seg.text.lstrip(),
                speaker=current.speaker,
                confidence=(current.confidence + next_seg.confidence) / 2,
            )
        else:
            merged.append(current)
            current = next_seg

    merged.append(current)
    return merged
