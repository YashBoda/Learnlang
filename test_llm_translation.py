import json
import logging
import re
from pathlib import Path

from app.config import settings
from app.services.llm_translation_service import GeminiTranslationService, PROMPT


SHORTCODE_PATTERN = re.compile(r"[A-Za-z0-9_-]+")
SHORTCODE = "Dg1bKCGCPSy"
USER_ID = "standalone-test-user"
OUTPUT_DIRECTORY = settings.backend_root / "LLM Prompt Test Outputs"


def main() -> int:
    shortcode = SHORTCODE
    if not SHORTCODE_PATTERN.fullmatch(shortcode):
        raise ValueError(
            "SHORTCODE may contain only letters, numbers, underscores, and hyphens."
        )

    audio_path = (settings.video_storage_path / shortcode / "audio.wav").resolve()
    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {audio_path}")

    missing_settings = [
        name
        for name in ("LANGSMITH_API_KEY", "LANGSMITH_USER_ID_HASH_KEY")
        if not getattr(settings, name, None)
    ]
    if missing_settings:
        raise RuntimeError(
            "Set these values in the project .env before running: "
            + ", ".join(missing_settings)
        )

    settings.LANGSMITH_TRACING = True
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    result = GeminiTranslationService().translate_audio(
        audio_path=audio_path,
        shortcode=shortcode,
        user_id=USER_ID,
        langsmith_inputs={"prompt": PROMPT},
        langsmith_name_suffix=shortcode,
        output_directory=OUTPUT_DIRECTORY,
    )
    output_path = OUTPUT_DIRECTORY / shortcode / "response.json"
    print(f"Translation saved to: {output_path}")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"LangSmith project: {settings.LANGSMITH_PROJECT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
