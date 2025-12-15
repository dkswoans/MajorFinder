from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    data_go_kr_service_key: str
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"

    groq_api_key: str | None = None
    groq_model: str = "llama-3.1-8b-instant"

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    chroma_persist_dir: str = "./backend/storage/chroma"

    app_host: str = "0.0.0.0"
    app_port: int = 8000

    mcp_host: str = "0.0.0.0"
    mcp_port: int = 8765


settings = Settings()
