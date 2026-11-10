"""Indic Conformer 600M transcription adapter."""
import os
import sys
from pathlib import Path

# Configure FFmpeg DLL loading before importing PyTorch/audio libraries.
FFMPEG_BIN = Path(r"C:\ffmpeg\ffmpeg-9.0.2-full_build-shared\bin")

if FFMPEG_BIN.is_dir():
    os.add_dll_directory(str(FFMPEG_BIN))
else:
    raise FileNotFoundError(
        f"FFmpeg shared DLL directory not found: {FFMPEG_BIN}"
    )

import contextlib
import json

LANGUAGE_TO_CODE = {
    "Assamese": "as", "Bengali": "bn", "Bodo": "brx", "Dogri": "doi",
    "Gujarati": "gu", "Hindi": "hi", "Kannada": "kn", "Konkani": "kok",
    "Kashmiri": "ks", "Maithili": "mai", "Malayalam": "ml",
    "Manipuri": "mni", "Marathi": "mr", "Nepali": "ne", "Odia": "or",
    "Punjabi": "pa", "Sanskrit": "sa", "Santali": "sat", "Sindhi": "sd",
    "Tamil": "ta", "Telugu": "te", "Urdu": "ur",
}

def main():
    request = json.loads(sys.stdin.read())
    audio_path = request["audio_path"]
    language = request["language"]

    if language not in LANGUAGE_TO_CODE:
        raise ValueError(
            f"Unsupported transcription language: {language!r}. "
            f"Supported names: {', '.join(LANGUAGE_TO_CODE)}"
        )
    if not os.path.isfile(audio_path):
        raise FileNotFoundError(audio_path)

    import torch
    import torchaudio
    from transformers import AutoModel

    with contextlib.redirect_stdout(sys.stderr):
        model = AutoModel.from_pretrained(
            "ai4bharat/indic-conformer-600m-multilingual",
            trust_remote_code=True,
        )
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = model.to(device).eval()

        wav, sr = torchaudio.load(audio_path)
        wav = torch.mean(wav, dim=0, keepdim=True)
        if sr != 16000:
            wav = torchaudio.transforms.Resample(
                orig_freq=sr, new_freq=16000
            )(wav)
        duration = float(wav.shape[-1]) / 16000.0
        wav = wav.to(device)

        with torch.no_grad():
            ctc = model(wav, LANGUAGE_TO_CODE[language], "ctc")
            rnnt = model(wav, LANGUAGE_TO_CODE[language], "rnnt")

    def text_value(value):
        if isinstance(value, str):
            return value.strip()
        if isinstance(value, (list, tuple)):
            return " ".join(str(x) for x in value).strip()
        return str(value).strip()

    ctc_text = text_value(ctc)
    rnnt_text = text_value(rnnt)
    chosen = rnnt_text or ctc_text
    if not chosen:
        raise RuntimeError("The transcription model returned empty CTC and RNNT text.")

    print(json.dumps({
        "text": chosen,
        "ctc": ctc_text,
        "rnnt": rnnt_text,
        "start": 0.0,
        "end": duration,
        "duration": duration,
        "language": language,
    }, ensure_ascii=False))

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"transcribe_runner error: {exc}", file=sys.stderr)
        sys.exit(1)
