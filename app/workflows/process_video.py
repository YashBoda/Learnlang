from app.services.url_service import URLService
from app.services.get_translation import get_translation


class ProcessVideoWorkflow:
    def __init__(self):
        self.url_service = URLService()

    def execute(self, user_id: object, url: str) -> dict:
        if not self.url_service.validate(url):
            raise ValueError("Unsupported or invalid URL")

        self.url_service.get_shortcode(url)
        _, translated_json = get_translation(url)
        return translated_json