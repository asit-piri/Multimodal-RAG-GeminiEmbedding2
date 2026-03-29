from openai import OpenAI
from app.config import settings


def get_euri_client() -> OpenAI:
    return OpenAI(
        api_key=settings.EURI_API_KEY,
        base_url=settings.EURI_BASE_URL,
    )
