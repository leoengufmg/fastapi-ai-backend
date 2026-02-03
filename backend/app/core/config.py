from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "FastAPI AI Platform"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/v1"

    SECRET_KEY: str = "change-me"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    DATABASE_URL: str = "sqlite:///./app.db"

    LLM_PROVIDER: str = "mock"  # mock | bedrock
    BEDROCK_LIVE: bool = False
    BEDROCK_MODEL_ID: str = ""
    AWS_REGION: str = "us-east-1"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()