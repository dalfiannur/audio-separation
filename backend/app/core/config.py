from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://dev:dev@localhost:5432/stem_separator"
    redis_url: str = "redis://localhost:6379/0"
    storage_backend: str = "local"
    storage_path: str = "data"
    cors_origins: list[str] = ["http://localhost:5173"]

    model_config = {"env_prefix": "STEM_"}


settings = Settings()
