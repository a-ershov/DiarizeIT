"""Command-line interface for diarize-it."""

from pathlib import Path
from typing import Annotated

import typer
from rich import print as rprint
from rich.progress import Progress, SpinnerColumn, TextColumn

from diarizeit import __version__
from diarizeit.config import Settings
from diarizeit.core.pipeline import process_audio
from diarizeit.output import get_formatter

app = typer.Typer(
    name="diarize-it",
    help="CLI utility for audio transcription and diarization.",
    add_completion=False,
)


def version_callback(value: bool) -> None:
    """Print version and exit."""
    if value:
        rprint(f"diarize-it version {__version__}")
        raise typer.Exit()


@app.callback()
def callback(
    version: Annotated[
        bool | None,
        typer.Option(
            "--version",
            "-v",
            help="Show version and exit.",
            callback=version_callback,
            is_eager=True,
        ),
    ] = None,
) -> None:
    """diarize-it: Audio transcription and diarization CLI."""
    pass


def main() -> None:
    """Entry point for the CLI."""
    app()


@app.command()
def process(
    input_path: Annotated[
        Path,
        typer.Argument(
            help="Path to the audio file to process (.wav, .mp3).",
        ),
    ],
    output: Annotated[
        Path | None,
        typer.Option(
            "--output",
            "-o",
            help="Output file path. Defaults to input filename with new extension.",
        ),
    ] = None,
    format_: Annotated[
        str,
        typer.Option(
            "--format",
            "-f",
            help="Output format: txt, json, or srt.",
        ),
    ] = "txt",
    transcriber: Annotated[
        str,
        typer.Option(
            "--transcriber",
            "-t",
            help="Transcription backend: parakeet (25 European languages) or whisper (100+ languages).",
        ),
    ] = "parakeet",
    min_speakers: Annotated[
        int | None,
        typer.Option(
            "--min-speakers",
            help="Minimum expected number of speakers.",
        ),
    ] = None,
    max_speakers: Annotated[
        int | None,
        typer.Option(
            "--max-speakers",
            help="Maximum expected number of speakers.",
        ),
    ] = None,
    num_speakers: Annotated[
        int | None,
        typer.Option(
            "--num-speakers",
            help="Exact number of speakers (overrides min/max).",
        ),
    ] = None,
    no_merge: Annotated[
        bool,
        typer.Option(
            "--no-merge",
            help="Don't merge consecutive segments from the same speaker.",
        ),
    ] = False,
) -> None:
    """
    Process an audio file with transcription and diarization.

    Example usage:
        diarize-it process recording.wav
        diarize-it process meeting.mp3 -f json -o transcript.json
        diarize-it process interview.wav -f srt --max-speakers 2
    """
    # Validate input file
    if not input_path.exists():
        rprint(f"[red]Error: File not found: {input_path}[/red]")
        raise typer.Exit(code=1)

    if input_path.suffix.lower() not in {".wav", ".mp3", ".m4a", ".flac", ".ogg"}:
        rprint(f"[yellow]Warning: Unsupported file format: {input_path.suffix}[/yellow]")

    # Validate format
    try:
        formatter = get_formatter(format_)
    except ValueError as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(code=1) from e

    # Determine output path
    if output is None:
        output = input_path.with_suffix(formatter.extension)

    # Create settings
    settings = Settings(
        transcription_backend=transcriber,
        output_format=format_,
        min_speakers=min_speakers,
        max_speakers=max_speakers,
        num_speakers=num_speakers,
        merge_segments=not no_merge,
    )

    rprint(f"[bold]Processing:[/bold] {input_path}")
    rprint(f"[dim]Transcriber: {transcriber}[/dim]")
    rprint(f"[dim]Output format: {format_}[/dim]")
    rprint()

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
        ) as progress:
            task = progress.add_task("Initializing...", total=None)

            def update_progress(msg: str) -> None:
                progress.update(task, description=msg)

            result = process_audio(input_path, settings, progress_callback=update_progress)

            progress.update(task, description="Writing output...")

        # Write output
        formatter.write(result.aligned, output)

        rprint()
        rprint(f"[green]Output written to:[/green] {output}")
        rprint(f"[dim]Duration: {result.aligned.duration:.1f}s[/dim]")
        rprint(f"[dim]Speakers found: {len(result.diarization.speakers)}[/dim]")
        rprint(f"[dim]Segments: {len(result.aligned.segments)}[/dim]")
        rprint(f"[dim]Timings:[/dim]")
        rprint(f"[dim]  Transcription: {result.timings.transcription:.1f}s[/dim]")
        rprint(f"[dim]  Diarization:   {result.timings.diarization:.1f}s[/dim]")
        rprint(f"[dim]  Alignment:     {result.timings.alignment:.2f}s[/dim]")
        rprint(f"[dim]  Total:         {result.timings.total:.1f}s[/dim]")

    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(code=1) from e


@app.command()
def transcribe(
    input_path: Annotated[
        Path,
        typer.Option(
            "--input",
            "-i",
            help="Path to the audio file to transcribe.",
            exists=False,
        ),
    ],
    output: Annotated[  # noqa: ARG001
        Path | None,
        typer.Option(
            "--output",
            "-o",
            help="Path for the output file.",
        ),
    ] = None,
) -> None:
    """Transcribe an audio file to text (without diarization)."""
    _ = output  # Unused, kept for CLI compatibility
    rprint("[yellow]Use 'diarize-it process' command instead.[/yellow]")
    rprint(f"Example: diarize-it process {input_path}")
    raise typer.Exit(code=1)


@app.command()
def diarize(
    input_path: Annotated[
        Path,
        typer.Option(
            "--input",
            "-i",
            help="Path to the audio file to diarize.",
            exists=False,
        ),
    ],
) -> None:
    """Identify speakers in an audio file (without transcription)."""
    rprint("[yellow]Use 'diarize-it process' command instead.[/yellow]")
    rprint(f"Example: diarize-it process {input_path}")
    raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
