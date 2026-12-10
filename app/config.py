from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite:///./branding.db"
    api_key: str = "change-me"
    openai_api_key: str | None = None
    google_service_account_json: str | None = None
    cors_origins: str = "https://chat.openai.com,https://chatgpt.com"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
