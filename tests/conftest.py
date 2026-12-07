import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import app, get_service
from app.service import KnowledgeService


class FakeGenerator:
    """Stands in for an LLM so tests are fast, free and deterministic."""

    name = "fake"

    def __init__(self) -> None:
        self.calls = 0

    def generate(self, question, passages):
        self.calls += 1
        return f"Answer based on {passages[0].chunk.source} [1]"


@pytest.fixture
def settings():
    return Settings(llm_provider="extractive")


@pytest.fixture
def service(settings):
    return KnowledgeService(settings)


@pytest.fixture
def client(service):
    app.dependency_overrides[get_service] = lambda: service
    yield TestClient(app)
    app.dependency_overrides.clear()
