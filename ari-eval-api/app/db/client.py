from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import DECIMAL
from app.models.database import engine, Question, ResponseMetadata, ResponseEvaluation, Interview, User
from typing import Optional, Dict, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class DBClient:
    def __init__(self):
        logger.info("🔌 [DB CLIENT] Initialize database connection")
        try:
            with SessionLocal() as session:
                user_count = session.query(User).count()
                logger.info(f"[DB CLIENT]: Successfully connected. User count: {user_count}")
        except Exception as e:
            logger.error(f"[DB CLIENT]: Error en conexión inicial: {e}")

    def get_question_details_by_id(self, question_id: int) -> Optional[Dict[str, Any]]:
        """
        Gets the details of a question by its ID.
        """
        
        with SessionLocal() as session:
            try:
                question = session.query(Question).filter(Question.id == question_id).first()
                
                if not question:
                    logger.warning(f"Question ID: {question_id} not found")
                    return None
                
                result = {
                    'question': question.text,
                    'correct_answer': question.expected_response,
                    'ponderation': question.relevance_weight or 1
                }
                
                logger.info(f"Question ID: {question_id} found: {question.text[:50]}...")
                return result
                
            except SQLAlchemyError as e:
                logger.error(f"Error Question ID: {question_id}: {e}")
                return None

    def create_interview_instance(self, thread_id: str) -> Optional[Dict[str, Any]]:
        """
        Creates a new interview instance in the database.
        """
        
        with SessionLocal() as session:
            try:
                anonymous_user = session.query(User).filter(User.email == "anonymous@example.com").first()
                
                if not anonymous_user:
                    logger.error("User 'Anonymous' not found, creating a new one.")

                    anonymous_user = User(
                        full_name="Anonymous",
                        email="anonymous@example.com"
                    )
                    session.add(anonymous_user)
                    session.flush() 
                    logger.info(f"User created : User ID: {anonymous_user.id}")
                
                existing_interview = session.query(Interview).filter(Interview.id == thread_id).first()
                if existing_interview:
                    logger.warning(f"Interview ID {thread_id}  already exists for User ID: {existing_interview.user_id}")
                    session.commit() 
                    return {
                        'interview_id': existing_interview.id,
                        'user_id': existing_interview.user_id,
                        'status': existing_interview.status,
                        'created_at': existing_interview.created_at,
                        'already_exists': True
                    }
                
                new_interview = Interview(
                    id=thread_id,
                    user_id=anonymous_user.id,
                    status='OPEN',
                    score_total=0.0
                )
                
                session.add(new_interview)
                session.commit()
                
                result = {
                    'interview_id': new_interview.id,
                    'user_id': new_interview.user_id,
                    'status': new_interview.status,
                    'created_at': new_interview.created_at,
                    'already_exists': False
                }
                
                logger.info(f"Interview created for Interview ID: {thread_id}")
                return result
                
            except SQLAlchemyError as e:
                session.rollback()
                logger.error(f"Error Interview ID: {thread_id}: {e}")
                return None

    def update_evaluation_results(self, evaluation_data: Dict[str, Any]) -> bool:
        """
        Saves the evaluation results in the database.
        """
        
        with SessionLocal() as session:
            try:
                interview = session.query(Interview).filter(Interview.id == evaluation_data['interview_id']).first()
                if not interview:
                    logger.error(f"Interview ID {evaluation_data['interview_id']} not found")
                    return False
                
                logger.info(f" Found Interview ID: {interview.id}")
                
                response_metadata = ResponseMetadata(
                    interview_id=evaluation_data['interview_id'],
                    question_id=evaluation_data['question_id'],
                    answer_text=evaluation_data['given_answer']
                )
                session.add(response_metadata)
                session.flush()
                
                logger.info(f"Response Metadata Created ID: {response_metadata.id}")
                
                response_evaluation = ResponseEvaluation(
                    response_id=response_metadata.id,
                    score=evaluation_data['score'],
                    calc_score=evaluation_data['calc_score'],
                    llm_feedback=evaluation_data['feedback']
                )
                session.add(response_evaluation)
                interview_id_str = evaluation_data['thread_id']
                current_final_score = evaluation_data['puntuacion_final']

                interview = session.query(Interview).filter(Interview.id == interview_id_str).first()

                if not interview:
                    print("El id de la entrevista no se ha encontrado")
                else:
                    print(f'Entrevista encontrada con id: {interview_id_str}')
                    if interview.status != 'In_Progress':
                        interview.status = 'In_Progress'
                        print(f'Status de la entrevista cambiada a In progress')
                    if interview.final_feedback:
                        interview.final_feedback = ""
                        print('Final_feedback se encuentra sin datos')
            
                if interview.score_total is None:
                    interview.score_total = DECIMAL(0.0)
                interview.score_total = interview.score_total + DECIMAL(str(current_final_score))
                print('score_total actualizado uwu')

                session.commit()
                
                evaluation_data['response_id'] = response_metadata.id
                
                logger.info(f"Response Evaluation Saved for Response ID: {response_metadata.id}")
                return True
                
            except SQLAlchemyError as e:
                session.rollback()
                logger.error(f"Error Response: {e}")
                return False

    def _calculate_interview_total_score(self, session, interview_id: str) -> Optional[float]:
        """
        Calculate the total score for an interview based on its evaluations.
        """
        try:
            evaluations = session.query(ResponseEvaluation)\
                .join(ResponseMetadata)\
                .filter(ResponseMetadata.interview_id == interview_id)\
                .all()
            
            if not evaluations:
                return 0.0
            
            total_calc_score = sum(float(eval.calc_score) for eval in evaluations if eval.calc_score)
            avg_score = total_calc_score / len(evaluations) if evaluations else 0.0
            
            return round(avg_score, 2)
            
        except Exception as e:
            logger.error(f"Error Responses Evaluation: {e}")
            return None
    
    def create_candidate_and_update_interview(self, name: str, interview_id: str) -> Optional[Dict[str, Any]]:
        """
        Creates a new user/candidate and updates the interview with the user_id.
        """
        
        with SessionLocal() as session:
            try:

                interview = session.query(Interview).filter(Interview.id == interview_id).first()
                if not interview:
                    logger.error(f"Interview ID {interview_id} not found")
                    return None
                
                email_base = name.lower().replace(" ", ".").replace("ñ", "n")
                import re
                email_base = re.sub(r'[^a-z0-9.]', '', email_base)
                candidate_email = f"{email_base}@anyone.ai"
                
                existing_user = session.query(User).filter(User.email == candidate_email).first()
                
                if existing_user:
                    logger.info(f"Found user: {candidate_email}")
                    user = existing_user
                else:
                    user = User(
                        full_name=name.strip(),
                        email=candidate_email
                    )
                    session.add(user)
                    session.flush()  
                    logger.info(f"User: {name} ({candidate_email}) con ID: {user.id}")
                
                interview.user_id = user.id
                session.commit()
                
                result = {
                    'user_id': user.id,
                    'interview_id': interview.id,
                    'name': user.full_name,
                    'email': user.email,
                    'created_at': user.created_at,
                    'already_exists': existing_user is not None
                }
                
                logger.info(f"Interview {interview_id} updated with user_id: {user.id}")
                return result
                
            except SQLAlchemyError as e:
                session.rollback()
                logger.error(f"Error: {e}")
                return None

    def update_interview_score(self, interview_id: str, score_to_add: float) -> bool:
        """
        Updates the interview score_total by adding the new score (accumulative).
        """
        logger.info(f"update score total para interview: {interview_id} (+{score_to_add})")
        
        with SessionLocal() as session:
            try:
                interview = session.query(Interview).filter(Interview.id == interview_id).first()
                
                if not interview:
                    logger.error(f"Interview con ID {interview_id} not found")
                    return False
                
                current_score = float(interview.score_total) if interview.score_total else 0.0
                new_total_score = current_score + score_to_add
                
                interview.score_total = new_total_score
                
                if interview.status == 'OPEN':
                    interview.status = 'IN_PROGRESS'
                    logger.info(f"Status cambiado de OPEN a IN_PROGRESS")
                
                session.commit()
                
                logger.info(f"Score actualizado: {current_score} + {score_to_add} = {new_total_score}")
                logger.info(f"Status actual: {interview.status}")
                
                return True
                
            except SQLAlchemyError as e:
                session.rollback()
                logger.error(f"Error SQL al actualizar score: {e}")
                return False