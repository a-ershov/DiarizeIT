"""JSON output formatter."""

import json

from diarizeit.core.alignment import AlignedResult
from diarizeit.output.base import OutputFormatter


class JsonFormatter(OutputFormatter):
    """JSON output with full metadata."""

    @property
    def extension(self) -> str:
        """File extension for this format."""
        return ".json"

    def format(self, result: AlignedResult) -> str:
        """
        Format aligned result to JSON.

        Args:
            result: AlignedResult to format.

        Returns:
            Formatted JSON string.
        """
        data = {
            "duration": result.duration,
            "speakers": [{"id": s.id, "label": s.label} for s in result.speakers],
            "segments": [
                {
                    "start": seg.start,
                    "end": seg.end,
                    "text": seg.text,
                    "speaker_id": seg.speaker.id,
                    "speaker_label": seg.speaker.label,
                    "confidence": round(seg.confidence, 3),
                }
                for seg in result.segments
            ],
        }

        return json.dumps(data, indent=2, ensure_ascii=False)
