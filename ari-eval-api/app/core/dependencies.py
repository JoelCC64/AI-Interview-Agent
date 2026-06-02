from typing import Generator
from sqlalchemy.orm import Session
from app.models.database import SessionLocal
from app.services.evaluation_service import EvaluationService
from app.services.database_service import DatabaseService
from app.core.config import settings

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_evaluation_service():
    return EvaluationService()

def get_database_service():
    return DatabaseService(use_mock=settings.USE_MOCK_DB)