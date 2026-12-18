from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Isolated Database Pools
    database_admin_url: str = (
        "postgresql+asyncpg://cre_admin:cre_admin_dev_pass@localhost:5432/cre_nexus"
    )
    database_readonly_url: str = (
        "postgresql+asyncpg://cre_ro_user:cre_ro_dev_pass@localhost:5432/cre_nexus"
    )

    # OpenAI Production Models (Switch OPENAI_SQL_MODEL=gpt-6.2-sol for live demos if desired)
    openai_api_key: SecretStr = SecretStr("")
    openai_sql_model: str = "gpt-6-luna"
    openai_fast_model: str = "gpt-6-luna"
    openai_embedding_model: str = "text-embedding-3-small"
    embedding_dim: int = 1536

    # CORS & Agent Guardrails
    allowed_origins: str = "http://localhost:4200"
    sql_max_retries: int = 3
    sql_default_limit: int = 1000

    @property
    def postgres_checkpoint_url(self) -> str:
        """Converts SQLAlchemy asyncpg URI into standard psycopg3 URI for LangGraph."""
        return self.database_admin_url.replace("postgresql+asyncpg://", "postgresql://")

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


settings = Settings()