"""Test setup: an isolated database and upload folder, and no real credentials."""
import os
import tempfile

_tmp = tempfile.mkdtemp(prefix="clearcar-tests-")
os.environ.update({
    "DATABASE_URL": f"sqlite:///{_tmp}/test.db",
    "UPLOAD_DIR": f"{_tmp}/uploads",
    "DAMAGE_MODEL_PATH": f"{_tmp}/missing.pt",
    "PRICE_MODEL_PATH": f"{_tmp}/missing.joblib",
    "REDIS_URL": "",
    "OPENAI_API_KEY": "",
    "RAPIDAPI_KEY": "",
    "INVINCIBLE_OCEAN_CLIENT_ID": "",
    "USE_CELERY": "false",
    "USE_MOCK_RTO": "true",
    "RATE_LIMIT_PER_MINUTE": "10",
})

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient


@pytest.fixture(scope="session", autouse=True)
def database():
    """Build the schema with the real migrations, so they are tested too."""
    command.upgrade(Config("alembic.ini"), "head")


@pytest.fixture
def client():
    import rate_limit
    from main import app
    rate_limit._hits.clear()
    return TestClient(app)
