"""Plain text output formatter."""

from diarizeit.core.alignment import AlignedResult
from diarizeit.output.base import OutputFormatter


class TextFormatter(OutputFormatter):
    """Plain text output with speaker labels and timestamps."""

    @property
    def extension(self) -> str:
        """File extension for this format."""
        return ".txt"

    def format(self, result: AlignedResult) -> str:
        """
        Format aligned result to plain text.

        Format:
        [00:00:00.00 --> 00:00:05.23] Speaker 1:
        Hello, how are you?

        Args:
            result: AlignedResult to format.

        Returns:
            Formatted plain text string.
        """
        lines: list[str] = []

        for seg in result.segments:
            timestamp = self._format_timestamp(seg.start, seg.end)
            lines.append(f"[{timestamp}] {seg.speaker.label}:")
            lines.append(seg.text.strip())
            lines.append("")

        return "\n".join(lines)

    def _format_timestamp(self, start: float, end: float) -> str:
        """Format start and end times as timestamp range."""
        return f"{self._seconds_to_time(start)} --> {self._seconds_to_time(end)}"

    def _seconds_to_time(self, seconds: float) -> str:
        """Convert seconds to HH:MM:SS.ms format."""
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = seconds % 60
        return f"{h:02d}:{m:02d}:{s:05.2f}"
