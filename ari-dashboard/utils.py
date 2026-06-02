from sqlalchemy.orm import Session
from database.models import User, Interview, ResponseMetadata, ResponseEvaluation, Question
from database.db import SessionLocal

def get_all_users():
    with SessionLocal() as db:
        return db.query(User).all()

def get_user_interviews(user_id: int):
    with SessionLocal() as db:
        return db.query(Interview).filter(Interview.user_id == user_id).all()

def get_interview_details(interview_id: str):
    with SessionLocal() as db:
        responses = (
            db.query(ResponseMetadata, ResponseEvaluation, Question)
            .join(ResponseEvaluation, ResponseEvaluation.response_id == ResponseMetadata.id)
            .join(Question, Question.id == ResponseMetadata.question_id)
            .filter(ResponseMetadata.interview_id == interview_id)
            .all()
        )
        return responses