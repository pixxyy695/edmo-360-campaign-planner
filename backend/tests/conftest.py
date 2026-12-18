import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def client():
    settings = Settings(
        secret_key="test-secret-key",
        database_url="sqlite://",
        cors_origins="http://localhost:5173",
        text_provider="template",
        llm_api_key="",
        access_token_expire_minutes=60,
    )
    application = create_app(settings)
    with TestClient(application) as test_client:
        yield test_client
