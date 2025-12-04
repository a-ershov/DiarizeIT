"""Tests for the CLI."""

import subprocess
import sys

from typer.testing import CliRunner

from diarizeit import __version__
from diarizeit.cli import app

runner = CliRunner()


def test_import() -> None:
    """Test that the package can be imported."""
    import diarizeit

    assert diarizeit.__version__ == __version__


def test_version_option() -> None:
    """Test --version flag."""
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.stdout


def test_help_option() -> None:
    """Test --help flag."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "transcription" in result.stdout.lower() or "diarization" in result.stdout.lower()


def test_transcribe_redirects_to_process() -> None:
    """Test that transcribe command redirects to process command."""
    result = runner.invoke(app, ["transcribe", "--input", "test.wav"])
    assert result.exit_code == 1
    assert "process" in result.stdout.lower()


def test_diarize_redirects_to_process() -> None:
    """Test that diarize command redirects to process command."""
    result = runner.invoke(app, ["diarize", "--input", "test.wav"])
    assert result.exit_code == 1
    assert "process" in result.stdout.lower()


def test_process_file_not_found() -> None:
    """Test that process command handles missing file."""
    result = runner.invoke(app, ["process", "nonexistent.wav"])
    assert result.exit_code == 1
    assert "not found" in result.stdout.lower() or "error" in result.stdout.lower()


def test_cli_entry_point() -> None:
    """Test that CLI can be invoked via subprocess."""
    result = subprocess.run(
        [sys.executable, "-m", "diarizeit.cli", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
