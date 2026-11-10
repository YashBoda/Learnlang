from pathlib import Path

from app.config import settings
from app.services.venv_runner import run_inference


class TranscriptionService:
    def transcribe(self, audio_path: Path, language_code: str) -> str:
        result = run_inference(
            settings.indic_python,
            "transcribe",
            {
                "audio_path": str(audio_path),
                "language_code": language_code,
            },
        )
        if not isinstance(result, str) or not result.strip():
            raise ValueError("Indic Conformer returned an empty transcription.")
        return result.strip()