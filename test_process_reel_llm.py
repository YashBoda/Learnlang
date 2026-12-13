import json
import logging

from app.config import settings
from app.workflows.process_reel_llm import ProcessReelLLMWorkflow


INSTAGRAM_REEL_URL = "https://www.instagram.com/reel/replace-with-shortcode/"
USER_ID = "standalone-test-user"


def main() -> int:
    if "replace-with-shortcode" in INSTAGRAM_REEL_URL:
        raise ValueError("Set INSTAGRAM_REEL_URL to the reel you want to test.")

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

    result = ProcessReelLLMWorkflow().execute(
        url=INSTAGRAM_REEL_URL,
        user_id=USER_ID,
        on_downloaded=lambda shortcode: print(
            f"Downloaded reel: {shortcode}"
        ),
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"LangSmith project: {settings.LANGSMITH_PROJECT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
