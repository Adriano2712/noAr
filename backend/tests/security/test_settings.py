import pytest
from pydantic import ValidationError

from noar.core.config import Settings

DATABASE_URL = "postgresql+asyncpg://noar:noar@localhost:5432/noar"


def make(secret: str) -> Settings:
    # _env_file=None: only what the test passes, never a developer's .env.
    return Settings(database_url=DATABASE_URL, api_secret_key=secret, _env_file=None)  # type: ignore[arg-type, call-arg]


def test_rejects_a_short_jwt_secret() -> None:
    with pytest.raises(ValidationError, match="api_secret_key"):
        make("x" * 31)


def test_accepts_a_32_character_jwt_secret() -> None:
    assert make("x" * 32).api_secret_key == "x" * 32
