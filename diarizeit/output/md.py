"""Markdown output formatter."""

from diarizeit.core.alignment import AlignedResult
from diarizeit.output.base import OutputFormatter


class MarkdownFormatter(OutputFormatter):
    """Markdown output optimized for LLM processing."""

    @property
    def extension(self) -> str:
        """File extension for this format."""
        return ".md"

    def format(self, result: AlignedResult) -> str:
        """
        Format aligned result to Markdown.

        Format:
        # Транскрипция

        **Длительность:** 00:05:23
        **Спикеров:** 2

        ---

        [00:00:00.00 → 00:00:05.23] (0.95) Speaker 1: Hello, how are you?

        Args:
            result: AlignedResult to format.

        Returns:
            Formatted Markdown string.
        """
        lines: list[str] = []

        # Header
        lines.append("# Транскрипция")
        lines.append("")
        lines.append(f"**Длительность:** {self._seconds_to_time(result.duration)}")
        lines.append(f"**Спикеров:** {len(result.speakers)}")
        lines.append("")
        lines.append("---")
        lines.append("")

        # Segments
        for seg in result.segments:
            timestamp = self._format_timestamp(seg.start, seg.end)
            confidence = f"({seg.confidence:.2f})"
            lines.append(f"[{timestamp}] {confidence} {seg.speaker.label}: {seg.text.strip()}")
            lines.append("")

        return "\n".join(lines)

    def _format_timestamp(self, start: float, end: float) -> str:
        """Format start and end times as timestamp range."""
        return f"{self._seconds_to_time(start)} → {self._seconds_to_time(end)}"

    def _seconds_to_time(self, seconds: float) -> str:
        """Convert seconds to HH:MM:SS.ms format."""
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = seconds % 60
        return f"{h:02d}:{m:02d}:{s:05.2f}"
