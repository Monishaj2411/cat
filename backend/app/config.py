from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str
    jwt_secret: str = Field(min_length=32)
    token_minutes: int = 60
    frontend_origin: str = "http://localhost:5173"
    cookie_secure: bool = False
    direct_database_url: str = ""  # used by migrations
    piston_url: str = ""  # self-hosted Piston
    llm_provider: str = ""
    llm_model: str = ""
    llm_api_key: str = ""  # backend only; Ollama needs none
    llm_base_url: str = ""
    assessment_minutes: int = 30
    mock_executor: bool = False
    judge0_url: str = ""
    judge0_auth_header: str = ""
    judge0_auth_value: str = ""
    judge0_host: str = ""


settings = Settings()
