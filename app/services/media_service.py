import subprocess
from pathlib import Path
import re

import yt_dlp

from app.config import settings


class MediaService:

    def download_reel(self, url: str) -> tuple[str, str, str]:

        match = re.search(
            r"instagram\.com/(?:reel|reels|p)/([^/?]+)",
            url
        )

        if not match:
            raise ValueError("Invalid Instagram Reel URL")

        shortcode = match.group(1)

        reel_dir = settings.video_storage_path / shortcode
        reel_dir.mkdir(parents=True, exist_ok=True)

        video_path = reel_dir / f"{shortcode}.mp4"
        options = {
            "outtmpl": str(reel_dir / f"{shortcode}.%(ext)s"),
            "format": "best",
            "merge_output_format": "mp4",
            "noplaylist": True,
            "writethumbnail": True,
            "writeinfojson": True,
            "getcomments": False,
            "clean_infojson": True,
        }

        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([url])

            if not video_path.exists() or video_path.stat().st_size == 0:
                raise FileNotFoundError(
                    f"Instagram reel download failed: {video_path}"
                )

        except (FileNotFoundError, ValueError):
            raise

        except Exception as e:
            raise RuntimeError(
                f"Failed to download Instagram reel: {shortcode}"
            ) from e

        audio_path = settings.video_storage_path / shortcode / "audio.wav"

        return str(video_path), str(audio_path), shortcode


    def extract_audio(self, video_path: Path, audio_path: Path) -> None:
        video_path = Path(video_path)
        audio_path = Path(audio_path)

        """Extract mono 16kHz WAV audio from a video file using ffmpeg."""
        audio_path.parent.mkdir(parents=True, exist_ok=True)

        cmd = [
            "ffmpeg", "-y", "-i", str(video_path),
            "-vn", "-acodec", "pcm_s16le",
            "-ar", "16000", "-ac", "1",
            str(audio_path)
        ]

        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # run ffmpeg...