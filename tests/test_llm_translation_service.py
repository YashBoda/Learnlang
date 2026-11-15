import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from app.services.llm_translation_service import (
    GeminiResponseError,
    GeminiTranslationService,
)


class GeminiTranslationServiceTests(unittest.TestCase):
    def test_translate_audio_sends_audio_and_saves_json_response(self) -> None:
        response_json = {
            "video": {"language": "Gujarati", "duration": 2.5},
            "segments": [],
        }
        model = SimpleNamespace(
            invoke=lambda messages: SimpleNamespace(
                content=[{"type": "text", "text": json.dumps(response_json)}]
            )
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            audio_path = root / "audio.wav"
            audio_path.write_bytes(b"audio")
            output_path = root / "output"
            fake_settings = SimpleNamespace(
                gemini_api_key_2_2="test-key",
                llm_outputs_path=output_path,
            )
            with (
                patch(
                    "app.services.llm_translation_service.settings",
                    fake_settings,
                ),
                patch(
                    "app.services.llm_translation_service.ChatGoogleGenerativeAI",
                    return_value=model,
                ),
            ):
                result = GeminiTranslationService().translate_audio(
                    audio_path,
                    "testShortcode",
                )

            self.assertEqual(result, response_json)
            self.assertEqual(
                json.loads(
                    (output_path / "testShortcode" / "response.json").read_text(
                        encoding="utf-8"
                    )
                ),
                response_json,
            )

    def test_rejects_non_json_gemini_response(self) -> None:
        with self.assertRaises(GeminiResponseError):
            GeminiTranslationService._parse_response("not json")


if __name__ == "__main__":
    unittest.main()
