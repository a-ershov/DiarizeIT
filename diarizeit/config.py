"""Configuration settings for diarize-it."""

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Settings:
    """Application settings."""

    # Transcription settings
    transcription_backend: str = "parakeet"  # "parakeet" or "whisper"
    transcription_model: str | None = None  # None = use backend default

    # Diarization settings
    diarization_model: str = "pyannote/speaker-diarization-community-1"
    hf_token: str | None = field(default_factory=lambda: os.environ.get("HF_TOKEN"))
    min_speakers: int | None = None
    max_speakers: int | None = None
    num_speakers: int | None = None

    # Alignment settings
    merge_segments: bool = True
    max_gap_to_merge: float = 1.0

    # Paths
    cache_dir: Path = field(default_factory=lambda: Path.home() / ".cache" / "diarize-it")
    temp_dir: Path = field(default_factory=lambda: Path("/tmp") / "diarize-it")

    # Audio settings
    sample_rate: int = 16000

    # Output settings
    output_format: str = "txt"  # txt, json, srt

    def ensure_dirs(self) -> None:
        """Create necessary directories if they don't exist."""
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)


# Default settings instance
settings = Settings()
