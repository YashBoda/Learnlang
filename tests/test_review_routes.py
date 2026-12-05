import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.dialects import sqlite

from app.api.review_routes import create_app_review, create_reel_review
from app.models.review import ReviewType
from app.schemas.review import CreateReviewRequest


class ReviewRouteTests(unittest.TestCase):
    def test_creates_app_review_without_a_video_target(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.add.side_effect = lambda review: (
            setattr(review, "id", uuid4()),
            setattr(review, "created_at", datetime.now(timezone.utc)),
        )

        response = create_app_review(
            CreateReviewRequest(comment="Great app"),
            user,
            db,
        )

        review = db.add.call_args.args[0]
        self.assertEqual(review.user_id, user.id)
        self.assertEqual(review.review_type, ReviewType.APP)
        self.assertIsNone(review.video_id)
        self.assertEqual(response.comment, "Great app")
        self.assertEqual(response.review_type, ReviewType.APP)
        db.commit.assert_called_once()
        db.refresh.assert_called_once_with(review)

    def test_creates_reel_review_for_a_processed_user_reel(self) -> None:
        user = SimpleNamespace(id=uuid4())
        video = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalar.return_value = video
        db.add.side_effect = lambda review: (
            setattr(review, "id", uuid4()),
            setattr(review, "created_at", datetime.now(timezone.utc)),
        )

        response = create_reel_review(
            "Abc123",
            CreateReviewRequest(comment="Helpful reel"),
            user,
            db,
        )

        query = str(db.scalar.call_args.args[0].compile(dialect=sqlite.dialect()))
        self.assertIn("user_videos.user_id = ?", query)
        self.assertIn("videos.shortcode = ?", query)
        self.assertIn("videos.is_stored IS 1", query)
        self.assertIn("videos.is_processed IS 1", query)
        review = db.add.call_args.args[0]
        self.assertEqual(review.review_type, ReviewType.VIDEO)
        self.assertEqual(review.video_id, video.id)
        self.assertEqual(response.comment, "Helpful reel")
        self.assertEqual(response.video_id, video.id)
        db.commit.assert_called_once()

    def test_rejects_reel_review_when_reel_is_not_processed_for_user(self) -> None:
        user = SimpleNamespace(id=uuid4())
        db = Mock()
        db.scalar.return_value = None

        with self.assertRaises(HTTPException) as error:
            create_reel_review(
                "Abc123",
                CreateReviewRequest(comment="Review"),
                user,
                db,
            )

        self.assertEqual(error.exception.status_code, 403)
        self.assertEqual(error.exception.detail["code"], "reel_not_processed")
        db.add.assert_not_called()
        db.commit.assert_not_called()

    def test_rejects_invalid_shortcode_before_querying_database(self) -> None:
        db = Mock()

        with self.assertRaises(HTTPException) as error:
            create_reel_review(
                "../Abc123",
                CreateReviewRequest(comment="Review"),
                SimpleNamespace(id=uuid4()),
                db,
            )

        self.assertEqual(error.exception.status_code, 400)
        db.scalar.assert_not_called()


if __name__ == "__main__":
    unittest.main()
