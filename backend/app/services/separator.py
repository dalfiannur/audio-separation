from pathlib import Path

import soundfile as sf
import torch

STEM_NAMES = ["vocals", "drums", "bass", "other", "guitar", "piano"]


def load_audio(path: str, target_sr: int) -> torch.Tensor:
    """Load audio file using soundfile, return (channels, samples) tensor."""
    data, sr = sf.read(path, dtype="float32", always_2d=True)
    # data shape: (samples, channels) -> transpose to (channels, samples)
    wav = torch.from_numpy(data.T)

    # Resample if needed
    if sr != target_sr:
        import torchaudio

        wav = torchaudio.functional.resample(wav, sr, target_sr)

    # Ensure stereo
    if wav.shape[0] == 1:
        wav = wav.repeat(2, 1)
    elif wav.shape[0] > 2:
        wav = wav[:2]

    return wav


def save_audio(tensor: torch.Tensor, path: str, sample_rate: int) -> None:
    """Save tensor to wav file using soundfile."""
    # tensor shape: (channels, samples) -> transpose to (samples, channels)
    data = tensor.cpu().numpy().T
    sf.write(path, data, sample_rate, subtype="FLOAT")


def run_demucs(
    input_path: str, output_dir: str, model_name: str = "htdemucs"
) -> dict[str, str]:
    """Run Demucs stem separation on an audio file.

    Returns a dict mapping stem type to output file path.
    """
    from demucs.apply import apply_model
    from demucs.pretrained import get_model

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = get_model(model_name)
    model.to(device)

    wav = load_audio(input_path, model.samplerate)

    ref = wav.mean(0)
    wav = (wav - ref.mean()) / ref.std()
    sources = apply_model(model, wav[None].to(device), progress=True)[0]
    sources = sources * ref.std() + ref.mean()

    results = {}
    for i, stem in enumerate(model.sources):
        if stem in STEM_NAMES:
            stem_path = output / f"{stem}.wav"
            save_audio(sources[i], str(stem_path), model.samplerate)
            results[stem] = str(stem_path)

    return results
