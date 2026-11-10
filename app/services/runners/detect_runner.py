"""Vaani language-identification adapter. Input/output are JSON over stdin/stdout."""
import contextlib
import json
import sys

LANGUAGE_ALIASES = {
    "as": "Assamese", "asm": "Assamese", "assamese": "Assamese",
    "bn": "Bengali", "ben": "Bengali", "bengali": "Bengali",
    "brx": "Bodo", "bodo": "Bodo",
    "doi": "Dogri", "dogri": "Dogri",
    "gu": "Gujarati", "guj": "Gujarati", "gujarati": "Gujarati",
    "hi": "Hindi", "hin": "Hindi", "hindi": "Hindi",
    "kn": "Kannada", "kan": "Kannada", "kannada": "Kannada",
    "kok": "Konkani", "gom": "Konkani", "konkani": "Konkani",
    "ks": "Kashmiri", "kas": "Kashmiri", "kashmiri": "Kashmiri",
    "mai": "Maithili", "maithili": "Maithili",
    "ml": "Malayalam", "mal": "Malayalam", "malayalam": "Malayalam",
    "mni": "Manipuri", "manipuri": "Manipuri",
    "mr": "Marathi", "mar": "Marathi", "marathi": "Marathi",
    "ne": "Nepali", "npi": "Nepali", "nepali": "Nepali",
    "or": "Odia", "ory": "Odia", "odia": "Odia",
    "pa": "Punjabi", "pan": "Punjabi", "punjabi": "Punjabi",
    "sa": "Sanskrit", "san": "Sanskrit", "sanskrit": "Sanskrit",
    "sat": "Santali", "santali": "Santali",
    "sd": "Sindhi", "snd": "Sindhi", "sindhi": "Sindhi",
    "ta": "Tamil", "tam": "Tamil", "tamil": "Tamil",
    "te": "Telugu", "tel": "Telugu", "telugu": "Telugu",
    "ur": "Urdu", "urd": "Urdu", "urdu": "Urdu",
    "en": "English", "eng": "English", "english": "English",
}

def normalize_label(label):
    raw = str(label).strip()
    key = raw.lower().replace("_", "-")
    if key in LANGUAGE_ALIASES:
        return LANGUAGE_ALIASES[key]
    # Common label formats include "Kannada", "kn", and "language: Kannada".
    tail = key.split(":")[-1].strip()
    if tail in LANGUAGE_ALIASES:
        return LANGUAGE_ALIASES[tail]
    for code, name in LANGUAGE_ALIASES.items():
        if tail == name.lower():
            return name
    return raw

def main():
    request = json.loads(sys.stdin.read())
    audio_path = request["audio_path"]

    import torch
    from transformers import pipeline

    # Keep model logs off stdout so main.py receives pure JSON.
    with contextlib.redirect_stdout(sys.stderr):
        detector = pipeline(
            "audio-classification",
            model="ARTPARK-IISc/Vaani-LID_v0",
            trust_remote_code=True,
            device=0 if torch.cuda.is_available() else -1,
        )
        predictions = detector(audio_path)

    if not predictions:
        raise RuntimeError("Vaani returned no language predictions.")

    top = max(predictions, key=lambda item: float(item.get("score", 0.0)))
    label = top.get("label", "")
    result = {
        "language": normalize_label(label),
        "label": label,
        "score": float(top.get("score", 0.0)),
        "predictions": predictions,
    }
    print(json.dumps(result, ensure_ascii=False))

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"detect_runner error: {exc}", file=sys.stderr)
        sys.exit(1)
