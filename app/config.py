from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    gemini_fallback_model: str = "gemini-3.1-flash-lite"
    gemini_temperature: float = 0.2
    gemini_timeout: float = 30.0
    prompt_path: Path = BASE_DIR / "prompts" / "resumo_chamado.md"


@lru_cache
def get_settings() -> Settings:
    return Settings()


@lru_cache
def load_system_prompt() -> str:
    return get_settings().prompt_path.read_text(encoding="utf-8")
