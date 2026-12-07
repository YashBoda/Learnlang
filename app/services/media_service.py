import base64
import json
import math
import re
import subprocess
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import yt_dlp

from app.config import settings


class MediaService:

    def get_reel_duration_seconds(self, shortcode: str) -> float | None:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", shortcode):
            raise ValueError("Invalid Instagram reel shortcode")

        video_storage_path = settings.video_storage_path.resolve()
        info_path = (
            video_storage_path / shortcode / f"{shortcode}.info.json"
        ).resolve()
        try:
            info_path.relative_to(video_storage_path)
        except ValueError as exc:
            raise ValueError("Invalid reel metadata path") from exc

        try:
            info = json.loads(info_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        if not isinstance(info, dict):
            return None

        durations = []
        top_level_duration = self._valid_duration(info.get("duration"))
        if top_level_duration is not None:
            durations.append(top_level_duration)

        formats = info.get("formats")
        if isinstance(formats, list):
            for format_info in formats:
                if not isinstance(format_info, dict):
                    continue
                url = format_info.get("url")
                if not isinstance(url, str):
                    continue
                efg_values = parse_qs(urlsplit(url).query).get("efg", [])
                for efg in efg_values:
                    try:
                        decoded_efg = base64.urlsafe_b64decode(
                            efg + "=" * (-len(efg) % 4)
                        ).decode("utf-8")
                        stream_info = json.loads(decoded_efg)
                    except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
                        continue
                    if isinstance(stream_info, dict):
                        duration = self._valid_duration(
                            stream_info.get("duration_s")
                        )
                        if duration is not None:
                            durations.append(duration)

        return max(durations) if durations else None

    @staticmethod
    def _valid_duration(value: object) -> float | None:
        if (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            and value >= 0
        ):
            return float(value)
        return None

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