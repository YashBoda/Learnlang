import subprocess
from pathlib import Path
import instaloader
import re

from app.config import settings

# import yt_dlp


class MediaService:


    # def download_video(
    #     self,
    #     url: str,
    #     video_id: str,
    # ) -> Path:

    #     output_template = str(
    #         self.video_path / f"{video_id}.%(ext)s"
    #     )

    #     options = {
    #         "outtmpl": output_template,
    #         "format": "best[ext=mp4]/best",
    #         "quiet": True,
    #         "noplaylist": True,
    #     }

    #     with yt_dlp.YoutubeDL(options) as ydl:
    #         info = ydl.extract_info(
    #             url,
    #             download=True,
    #         )

    #     downloaded_path = Path(
    #         ydl.prepare_filename(info)
    #     )

    #     return downloaded_path

    def download_reel(self, url: str) -> tuple[str, str, str]:
        match = re.search(
            r"instagram\.com/(?:reel|reels|p)/([^/?]+)",
            url
        )

        if not match:
            raise ValueError("Invalid Instagram Reel URL")

        shortcode = match.group(1)

        output_dir = settings.video_storage_path
        output_dir.mkdir(parents=True, exist_ok=True)

        L = instaloader.Instaloader(
            dirname_pattern=str(output_dir),
            filename_pattern="{shortcode}"
        )

        post = instaloader.Post.from_shortcode(
            L.context,
            shortcode
        )

        L.download_post(
            post,
            target=shortcode
        )

        video_path = output_dir / f"{shortcode}.mp4"

        if not video_path.exists():
            raise FileNotFoundError(
                f"Downloaded video not found: {video_path}"
            )

        # print(f"Video downloaded successfully: {video_path.name}")
        audio_path_local = f'Extracted Audios\\{shortcode}\\audio.wav'
        return str(video_path),audio_path_local, shortcode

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