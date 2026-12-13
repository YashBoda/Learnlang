import base64
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlencode
from unittest.mock import Mock, patch
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.dialects import sqlite

from app.api.video_routes import (
    delete_processed_reel,
    get_llm_output,
    get_processed_reels,
    ProcessVideoRequest,
    process_video,
    serve_video,
    serve_video_thumbnail,
)


class VideoAccessTests(unittest.TestCase):
    def test_process_response_includes_video_duration(self) -> None:
        translated_result = {
            "video": {"language": "Kannada", "duration": 12.5},
            "segments": [],
        }

        with patch(
            "app.api.video_routes.ProcessVideoWorkflow"
        ) as workflow_class:
            workflow_class.return_value.execute.return_value = translated_result
            response = process_video(
                ProcessVideoRequest(
                    user_id=uuid4(),
                    url="https://www.instagram.com/reel/Abc123/",
                )
            )

        self.assertEqual(response["video"]["duration"], 12.5)

    def test_lists_user_reels_with_processing_flags_and_thumbnail(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalars.return_value.all.return_value = [
            SimpleNamespace(
                shortcode="Abc123",
                language="Kannada",
                is_stored=True,
                is_processed=False,
            )
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            reel_dir = Path(temp_dir) / "Abc123"
            reel_dir.mkdir()
            (reel_dir / "Abc123.info.json").write_text(
                json.dumps(
                    {
                        "description": "Reel description",
                        "channel": "creator",
                        "like_count": 123,
                        "duration": 12.5,
                    }
                ),
                encoding="utf-8",
            )
            (reel_dir / "Abc123.jpg").write_bytes(b"thumbnail")

            with patch(
                "app.api.video_routes.settings",
                SimpleNamespace(video_storage_path=Path(temp_dir)),
            ), patch(
                "app.services.media_service.settings",
                SimpleNamespace(video_storage_path=Path(temp_dir)),
            ), patch(
                "app.services.video_service.settings",
                SimpleNamespace(video_storage_path=Path(temp_dir)),
            ):
                response = get_processed_reels(user, db)

        query = str(db.scalars.call_args.args[0].compile(dialect=sqlite.dialect()))
        self.assertNotIn("videos.is_stored IS 1", query)
        self.assertNotIn("videos.is_processed IS 1", query)
        actual_reel = dict(response["reels"][0])
        thumbnail_url = actual_reel.pop("thumbnail_url")
        self.assertEqual(
            actual_reel,
            {
                "shortcode": "Abc123",
                "description": "Reel description",
                "channel": "creator",
                "like_count": 123,
                "duration": 12.5,
                "language": "Kannada",
                "is_stored": True,
                "is_processed": False,
            },
        )
        self.assertTrue(
            thumbnail_url.endswith("/videos/thumbnails/Abc123")
        )

    def test_returns_empty_list_when_user_has_no_processed_reels(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalars.return_value.all.return_value = []

        response = get_processed_reels(user, db)

        self.assertEqual(response, {"reels": []})

    def test_includes_duration_when_listing_processed_reels(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalars.return_value.all.return_value = [
            SimpleNamespace(
                shortcode="Abc123",
                language="Kannada",
                is_stored=True,
                is_processed=True,
            )
        ]

        with patch(
            "app.api.video_routes._read_reel_info",
            return_value={"duration": 12.5},
        ), patch(
            "app.api.video_routes.MediaService.get_reel_duration_seconds",
            return_value=12.5,
        ), patch(
            "app.api.video_routes.find_video_thumbnail",
            return_value=None,
        ):
            response = get_processed_reels(user, db)

        self.assertEqual(response["reels"][0]["duration"], 12.5)

    def test_lists_duration_from_encoded_stream_metadata(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalars.return_value.all.return_value = [
            SimpleNamespace(
                shortcode="Abc123",
                language="Kannada",
                is_stored=True,
                is_processed=True,
            )
        ]
        stream_metadata = base64.urlsafe_b64encode(
            json.dumps({"duration_s": 12.5}).encode("utf-8")
        ).decode("ascii").rstrip("=")

        with tempfile.TemporaryDirectory() as temp_dir:
            reel_dir = Path(temp_dir) / "Abc123"
            reel_dir.mkdir()
            (reel_dir / "Abc123.info.json").write_text(
                json.dumps(
                    {
                        "formats": [
                            {
                                "url": (
                                    "https://cdn.example/video.mp4?"
                                    f"{urlencode({'efg': stream_metadata})}"
                                )
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            with patch(
                "app.api.video_routes.settings",
                SimpleNamespace(video_storage_path=Path(temp_dir)),
            ), patch(
                "app.services.media_service.settings",
                SimpleNamespace(video_storage_path=Path(temp_dir)),
            ), patch(
                "app.api.video_routes.find_video_thumbnail",
                return_value=None,
            ):
                response = get_processed_reels(user, db)

        self.assertEqual(response["reels"][0]["duration"], 12.5)

    def test_deletes_only_the_authenticated_users_reel_association(self) -> None:
        user = SimpleNamespace(id=uuid4())
        user_video = object()
        db = Mock()
        db.scalar.return_value = user_video

        response = delete_processed_reel("Abc123", user, db)

        self.assertEqual(
            response,
            {"message": "Reel removed from your processed reels."},
        )
        query = str(db.scalar.call_args.args[0].compile(dialect=sqlite.dialect()))
        self.assertIn("user_videos.user_id = ?", query)
        self.assertIn("videos.shortcode = ?", query)
        db.delete.assert_called_once_with(user_video)
        db.commit.assert_called_once()

    def test_rejects_deleting_a_reel_not_associated_with_the_user(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalar.return_value = None

        with self.assertRaises(HTTPException) as error:
            delete_processed_reel("Abc123", user, db)

        self.assertEqual(error.exception.status_code, 404)
        self.assertEqual(error.exception.detail["code"], "reel_not_found")
        db.delete.assert_not_called()
        db.commit.assert_not_called()

    def test_rejects_invalid_shortcode_before_querying_database(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()

        with self.assertRaises(HTTPException) as error:
            delete_processed_reel("../Abc123", user, db)

        self.assertEqual(error.exception.status_code, 400)
        db.scalar.assert_not_called()

    def test_returns_reel_when_authenticated_user_has_processed_it(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalar.return_value = uuid4()
        file_response = object()

        with patch("app.api.video_routes.get_video", return_value=file_response) as get_video:
            response = serve_video("Abc123.mp4", user, db)

        self.assertIs(response, file_response)
        get_video.assert_called_once_with("Abc123.mp4")

    def test_rejects_reel_not_processed_by_authenticated_user(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalar.return_value = None

        with self.assertRaises(HTTPException) as error:
            serve_video("Abc123.mp4", user, db)

        query = str(db.scalar.call_args.args[0].compile(dialect=sqlite.dialect()))
        self.assertIn("videos.is_stored IS 1", query)
        self.assertIn("videos.is_processed IS 1", query)
        self.assertEqual(error.exception.status_code, 403)
        self.assertEqual(
            error.exception.detail,
            {
                "code": "reel_not_processed",
                "message": "This reel has not been processed for the authenticated user.",
            },
        )

    def test_rejects_thumbnail_for_reel_not_processed_by_user(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalar.return_value = None

        with self.assertRaises(HTTPException) as error:
            serve_video_thumbnail("Abc123", user, db)

        self.assertEqual(error.exception.status_code, 403)

    def test_returns_thumbnail_for_stored_reel_not_yet_processed(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalar.return_value = uuid4()
        thumbnail_response = object()

        with patch(
            "app.api.video_routes.get_video_thumbnail",
            return_value=thumbnail_response,
        ) as get_thumbnail:
            response = serve_video_thumbnail("Abc123", user, db)

        query = str(db.scalar.call_args.args[0].compile(dialect=sqlite.dialect()))
        self.assertIn("videos.is_stored IS 1", query)
        self.assertNotIn("videos.is_processed IS 1", query)
        self.assertIs(response, thumbnail_response)
        get_thumbnail.assert_called_once_with("Abc123")

    def test_returns_llm_output_for_reel_processed_by_user(self) -> None:
        shortcode = "Abc123"
        result = {
            "video": {"language": "Kannada"},
            "segments": [{"text": "hello"}],
        }
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalar.return_value = uuid4()

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / shortcode / "response.json"
            output_path.parent.mkdir()
            output_path.write_text(json.dumps(result), encoding="utf-8")

            with patch(
                "app.api.video_routes.settings",
                SimpleNamespace(llm_outputs_path=Path(temp_dir)),
            ):
                response = get_llm_output(shortcode, user, db)

        self.assertEqual(response, result)

    def test_rejects_llm_output_for_reel_not_processed_by_user(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalar.return_value = None

        with self.assertRaises(HTTPException) as error:
            get_llm_output("Abc123", user, db)

        self.assertEqual(error.exception.status_code, 403)
        self.assertEqual(
            error.exception.detail["code"],
            "reel_not_processed",
        )

    def test_returns_not_found_when_processed_reel_has_no_llm_output(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalar.return_value = uuid4()

        with tempfile.TemporaryDirectory() as temp_dir:
            with patch(
                "app.api.video_routes.settings",
                SimpleNamespace(llm_outputs_path=Path(temp_dir)),
            ):
                with self.assertRaises(HTTPException) as error:
                    get_llm_output("Abc123", user, db)

        self.assertEqual(error.exception.status_code, 404)
        self.assertEqual(
            error.exception.detail["code"],
            "llm_output_not_found",
        )


if __name__ == "__main__":
    unittest.main()
