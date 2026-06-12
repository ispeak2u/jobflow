from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"
    rapidapi_key: str = ""
    jsearch_base_url: str = "https://jsearch.p.rapidapi.com"
    database_url: str = "sqlite:///./talentflow.db"
    search_cache_hours: int = 4
    frontend_origin: str = "http://localhost:5173"

    resumes_dir: Path = BASE_DIR / "resumes"
    screenshots_dir: Path = BASE_DIR / "screenshots"


settings = Settings()
settings.resumes_dir.mkdir(parents=True, exist_ok=True)
settings.screenshots_dir.mkdir(parents=True, exist_ok=True)
