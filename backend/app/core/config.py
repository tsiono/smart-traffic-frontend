from functools import lru_cache
from typing import List, Optional

from pydantic_settings import BaseSettings
from pydantic import field_validator


class Settings(BaseSettings):
    PROJECT_NAME: str = "Smart Traffic Management System"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "change-this-in-production"  # Sprint 1 default

    POSTGRES_SERVER: str = "db"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "meronyeyenekonjo24"
    POSTGRES_DB: str = "smart_traffic"

    SQLALCHEMY_DATABASE_URI: Optional[str] = None

    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost",
        "http://localhost:8000",
        "http://localhost:3000",
    ]

    model_config = {
        "case_sensitive": True,
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }

    @field_validator("SQLALCHEMY_DATABASE_URI", mode="before")
    def assemble_db_connection(cls, v, info):
        vals = info.data

        if v:
            return v

        return (
            f"postgresql+psycopg2://{vals['POSTGRES_USER']}:{vals['POSTGRES_PASSWORD']}@"
            f"{vals['POSTGRES_SERVER']}:{vals['POSTGRES_PORT']}/"
            f"{vals['POSTGRES_DB']}"
        )


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
