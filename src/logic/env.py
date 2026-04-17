import logging
import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "gemini")

    # Ollama
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://192.168.68.190:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "gemma4:latest")

    # Gemini
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")

    # Optional Azure Function auth
    FUNCTION_API_KEY: str = os.getenv("FUNCTION_API_KEY", "")

    # Logging control
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()

def get_log_level():
    return getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)


def get_llm_config():
    if settings.LLM_PROVIDER.lower() == "ollama":
        return {
            "base_url": settings.OLLAMA_BASE_URL,
            "model": settings.OLLAMA_MODEL,
            "provider": "ollama"
        }
    return {
        "api_key": settings.GOOGLE_API_KEY,
        "provider": "gemini"
    }
