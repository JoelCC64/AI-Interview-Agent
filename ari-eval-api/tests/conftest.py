import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings

@pytest.fixture
def client():
    settings.USE_MOCK_DB = True
    return TestClient(app)

@pytest.fixture
def sample_evaluation_input():
    return {
        "interview_id": "test-interview-123",
        "question_id": 1,
        "given_answer": "JavaScript is a versatile language."
    }