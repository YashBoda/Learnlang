from pathlib import Path

from app.services.media_service import MediaService


INSTAGRAM_REEL_URL = "https://www.instagram.com/reel/Dg1bKCGCPSy/?knvt=MXA4aGN6b2d6eTNtcg=="


def main() -> int:
    if "replace-with-shortcode" in INSTAGRAM_REEL_URL:
        raise ValueError("Set INSTAGRAM_REEL_URL to the reel you want to test.")

    media_service = MediaService()
    video_path, audio_path, shortcode = media_service.download_reel(
        INSTAGRAM_REEL_URL
    )
    downloaded_video = Path(video_path)
    extracted_audio = Path(audio_path)
    media_service.extract_audio(downloaded_video, extracted_audio)

    print(
        f"Downloaded reel {shortcode}: {downloaded_video} "
        f"({downloaded_video.stat().st_size} bytes)"
    )
    print(
        f"Extracted audio: {extracted_audio} "
        f"({extracted_audio.stat().st_size} bytes)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
