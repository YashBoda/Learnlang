import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

from app.services.media_service import MediaService


class MediaServiceTests(unittest.TestCase):
    def test_download_reel_uses_yt_dlp_and_returns_the_downloaded_file(self) -> None:
        shortcode = "DgCDk2jKrA1"
        url = f"https://www.instagram.com/reel/{shortcode}/?dmpr=example"

        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            reel_dir = output_dir / shortcode
            video_path = reel_dir / f"{shortcode}.mp4"
            downloader = Mock()

            def download(urls: list[str]) -> None:
                self.assertEqual(urls, [url])
                self.assertTrue(reel_dir.is_dir())
                video_path.write_bytes(b"video")

            downloader.download.side_effect = download
            youtube_dl = MagicMock()
            youtube_dl.return_value.__enter__.return_value = downloader

            with (
                patch(
                    "app.services.media_service.settings",
                    SimpleNamespace(video_storage_path=output_dir),
                ),
                patch("app.services.media_service.yt_dlp.YoutubeDL", youtube_dl),
            ):
                result = MediaService().download_reel(url)

        self.assertEqual(
            result,
            (
                str(video_path),
                str(reel_dir / "audio.wav"),
                shortcode,
            ),
        )
        youtube_dl.assert_called_once_with(
            {
                "outtmpl": str(reel_dir / f"{shortcode}.%(ext)s"),
                "format": "best",
                "merge_output_format": "mp4",
                "noplaylist": True,
                "writethumbnail": True,
                "writeinfojson": True,
                "getcomments": False,
                "clean_infojson": True,
            }
        )

    def test_download_reel_rejects_non_instagram_reel_urls(self) -> None:
        with self.assertRaisesRegex(ValueError, "Invalid Instagram Reel URL"):
            MediaService().download_reel("https://example.com/video")


if __name__ == "__main__":
    unittest.main()
