import os
from sqlalchemy import create_engine, Column, String, Text, TIMESTAMP, ForeignKey, Integer, DECIMAL
from sqlalchemy.sql import func
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import logging

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError(" Database URL not found.")

try:
    engine = create_engine(
        DATABASE_URL, 
        echo=True, 
        pool_pre_ping=True,
        pool_recycle=300
    )
    
    with engine.connect() as connection:
        logger.info("Successfully connected to the database.")
        
except Exception as e:
    logger.error(f"Error Database connection: {e}")
    raise

Base = declarative_base()

class JobPosition(Base):
    __tablename__ = "job_positions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String, default="Anonymous", nullable=False)
    email = Column(String, unique=True, nullable=False, default="anonymous@example.com")
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

class Interview(Base):
    __tablename__ = "interviews"
    id = Column(String(40), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    score_total = Column(DECIMAL(5, 2), default=0.0)
    final_feedback = Column(Text)
    status = Column(String, default='OPEN')
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

class Question(Base):
    __tablename__ = "questions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(Text, nullable=False)
    job_position_id = Column(Integer, ForeignKey("job_positions.id"))
    relevance_weight = Column(Integer, nullable=True)
    expected_response = Column(String)
    notes = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

class ResponseMetadata(Base):
    __tablename__ = "responses_metadata"
    id = Column(Integer, primary_key=True, autoincrement=True)
    interview_id = Column(String(40), ForeignKey("interviews.id"))
    question_id = Column(Integer, ForeignKey("questions.id"))
    answer_text = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

class ResponseEvaluation(Base):
    __tablename__ = "response_evaluations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    response_id = Column(Integer, ForeignKey("responses_metadata.id"))
    score = Column(DECIMAL(5, 2), default=0.0)
    calc_score = Column(DECIMAL(5, 2))
    llm_feedback = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

try:
    Base.metadata.create_all(bind=engine)
    logger.info("Tables created successfully.")
except Exception as e:
    logger.error(f"Error creating tables {e}")