from pathlib import Path

from app.config import settings
from app.services.venv_runner import run_inference


LANGUAGE_NAMES = {
    "as": "Assamese",
    "bn": "Bengali",
    "brx": "Bodo",
    "doi": "Dogri",
    "gu": "Gujarati",
    "hi": "Hindi",
    "kn": "Kannada",
    "kok": "Konkani",
    "ks": "Kashmiri",
    "mai": "Maithili",
    "ml": "Malayalam",
    "mni": "Manipuri",
    "mr": "Marathi",
    "ne": "Nepali",
    "or": "Odia",
    "pa": "Punjabi",
    "sa": "Sanskrit",
    "sat": "Santali",
    "sd": "Sindhi",
    "ta": "Tamil",
    "te": "Telugu",
    "ur": "Urdu",
}

_LANGUAGE_ALIASES = {
    alias.casefold(): code
    for code, name in LANGUAGE_NAMES.items()
    for alias in (code, name)
}


class LanguageService:
    def detect(self, audio_path: Path) -> str:
        predictions = run_inference(
            settings.vaani_python,
            "detect_language",
            {"audio_path": str(audio_path)},
        )
        if not isinstance(predictions, list) or not predictions:
            raise ValueError("Vaani returned no language predictions.")

        prediction = predictions[0]
        if not isinstance(prediction, dict) or not isinstance(
            prediction.get("label"), str
        ):
            raise ValueError("Vaani returned an invalid language prediction.")

        label = prediction["label"].strip()
        normalized_label = label.casefold().replace("_", "-")
        language_code = _LANGUAGE_ALIASES.get(normalized_label)
        if language_code is None:
            raise ValueError(f"Vaani detected an unsupported language: {label}")

        return language_code

    @staticmethod
    def get_language_name(language_code: str) -> str:
        try:
            return LANGUAGE_NAMES[language_code]
        except KeyError as exc:
            raise ValueError(
                f"Unsupported Indian language code: {language_code}"
            ) from exc