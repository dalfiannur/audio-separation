from pathlib import Path


def run_demucs(input_path: str, output_dir: str) -> dict[str, str]:
    """Run Demucs stem separation on an audio file.

    Returns a dict mapping stem type to output file path.
    """
    # TODO: Implement actual Demucs integration
    # from demucs.separate import main as demucs_main
    # demucs_main(["--two-stems", "vocals", "-n", "htdemucs", "-o", output_dir, input_path])

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    # Placeholder: in production this calls demucs and returns real paths
    return {
        "vocals": str(output / "vocals.wav"),
        "drums": str(output / "drums.wav"),
        "bass": str(output / "bass.wav"),
        "other": str(output / "other.wav"),
    }
