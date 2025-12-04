"""SRT subtitle output formatter."""

from diarizeit.core.alignment import AlignedResult
from diarizeit.output.base import OutputFormatter


class SrtFormatter(OutputFormatter):
    """SRT subtitle format with speaker labels."""

    @property
    def extension(self) -> str:
        """File extension for this format."""
        return ".srt"

    def format(self, result: AlignedResult) -> str:
        """
        Format aligned result to SRT subtitle format.

        Args:
            result: AlignedResult to format.

        Returns:
            Formatted SRT string.
        """
        lines: list[str] = []

        for i, seg in enumerate(result.segments, start=1):
            lines.append(str(i))
            lines.append(f"{self._to_srt_time(seg.start)} --> {self._to_srt_time(seg.end)}")
            lines.append(f"[{seg.speaker.label}] {seg.text.strip()}")
            lines.append("")

        return "\n".join(lines)

    def _to_srt_time(self, seconds: float) -> str:
        """Convert seconds to SRT timestamp format (HH:MM:SS,mmm)."""
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
