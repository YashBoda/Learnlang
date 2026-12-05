import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from app.services.video_service import get_video, get_video_thumbnail


class VideoServiceTests(unittest.TestCase):
    def test_serves_video_from_shortcode_subfolder(self) -> None:
        shortcode = "Abc123"
        with tempfile.TemporaryDirectory() as temp_dir:
            video_path = Path(temp_dir) / shortcode / f"{shortcode}.mp4"
            video_path.parent.mkdir()
            video_path.write_bytes(b"video")

            with patch(
                "app.services.video_service.settings",
                SimpleNamespace(video_storage_path=Path(temp_dir)),
            ):
                response = get_video(f"{shortcode}.mp4")

        self.assertEqual(Path(response.path), video_path)

    def test_serves_thumbnail_from_shortcode_subfolder(self) -> None:
        shortcode = "Abc123"
        with tempfile.TemporaryDirectory() as temp_dir:
            thumbnail_path = Path(temp_dir) / shortcode / f"{shortcode}.jpg"
            thumbnail_path.parent.mkdir()
            thumbnail_path.write_bytes(b"thumbnail")

            with patch(
                "app.services.video_service.settings",
                SimpleNamespace(video_storage_path=Path(temp_dir)),
            ):
                response = get_video_thumbnail(shortcode)

        self.assertEqual(Path(response.path), thumbnail_path)


if __name__ == "__main__":
    unittest.main()
