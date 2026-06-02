from sqlalchemy import select
from .db import SessionLocal
from .models import Question, JobPosition
import logging

logger = logging.getLogger(__name__)

def get_questions_by_job_position_id(job_position_id: int) -> list:
    """
    Get questions associated with a specific job position by its ID.
    
    Args:
        job_position_id (int): ID del job_position
        
    Returns:
        List of questions with their details.
    """
    session = SessionLocal()
    try:
        logger.info(f"Buscando preguntas para job_position_id: {job_position_id}")
        
        query = select(Question, JobPosition.title).join(
            JobPosition,
            Question.job_position_id == JobPosition.id
        ).where(Question.job_position_id == job_position_id).order_by(Question.id).limit(1)
        
        results = session.execute(query).all()

        questions = []
        for question, job_title in results:
            question_dict = {
                "id": question.id,
                "text": question.text,
                "relevance_weight": question.relevance_weight,
                "expected_response": question.expected_response,
                "job_title": job_title
            }
            questions.append(question_dict)
            logger.info(f"Pregunta agregada: {question.text[:50]}...")
            
        logger.info(f"Total preguntas devueltas: {len(questions)}")
        return questions
        
    except Exception as e:
        logger.error(f"Error obteniendo preguntas: {e}")
        return []
    finally:
        session.close()