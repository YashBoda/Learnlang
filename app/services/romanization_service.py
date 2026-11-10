from app.config import settings
from app.services.venv_runner import run_inference


class RomanizationService:
    def romanize(self, text: str, language_code: str) -> str:
        result = run_inference(
            settings.xlit_python,
            "romanize",
            {
                "text": text,
                "language_code": language_code,
            },
        )
        if not isinstance(result, str):
            raise ValueError("IndicXlit returned an invalid romanization.")
        return result
