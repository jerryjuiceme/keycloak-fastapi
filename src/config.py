from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

LOG_DEFAULT_FORMAT = (
    "[%(asctime)s.%(msecs)03d] %(module)10s: %(lineno)-3d %(levelname)-7s - %(message)s"
)


BASE_DIR = Path(__file__).parent.parent


class ModeConfig(BaseModel):
    mode: Literal["TEST", "DEV", "PROD"] = "DEV"


class KeycloakConfig(BaseModel):
    server_url: str
    realm: str
    client_id: str
    client_secret: str


class DatabaseConfig(BaseModel):
    host: str
    port: int
    username: str
    password: str
    database: str

    echo: bool = False
    echo_pool: bool = False
    pool_size: int = 50
    max_overflow: int = 10
    naming_convention: dict[str, str] = {
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }

    @property
    def DATABASE_URL_asyncpg(self) -> str:
        return f"postgresql+asyncpg://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"


class ApiV1Prefix(BaseModel):
    prefix: str = "/v1"


class ApiPrefix(BaseModel):
    prefix: str = "/api"
    v1: ApiV1Prefix = ApiV1Prefix()


class LoggingConfig(BaseModel):
    log_level: Literal["DEBUG", "INFO", "ERROR", "WARNING", "CRITICAL"]
    log_format: str = LOG_DEFAULT_FORMAT
    datefmt: str = "%Y-%m-%d %H:%M:%S"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(
            str(BASE_DIR / ".env.template"),
            str(BASE_DIR / ".env"),
        ),
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="APP_CONFIG__",
        extra="allow",
    )

    # logging: LoggingConfig
    api: ApiPrefix = ApiPrefix()
    modeconf: ModeConfig
    db: DatabaseConfig
    keycloak: KeycloakConfig

    base_dir: Path = BASE_DIR

    # ---------- app ----------
    project_name: str
    base_url: str
    secret_key: str
    cors_origins: list[str]
    version: str
    debug: bool = True

    @property
    def token_url(self) -> str:
        return f"{self.keycloak.server_url}/realms/{self.keycloak.realm}/protocol/openid-connect/token"

    @property
    def auth_url(self) -> str:
        return f"{self.keycloak.server_url}/realms/{self.keycloak.realm}/protocol/openid-connect/auth"

    @property
    def logout_url(self) -> str:
        return f"{self.keycloak.server_url}/realms/{self.keycloak.realm}/protocol/openid-connect/logout"

    @property
    def userinfo_url(self) -> str:
        return f"{self.keycloak.server_url}/realms/{self.keycloak.realm}/protocol/openid-connect/userinfo"

    @property
    def redirect_uri(self) -> str:
        return f"{self.base_url}{self.api.prefix}{self.api.v1.prefix}/login/callback"

    @property
    def jwks_url(self) -> str:
        return f"{self.keycloak.server_url}/realms/{self.keycloak.realm}/protocol/openid-connect/certs"


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore


settings = get_settings()
