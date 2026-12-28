import pytest
from fastapi.testclient import TestClient

from sdc.agent.graph import build_graph
from sdc.api.main import create_app


@pytest.fixture
def graph():
    return build_graph()


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"
