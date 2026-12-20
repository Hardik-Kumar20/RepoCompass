from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    github_token: str = ""
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-20b"

    aws_region: str = "us-east-1"
    dynamodb_table_name: str = "repocompass-cache"

    allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"


    environment: str = "development"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()