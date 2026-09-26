import re
from urllib.parse import urlparse


class URLService:

    SUPPORTED_DOMAINS = {
        "instagram.com",
        "www.instagram.com",
    }

    def validate(self, url: str) -> bool:

        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False

        hostname = parsed.hostname

        if hostname not in self.SUPPORTED_DOMAINS:
            return False

        return True

    def get_shortcode(self, url: str) -> str:

        match = re.search(
            r"/(?:reel|reels)/([^/?]+)",
            url,
        )

        if not match:
            raise ValueError(
                "Could not extract Instagram shortcode"
            )

        return match.group(1)

    def get_source(self, url: str) -> str:

        return "instagram"