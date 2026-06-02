import os
import uuid # Revisar si se la va a usar en el futuro
from datetime import datetime #para la data de rastreo
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey, TIMESTAMP, DECIMAL
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql import func

load_dotenv()

# --- Configuración de SQLAlchemy ---
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("La URL de la base de datos (DATABASE_URL) no está configurada en .env")

engine = create_engine(DATABASE_URL, echo=True)
Base = declarative_base()

# Nuevos modelos basados en la estructura de la base de datos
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
    status = Column(String, default='completed')
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

# Los modelos existentes, ahora adaptados con la relación a Interview
class Question(Base):
    __tablename__ = "questions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(Text, nullable=False)
    job_position_id = Column(Integer, ForeignKey("job_positions.id"), nullable=True)
    relevance_weight = Column(Integer, nullable=False)
    expected_response = Column(String, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "question": self.text,
            "ponderation": self.relevance_weight,
            "correct_answer": self.expected_response,
        }

class ResponseMetadata(Base):
    __tablename__ = "responses_metadata"
    id = Column(Integer, primary_key=True, autoincrement=True)
    interview_id = Column(String(40), ForeignKey("interviews.id"), nullable=False) # Se puede 'enlazar' con 'interviews'
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    answer_text = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return (
            f"<ResponseMetadata(id={self.id}, interview_id={self.interview_id}, "
            f"question_id={self.question_id}, answer_text={self.answer_text}, "
            f"created_at={self.created_at}, updated_at={self.updated_at})>"
        )

class ResponseEvaluation(Base):
    __tablename__ = "response_evaluations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    response_id = Column(Integer, ForeignKey("responses_metadata.id"), nullable=False)
    score = Column(DECIMAL(5, 2), default=0.0)
    calc_score = Column(DECIMAL(5, 2), nullable=False)
    llm_feedback = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    def __repr__(self):
        return (
            f"<ResponseEvaluation(id={self.id}, response_id={self.response_id}, "
            f"score={self.score}, calc_score={self.calc_score}, "
            f"llm_feedback={self.llm_feedback}, created_at={self.created_at})>"
        )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class DBClient:
    def __init__(self):
        pass

    def get_question_details_by_id(self, question_id: int):
        session = SessionLocal()
        try:
            question = session.query(Question).filter(Question.id == question_id).first()
            if question:
                print(f"Pasando la data recuperada a dict")
                question_dic = question.to_dict()
                print(question_dic)
                return question_dic
            else:
                print(f"Pregunta con ID {question_id} no encontrada.")
                return None
        except SQLAlchemyError as e:
            print(f"Error de DB al obtener detalles de pregunta {question_id}: {e}")
            return None
        finally:
            session.close()

    def update_evaluation_results(self, evaluation_data: dict):
        session = SessionLocal()
        try:
            interview_id_str = evaluation_data['thread_id']
            question_id_int = int(evaluation_data['question_id'])
            current_final_score = evaluation_data['puntuacion_final']

            interview = session.query(Interview).filter(Interview.id == interview_id_str).first()

            if not interview:
                print("El id de la entrevista no se ha encontrado")
            else:
                print(f'Entrevista encontrada con id: {interview_id_str}')
                if interview.status != 'In progress':
                    interview.status = 'In progress'
                    print(f'Status de la entrevista cambiada a In progress')
                if interview.final_feedback:
                    interview.final_feedback = ""
                    print('Final_feedback se encuentra sin datos')
            
            #Revisamos si el dato es None
            if interview.score_total is None:
                interview.score_total = DECIMAL(0.0)
            #sumatoria de la puntuacion final
            interview.score_total = interview.score_total + DECIMAL(str(current_final_score))
            print('score_total actualizado uwu')


            # Insertar en responses_metadata
            new_response_metadata = ResponseMetadata(
                interview_id=interview_id_str,
                question_id=question_id_int,
                answer_text=evaluation_data.get('given_answer'),
            )
            print(f"Creando ResponseMetadata: {new_response_metadata}")
            session.add(new_response_metadata)
            session.flush()

            response_metadata_id = new_response_metadata.id
            print(f"ResponseMetadata creada con ID: {response_metadata_id}")

            # Insertar en response_evaluations usando el ID de ResponseMetadata
            new_evaluation = ResponseEvaluation(
                response_id=response_metadata_id,
                score=evaluation_data.get('score'),
                calc_score=evaluation_data.get('puntuacion_final'),
                llm_feedback=evaluation_data.get('feedback'),
            )
            print(f"Creando ResponseEvaluation: {new_evaluation}")
            session.add(new_evaluation)
            session.commit()
            print("Resultados de la evaluación guardados exitosamente en la base de datos.")
            return True
        except ValueError as e:
            session.rollback()
            print(f"Error de datos al guardar resultados (ID de pregunta o entrevista inválido?): {e}")
            return False
        except SQLAlchemyError as e:
            session.rollback()
            print(f"Error de DB al guardar resultados de evaluación: {e}")
            return False
        finally:
            session.close()