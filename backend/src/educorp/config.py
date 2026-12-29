from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações tipadas carregadas de variaveis de ambiente ou arquivo .env"""

    app_env: str = "dev"
    database_url: str = "postgresql+asyncpg://educorp:educorp@localhost:5432/educorp"
    keycloak_issuer: str = "http://localhost:8080/realms/educorp"
    keycloak_audience: str = "educorp-web"
    litellm_base_url: str = "http://localhost:4000/v1"
    litellm_api_key: str = "sk-educorp-local"
    mcp_server_url: str = "http://localhost:8001/mcp"
    langfuse_host: str = ""
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

@lru_cache
def get_settings() -> Settings:
    """Retorna instancia única (cacheada) de Settings para evitar reler o .env a cada request"""

    return Settings()