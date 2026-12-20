from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    github_token: str = ""
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-20b"

    aws_region: str = "us-east-1"
    aws_access_key_id: str = "repocompass-cache"


    environment: str = "development"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()