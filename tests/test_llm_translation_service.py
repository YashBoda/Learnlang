import hmac
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from google.genai import types

from app.services.llm_translation_service import (
    GeminiResponseError,
    GeminiTranslationService,
    _langsmith_run_name,
)


class GeminiTranslationServiceTests(unittest.TestCase):
    def test_langsmith_run_name_truncates_description_to_50_characters(self) -> None:
        description = "x" * 60
        with tempfile.TemporaryDirectory() as temp_dir:
            video_storage_path = Path(temp_dir)
            info_path = (
                video_storage_path
                / "testShortcode"
                / "testShortcode.info.json"
            )
            info_path.parent.mkdir(parents=True)
            info_path.write_text(
                json.dumps({"description": description}),
                encoding="utf-8",
            )
            fake_settings = SimpleNamespace(video_storage_path=video_storage_path)
            with patch(
                "app.services.llm_translation_service.settings",
                fake_settings,
            ):
                name = _langsmith_run_name("testShortcode")
                name_with_duration = _langsmith_run_name(
                    "testShortcode",
                    3605.8,
                )

        self.assertEqual(name, "x" * 50)
        self.assertEqual(name_with_duration, f"[60:05] {'x' * 50}")

    def test_translate_audio_sends_audio_and_saves_json_response(self) -> None:
        response_json = {
            "video": {"language": "Gujarati", "duration": 2.5},
            "segments": [],
        }
        langsmith_client = Mock()
        trace_call = patch(
            "app.services.llm_translation_service._get_langsmith_client",
            return_value=langsmith_client,
        )
        response = SimpleNamespace(
            text=json.dumps(response_json),
            usage_metadata=types.GenerateContentResponseUsageMetadata(
                prompt_token_count=12,
                candidates_token_count=8,
                total_token_count=20,
                prompt_tokens_details=[
                    types.ModalityTokenCount(
                        modality=types.MediaModality.TEXT,
                        token_count=10,
                    ),
                    types.ModalityTokenCount(
                        modality=types.MediaModality.AUDIO,
                        token_count=2,
                    ),
                ],
            ),
            model_version="gemini-3.1-flash-lite",
        )
        model = SimpleNamespace(
            client=SimpleNamespace(
                models=SimpleNamespace(
                    generate_content_stream=lambda **_: iter([response]),
                )
            )
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            audio_path = root / "audio.wav"
            audio_path.write_bytes(b"audio")
            output_path = root / "prompt-test-output"
            default_output_path = root / "default-output"
            video_storage_path = root / "downloads"
            info_path = (
                video_storage_path
                / "testShortcode"
                / "testShortcode.info.json"
            )
            info_path.parent.mkdir(parents=True)
            info_path.write_text(
                json.dumps({"description": "Reel description from metadata"}),
                encoding="utf-8",
            )
            fake_settings = SimpleNamespace(
                gemini_api_key_2_2="test-key",
                llm_outputs_path=default_output_path,
                video_storage_path=video_storage_path,
                LANGSMITH_TRACING=True,
                LANGSMITH_API_KEY="langsmith-test-key",
                LANGSMITH_USER_ID_HASH_KEY="hash-test-key",
                LANGSMITH_PROJECT="translation-tests",
                GEMINI_TEXT_INPUT_USD_PER_MILLION_TOKENS=0.1,
                GEMINI_AUDIO_INPUT_USD_PER_MILLION_TOKENS=0.5,
                GEMINI_OUTPUT_USD_PER_MILLION_TOKENS=0.2,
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
                trace_call,
            ):
                result = GeminiTranslationService().translate_audio(
                    audio_path,
                    "testShortcode",
                    "db-user-id",
                    langsmith_inputs={"prompt": "test prompt"},
                    langsmith_name_suffix="testShortcode",
                    output_directory=output_path,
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
            self.assertFalse(default_output_path.exists())
            trace = langsmith_client.create_run.call_args.kwargs
            metadata = trace["extra"]["metadata"]
            self.assertEqual(
                trace["name"],
                "[00:02] testShortcode",
            )
            self.assertEqual(trace["inputs"], {"prompt": "test prompt"})
            self.assertEqual(metadata["model"], "gemini-3.1-flash-lite")
            self.assertEqual(metadata["total_input_tokens"], 12)
            self.assertNotIn("input_tokens", metadata)
            self.assertEqual(metadata["text_input_tokens"], 10)
            self.assertEqual(metadata["audio_input_tokens"], 2)
            self.assertEqual(metadata["output_tokens"], 8)
            self.assertEqual(metadata["total_tokens"], 20)
            self.assertEqual(metadata["shortcode"], "testShortcode")
            self.assertEqual(metadata["video_language"], "Gujarati")
            self.assertIsNotNone(metadata["time_to_first_token_ms"])
            self.assertAlmostEqual(metadata["estimated_cost_usd"], 0.0000036)
            self.assertEqual(metadata["status"], "success")
            self.assertIsNone(metadata["error_message"])
            self.assertEqual(
                metadata["user_id"],
                hmac.new(
                    b"hash-test-key",
                    b"db-user-id",
                    "sha256",
                ).hexdigest(),
            )
            self.assertNotIn("db-user-id", repr(trace))

    def test_records_failed_translation_trace_and_reraises(self) -> None:
        model = SimpleNamespace(
            client=SimpleNamespace(
                models=SimpleNamespace(
                    generate_content_stream=lambda **_: (_ for _ in ()).throw(
                        RuntimeError("provider unavailable")
                    ),
                )
            )
        )
        langsmith_client = Mock()
        with tempfile.TemporaryDirectory() as temp_dir:
            audio_path = Path(temp_dir) / "audio.wav"
            audio_path.write_bytes(b"audio")
            fake_settings = SimpleNamespace(
                gemini_api_key_2_2="test-key",
                llm_outputs_path=Path(temp_dir) / "output",
                video_storage_path=Path(temp_dir) / "downloads",
                LANGSMITH_TRACING=True,
                LANGSMITH_API_KEY="langsmith-test-key",
                LANGSMITH_USER_ID_HASH_KEY="hash-test-key",
                LANGSMITH_PROJECT="translation-tests",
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
                patch(
                    "app.services.llm_translation_service._get_langsmith_client",
                    return_value=langsmith_client,
                ),
            ):
                with self.assertRaisesRegex(RuntimeError, "provider unavailable"):
                    GeminiTranslationService().translate_audio(
                        audio_path,
                        "testShortcode",
                        "db-user-id",
                    )

        metadata = langsmith_client.create_run.call_args.kwargs["extra"]["metadata"]
        self.assertEqual(
            langsmith_client.create_run.call_args.kwargs["name"],
            "Gemini audio translation: testShortcode",
        )
        self.assertEqual(metadata["status"], "error")
        self.assertEqual(
            metadata["error_message"],
            "RuntimeError: provider unavailable",
        )

    def test_rejects_non_json_gemini_response(self) -> None:
        with self.assertRaises(GeminiResponseError):
            GeminiTranslationService._parse_response("not json")

    def test_does_not_infer_modality_tokens_without_provider_details(self) -> None:
        self.assertEqual(
            GeminiTranslationService._modality_token_counts([], 12),
            (None, None),
        )
        self.assertEqual(
            GeminiTranslationService._modality_token_counts(
                [
                    {"modality": "TEXT", "token_count": 10},
                    {"modality": "AUDIO", "token_count": 2},
                ],
                13,
            ),
            (None, None),
        )


if __name__ == "__main__":
    unittest.main()
