"""Abstract base class for output formatters."""

from abc import ABC, abstractmethod
from pathlib import Path

from diarizeit.core.alignment import AlignedResult


class OutputFormatter(ABC):
    """Abstract base class for output formatters."""

    @property
    @abstractmethod
    def extension(self) -> str:
        """File extension for this format (including dot)."""
        ...

    @abstractmethod
    def format(self, result: AlignedResult) -> str:
        """
        Format aligned result to string.

        Args:
            result: AlignedResult to format.

        Returns:
            Formatted string.
        """
        ...

    def write(self, result: AlignedResult, path: Path) -> None:
        """
        Write formatted result to file.

        Args:
            result: AlignedResult to format and write.
            path: Output file path.
        """
        content = self.format(result)
        path.write_text(content, encoding="utf-8")
