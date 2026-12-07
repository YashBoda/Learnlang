import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from typing import Callable
from unittest.mock import Mock, patch

from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.dialects import sqlite

from app.auth import require_registered_user
from app.api.translation_routes import (
    LLMReelTranslationRequest,
    ProcessPendingReelRequest,
    _record_downloaded_video,
    _record_processed_video,
    process_pending_reel,
    translate_reel_with_llm_approach,
)
from app.database import get_db
from app.main import app
from app.workflows.process_reel_llm import ReelDurationLimitExceededError


class LLMReelCacheTests(unittest.TestCase):
    def test_request_validation_errors_use_the_standard_error_shape(self) -> None:
        original_overrides = app.dependency_overrides.copy()
        app.dependency_overrides[require_registered_user] = lambda: SimpleNamespace(
            id="user-id"
        )
        app.dependency_overrides[get_db] = lambda: Mock()
        try:
            response = TestClient(app).post("/translations/llm-approach", json={})
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(original_overrides)

        self.assertEqual(response.status_code, 422)
        self.assertEqual(
            response.json()["detail"]["code"],
            "request_validation_error",
        )
        self.assertIsInstance(response.json()["detail"]["message"], str)
        self.assertIn("errors", response.json()["detail"])

    def test_authentication_errors_use_the_standard_error_shape(self) -> None:
        def reject_user() -> None:
            raise HTTPException(status_code=403, detail="User is not registered.")

        original_overrides = app.dependency_overrides.copy()
        app.dependency_overrides[require_registered_user] = reject_user
        app.dependency_overrides[get_db] = lambda: Mock()
        try:
            response = TestClient(app).post(
                "/translations/llm-approach",
                json={"url": "https://www.instagram.com/reel/Abc123/"},
            )
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(original_overrides)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.json()["detail"],
            {
                "code": "user_not_registered",
                "message": "User is not registered.",
            },
        )

    def test_records_downloaded_video_as_stored_and_pending(self) -> None:
        shortcode = "Abc123"
        user = SimpleNamespace(id="user-id")
        db = Mock()
        db.get.return_value = None
        video_repository = Mock()
        video_repository.find_by_shortcode.return_value = None

        with (
            patch(
                "app.api.translation_routes.VideoRepository",
                return_value=video_repository,
            ),
            patch("app.api.translation_routes.Video") as video_model,
            patch("app.api.translation_routes.UserVideo") as user_video_model,
        ):
            video_model.return_value.id = "video-id"
            _record_downloaded_video(db, user, shortcode)

        video = video_model.call_args.kwargs
        self.assertEqual(video["shortcode"], shortcode)
        self.assertEqual(video["language"], "")
        self.assertTrue(video["is_stored"])
        self.assertFalse(video["is_processed"])
        db.add.assert_any_call(video_model.return_value)
        db.add.assert_any_call(user_video_model.return_value)
        db.commit.assert_called_once()

    def test_records_new_video_as_stored_and_processed(self) -> None:
        shortcode = "Abc123"
        user = SimpleNamespace(id="user-id")
        db = Mock()
        video_repository = Mock()
        video_repository.find_by_shortcode.return_value = None

        with tempfile.TemporaryDirectory() as temp_dir:
            video_path = Path(temp_dir) / shortcode / f"{shortcode}.mp4"
            video_path.parent.mkdir()
            video_path.write_bytes(b"video")

            with (
                patch(
                    "app.api.translation_routes.settings",
                    SimpleNamespace(video_storage_path=Path(temp_dir)),
                ),
                patch(
                    "app.api.translation_routes.VideoRepository",
                    return_value=video_repository,
                ),
            ):
                _record_processed_video(
                    db,
                    user,
                    shortcode,
                    {"video": {"language": "Kannada"}},
                )

        video = db.add.call_args_list[0].args[0]
        self.assertTrue(video.is_stored)
        self.assertTrue(video.is_processed)

    def test_marks_existing_video_processed_and_not_stored_when_file_is_missing(
        self,
    ) -> None:
        shortcode = "Abc123"
        video = SimpleNamespace(
            id="video-id",
            language="English",
            is_stored=True,
            is_processed=False,
        )
        user = SimpleNamespace(id="user-id")
        db = Mock()
        db.get.return_value = object()
        video_repository = Mock()
        video_repository.find_by_shortcode.return_value = video

        with tempfile.TemporaryDirectory() as temp_dir:
            with (
                patch(
                    "app.api.translation_routes.settings",
                    SimpleNamespace(video_storage_path=Path(temp_dir)),
                ),
                patch(
                    "app.api.translation_routes.VideoRepository",
                    return_value=video_repository,
                ),
            ):
                _record_processed_video(
                    db,
                    user,
                    shortcode,
                    {"video": {"language": "Kannada"}},
                )

        self.assertEqual(video.language, "Kannada")
        self.assertFalse(video.is_stored)
        self.assertTrue(video.is_processed)

    def test_returns_cached_output_without_running_the_workflow(self) -> None:
        shortcode = "Abc123"
        result = {
            "video": {"language": "Kannada", "duration": 12.0},
            "segments": [],
        }
        user = SimpleNamespace(id="user-id")
        db = Mock()

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / shortcode / "response.json"
            output_path.parent.mkdir()
            output_path.write_text(json.dumps(result), encoding="utf-8")

            with (
                patch(
                    "app.api.translation_routes.settings",
                    SimpleNamespace(llm_outputs_path=Path(temp_dir)),
                ),
                patch("app.api.translation_routes.MediaService") as media_class,
                patch(
                    "app.api.translation_routes.ProcessReelLLMWorkflow"
                ) as workflow,
                patch(
                    "app.api.translation_routes._lock_reel_processing"
                ) as lock_reel,
                patch(
                    "app.api.translation_routes._record_processed_video"
                ) as record_video,
            ):
                media_class.return_value.get_reel_duration_seconds.return_value = 12
                response = translate_reel_with_llm_approach(
                    LLMReelTranslationRequest(
                        url=f"https://www.instagram.com/reel/{shortcode}/"
                    ),
                    user,
                    db,
                )

        self.assertEqual(response, result)
        workflow.assert_not_called()
        lock_reel.assert_called_once_with(db, shortcode)
        record_video.assert_called_once_with(db, user, shortcode, result)

    def test_rejects_cached_reel_over_50_seconds(self) -> None:
        shortcode = "Abc123"
        result = {
            "video": {"language": "Kannada", "duration": 51},
            "segments": [],
        }
        user = SimpleNamespace(id="user-id")
        db = Mock()

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / shortcode / "response.json"
            output_path.parent.mkdir()
            output_path.write_text(json.dumps(result), encoding="utf-8")

            with (
                patch(
                    "app.api.translation_routes.settings",
                    SimpleNamespace(llm_outputs_path=Path(temp_dir)),
                ),
                patch("app.api.translation_routes.MediaService") as media_class,
                patch("app.api.translation_routes._lock_reel_processing"),
                patch(
                    "app.api.translation_routes.ProcessReelLLMWorkflow"
                ) as workflow,
                patch(
                    "app.api.translation_routes._record_processed_video"
                ) as record_video,
            ):
                media_class.return_value.get_reel_duration_seconds.return_value = 51
                with self.assertRaises(HTTPException) as error:
                    translate_reel_with_llm_approach(
                        LLMReelTranslationRequest(
                            url=f"https://www.instagram.com/reel/{shortcode}/"
                        ),
                        user,
                        db,
                    )

        self.assertEqual(error.exception.status_code, 422)
        self.assertEqual(
            error.exception.detail,
            {
                "code": "reel_duration_exceeded",
                "message": (
                    "Reels must be 50 seconds or shorter; "
                    "this reel is 51 seconds long."
                ),
            },
        )
        workflow.assert_not_called()
        record_video.assert_not_called()

    def test_returns_422_when_downloaded_reel_exceeds_50_seconds(self) -> None:
        shortcode = "Abc123"
        user = SimpleNamespace(id="user-id")
        db = Mock()

        with tempfile.TemporaryDirectory() as temp_dir:
            with (
                patch(
                    "app.api.translation_routes.settings",
                    SimpleNamespace(llm_outputs_path=Path(temp_dir)),
                ),
                patch("app.api.translation_routes._lock_reel_processing"),
                patch(
                    "app.api.translation_routes.ProcessReelLLMWorkflow"
                ) as workflow,
                patch(
                    "app.api.translation_routes._record_processed_video"
                ) as record_video,
            ):
                workflow.return_value.execute.side_effect = (
                    ReelDurationLimitExceededError(51)
                )
                with self.assertRaises(HTTPException) as error:
                    translate_reel_with_llm_approach(
                        LLMReelTranslationRequest(
                            url=f"https://www.instagram.com/reel/{shortcode}/"
                        ),
                        user,
                        db,
                    )

        self.assertEqual(error.exception.status_code, 422)
        self.assertEqual(
            error.exception.detail["code"],
            "reel_duration_exceeded",
        )
        workflow.return_value.execute.assert_called_once()
        record_video.assert_not_called()

    def test_records_download_before_llm_workflow_completes(self) -> None:
        shortcode = "Abc123"
        result = {
            "video": {"language": "Kannada", "duration": 12.0},
            "segments": [],
        }
        user = SimpleNamespace(id="user-id")
        db = Mock()

        with tempfile.TemporaryDirectory() as temp_dir:
            with (
                patch(
                    "app.api.translation_routes.settings",
                    SimpleNamespace(llm_outputs_path=Path(temp_dir)),
                ),
                patch("app.api.translation_routes._lock_reel_processing"),
                patch(
                    "app.api.translation_routes.ProcessReelLLMWorkflow"
                ) as workflow_class,
                patch(
                    "app.api.translation_routes._record_downloaded_video"
                ) as record_download,
                patch(
                    "app.api.translation_routes._record_processed_video"
                ) as record_processed,
            ):
                def execute(
                    url: str,
                    user_id: str,
                    on_downloaded: Callable[[str], None],
                ) -> dict:
                    self.assertEqual(
                        url,
                        f"https://www.instagram.com/reel/{shortcode}/",
                    )
                    self.assertEqual(user_id, user.id)
                    on_downloaded(shortcode)
                    return result

                workflow_class.return_value.execute.side_effect = execute
                response = translate_reel_with_llm_approach(
                    LLMReelTranslationRequest(
                        url=f"https://www.instagram.com/reel/{shortcode}/"
                    ),
                    user,
                    db,
                )

        self.assertEqual(response, result)
        record_download.assert_called_once_with(db, user, shortcode)
        record_processed.assert_called_once_with(db, user, shortcode, result)

    def test_processes_pending_reel_for_linked_user(self) -> None:
        shortcode = "Abc123"
        result = {
            "video": {"language": "Kannada", "duration": 12.0},
            "segments": [],
        }
        user = SimpleNamespace(id="user-id")
        db = Mock()
        db.scalar.return_value = SimpleNamespace(is_processed=False)

        with (
            patch("app.api.translation_routes._lock_reel_processing"),
            patch(
                "app.api.translation_routes.settings",
                SimpleNamespace(
                    video_storage_path=Path("downloads"),
                ),
            ),
            patch(
                "app.api.translation_routes.GeminiTranslationService"
            ) as llm_service_class,
            patch("app.api.translation_routes.MediaService") as media_service_class,
            patch("app.api.translation_routes.ProcessReelLLMWorkflow") as workflow_class,
            patch(
                "app.api.translation_routes._record_processed_video"
            ) as record_video,
            patch.object(Path, "is_file", return_value=True),
        ):
            llm_service_class.return_value.translate_audio.return_value = result
            response = process_pending_reel(
                ProcessPendingReelRequest(shortcode=shortcode),
                user,
                db,
            )

        self.assertEqual(response, result)
        media_service_class.return_value.extract_audio.assert_called_once_with(
            Path("downloads") / shortcode / f"{shortcode}.mp4",
            Path("downloads") / shortcode / "audio.wav",
        )
        llm_service_class.return_value.translate_audio.assert_called_once_with(
            Path("downloads") / shortcode / "audio.wav",
            shortcode,
            user.id,
        )
        workflow_class.assert_not_called()
        record_video.assert_called_once_with(db, user, shortcode, result)

    def test_rejects_pending_processing_when_user_has_no_video_link(self) -> None:
        user = SimpleNamespace(id="user-id")
        db = Mock()
        db.scalar.return_value = None

        with (
            patch("app.api.translation_routes._lock_reel_processing"),
            patch(
                "app.api.translation_routes.ProcessReelLLMWorkflow"
            ) as workflow_class,
        ):
            with self.assertRaises(HTTPException) as error:
                process_pending_reel(
                    ProcessPendingReelRequest(shortcode="Abc123"),
                    user,
                    db,
                )

        self.assertEqual(error.exception.status_code, 403)
        query = str(db.scalar.call_args.args[0].compile(dialect=sqlite.dialect()))
        self.assertIn("user_videos.user_id = ?", query)
        self.assertIn("videos.shortcode = ?", query)
        workflow_class.assert_not_called()

    def test_rejects_pending_processing_when_video_is_already_processed(self) -> None:
        user = SimpleNamespace(id="user-id")
        db = Mock()
        db.scalar.return_value = SimpleNamespace(is_processed=True)

        with (
            patch("app.api.translation_routes._lock_reel_processing"),
            patch(
                "app.api.translation_routes.ProcessReelLLMWorkflow"
            ) as workflow_class,
        ):
            with self.assertRaises(HTTPException) as error:
                process_pending_reel(
                    ProcessPendingReelRequest(shortcode="Abc123"),
                    user,
                    db,
                )

        self.assertEqual(error.exception.status_code, 409)
        workflow_class.assert_not_called()


if __name__ == "__main__":
    unittest.main()
