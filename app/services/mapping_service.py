from app.config import settings
from app.services.venv_runner import run_inference


class MappingService:
    def align(self, local_text: str, english_text: str) -> list[dict[str, object]]:
        result = run_inference(
            settings.indic_python,
            "align",
            {
                "source": local_text,
                "target": english_text,
            },
        )
        if not isinstance(result, list) or any(
            not isinstance(item, dict) for item in result
        ):
            raise ValueError("L3Cube returned invalid local-English alignments.")
        return result
