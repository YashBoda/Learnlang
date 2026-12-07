import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from app.workflows.process_reel_llm import (
    ProcessReelLLMWorkflow,
    ReelDurationLimitExceededError,
)


class ProcessReelLLMWorkflowTests(unittest.TestCase):
    def test_records_download_before_audio_extraction_and_translation(self) -> None:
        events = []
        url_service = Mock()
        url_service.validate.return_value = True
        url_service.get_shortcode.return_value = "Abc123"
        media_service = Mock()
        media_service.download_reel.side_effect = lambda _: (
            events.append("downloaded") or "downloads/Abc123.mp4",
            "",
            "Abc123",
        )
        media_service.get_reel_duration_seconds.return_value = 50
        media_service.extract_audio.side_effect = lambda *_: events.append(
            "audio_extracted"
        )
        llm_service = Mock()
        llm_service.translate_audio.side_effect = lambda *_: (
            events.append("translated") or {"video": {}, "segments": []}
        )
        on_downloaded = Mock(
            side_effect=lambda _: events.append("recorded")
        )

        with (
            patch(
                "app.workflows.process_reel_llm.URLService",
                return_value=url_service,
            ),
            patch(
                "app.workflows.process_reel_llm.MediaService",
                return_value=media_service,
            ),
            patch(
                "app.workflows.process_reel_llm.GeminiTranslationService",
                return_value=llm_service,
            ),
            patch(
                "app.workflows.process_reel_llm.settings",
                SimpleNamespace(video_storage_path=Path("downloads")),
            ),
        ):
            result = ProcessReelLLMWorkflow().execute(
                "https://www.instagram.com/reel/Abc123/",
                user_id="test-user-id",
                on_downloaded=on_downloaded,
            )

        self.assertEqual(
            events,
            ["downloaded", "recorded", "audio_extracted", "translated"],
        )
        self.assertEqual(result, {"video": {}, "segments": []})
        on_downloaded.assert_called_once_with("Abc123")
        llm_service.translate_audio.assert_called_once_with(
            Path("downloads") / "Abc123" / "audio.wav",
            "Abc123",
            "test-user-id",
        )

    def test_rejects_reel_over_50_seconds_before_extraction_or_translation(
        self,
    ) -> None:
        url_service = Mock()
        url_service.validate.return_value = True
        url_service.get_shortcode.return_value = "Abc123"
        media_service = Mock()
        media_service.download_reel.return_value = (
            "downloads/Abc123.mp4",
            "",
            "Abc123",
        )
        media_service.get_reel_duration_seconds.return_value = 50.1
        on_downloaded = Mock()

        with (
            patch(
                "app.workflows.process_reel_llm.URLService",
                return_value=url_service,
            ),
            patch(
                "app.workflows.process_reel_llm.MediaService",
                return_value=media_service,
            ),
            patch(
                "app.workflows.process_reel_llm.GeminiTranslationService"
            ) as llm_service,
        ):
            with self.assertRaises(ReelDurationLimitExceededError):
                ProcessReelLLMWorkflow().execute(
                    "https://www.instagram.com/reel/Abc123/",
                    user_id="test-user-id",
                    on_downloaded=on_downloaded,
                )

        on_downloaded.assert_not_called()
        media_service.extract_audio.assert_not_called()
        llm_service.assert_not_called()

    def test_does_not_record_when_downloaded_shortcode_does_not_match(self) -> None:
        url_service = Mock()
        url_service.validate.return_value = True
        url_service.get_shortcode.return_value = "Abc123"
        media_service = Mock()
        media_service.download_reel.return_value = (
            "downloads/Other.mp4",
            "",
            "Other",
        )
        on_downloaded = Mock()

        with (
            patch(
                "app.workflows.process_reel_llm.URLService",
                return_value=url_service,
            ),
            patch(
                "app.workflows.process_reel_llm.MediaService",
                return_value=media_service,
            ),
            patch("app.workflows.process_reel_llm.GeminiTranslationService"),
        ):
            with self.assertRaisesRegex(
                ValueError,
                "Downloaded reel shortcode did not match",
            ):
                ProcessReelLLMWorkflow().execute(
                    "https://www.instagram.com/reel/Abc123/",
                    user_id="test-user-id",
                    on_downloaded=on_downloaded,
                )

        on_downloaded.assert_not_called()


if __name__ == "__main__":
    unittest.main()
