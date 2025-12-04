"""Audio loading and preprocessing utilities."""

from pathlib import Path

import librosa
import numpy as np
from numpy.typing import NDArray

from diarizeit.exceptions import AudioLoadError


def load_audio(
    path: Path,
    *,
    target_sr: int = 16000,
    mono: bool = True,
) -> tuple[NDArray[np.float32], int]:
    """
    Load and preprocess audio file.

    Args:
        path: Path to the audio file.
        target_sr: Target sample rate for resampling.
        mono: Convert to mono if True.

    Returns:
        Tuple of (audio_array, sample_rate).

    Raises:
        AudioLoadError: If the audio file cannot be loaded.
    """
    if not path.exists():
        raise AudioLoadError(f"Audio file not found: {path}")

    try:
        audio, sr = librosa.load(path, sr=target_sr, mono=mono)
        return audio.astype(np.float32), sr
    except Exception as e:
        raise AudioLoadError(f"Failed to load audio file: {e}") from e


def get_audio_duration(path: Path) -> float:
    """
    Get duration of audio file in seconds.

    Args:
        path: Path to the audio file.

    Returns:
        Duration in seconds.

    Raises:
        AudioLoadError: If the audio file cannot be read.
    """
    if not path.exists():
        raise AudioLoadError(f"Audio file not found: {path}")

    try:
        return float(librosa.get_duration(path=path))
    except Exception as e:
        raise AudioLoadError(f"Failed to get audio duration: {e}") from e
