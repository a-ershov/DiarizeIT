"""Output formatters for export to various formats."""

from diarizeit.output.base import OutputFormatter
from diarizeit.output.json_fmt import JsonFormatter
from diarizeit.output.md import MarkdownFormatter
from diarizeit.output.srt import SrtFormatter
from diarizeit.output.txt import TextFormatter

__all__ = [
    "OutputFormatter",
    "TextFormatter",
    "JsonFormatter",
    "SrtFormatter",
    "MarkdownFormatter",
    "get_formatter",
]


def get_formatter(format_name: str) -> OutputFormatter:
    """
    Get the appropriate formatter for the given format name.

    Args:
        format_name: Format name ('txt', 'json', or 'srt').

    Returns:
        OutputFormatter instance.

    Raises:
        ValueError: If format is not supported.
    """
    formatters: dict[str, type[OutputFormatter]] = {
        "txt": TextFormatter,
        "json": JsonFormatter,
        "srt": SrtFormatter,
        "md": MarkdownFormatter,
    }

    if format_name not in formatters:
        supported = ", ".join(formatters.keys())
        raise ValueError(f"Unsupported format: {format_name}. Supported: {supported}")

    return formatters[format_name]()
