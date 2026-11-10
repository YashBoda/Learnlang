"""IndicXlit romanization adapter."""
import contextlib
import json
import logging
import sys
from pathlib import Path

LANGUAGE_TO_CODE = {
    "Assamese": "as", "Bengali": "bn", "Bodo": "brx", "Konkani": "gom",
    "Gujarati": "gu", "Hindi": "hi", "Kannada": "kn", "Kashmiri": "ks",
    "Maithili": "mai", "Malayalam": "ml", "Manipuri": "mni",
    "Marathi": "mr", "Nepali": "ne", "Odia": "or", "Punjabi": "pa",
    "Sanskrit": "sa", "Sindhi": "sd", "Sinhala": "si", "Tamil": "ta",
    "Telugu": "te", "Urdu": "ur",
}

def main():
    request = json.loads(sys.stdin.read())
    text = request["text"]
    language = request["language"]

    if language not in LANGUAGE_TO_CODE:
        raise ValueError(f"Unsupported romanization language: {language!r}")
    if not text.strip():
        raise ValueError("Romanization input text is empty.")

    # Prefer the project-local IndicXlit path, relative to LearnLang root.
    project_root = Path(__file__).resolve().parents[2]
    xlit_python = project_root / "IndicXlit" / "inference" / "python"
    if not xlit_python.exists():
        # Fallback to the path used in the original notebook.
        xlit_python = Path(
            r"C:\Users\yash\Desktop\LearnLang\IndicXlit\inference\python"
        )
    if not xlit_python.exists():
        raise FileNotFoundError(
            f"Could not find IndicXlit inference/python directory: {xlit_python}"
        )
    sys.path.insert(0, str(xlit_python))

    logging.disable(logging.CRITICAL)
    from xlit_translit import Model

    with contextlib.redirect_stdout(sys.stderr):
        model = Model(5, 1)
        result = model.translate_word(text, LANGUAGE_TO_CODE[language])

    # Handle common result shapes without serializing a model-specific object.
    if isinstance(result, str):
        romanized = result
    elif isinstance(result, (list, tuple)):
        romanized = " ".join(str(item) for item in result)
    elif isinstance(result, dict):
        romanized = str(
            result.get("romanized", result.get("text", result.get("prediction", result)))
        )
    else:
        romanized = str(result)

    print(json.dumps({"text": romanized.strip()}, ensure_ascii=False))

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"romanize_runner error: {exc}", file=sys.stderr)
        sys.exit(1)
