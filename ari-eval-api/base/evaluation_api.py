from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
import os

from eval_module import EvaluationModule
from db_client import DBClient
from db_client_mock import DBClientMock

load_dotenv()

USE_MOCK_DB = os.getenv("USE_MOCK_DB", "False").lower() == "true"

app = FastAPI(
    title="AI Interviewer - Evaluation API",
    description="API para evaluar respuestas de entrevistas usando Gemini LLM."
)

try:
    evaluator = EvaluationModule()

    if USE_MOCK_DB:
        db_connector = DBClientMock()
        print("\n--- [MODO DE PRUEBA] Usando DBClientMock. Los resultados NO se guardarán en una DB real. ---\n")
    else:
        db_connector = DBClient()
        print("\n--- [MODO NORMAL] Usando DBClient real. Los resultados INTENTARÁN guardarse en la DB real. ---\n")

except ValueError as e:
    print(f"Error al inicializar módulos: {e}")
    exit(1)

class EvaluationInput(BaseModel):
    thread_id: str
    question_id: int
    given_answer: str

class EvaluationOutput(BaseModel):
    thread_id: str
    question_id: int
    score: float
    puntuacion_final: float
    feedback: str

@app.post("/evaluate_answer", response_model=EvaluationOutput)
async def evaluate_single_answer(data: EvaluationInput):
    print(f"\nRecibida solicitud para evaluar question_id: {data.question_id} en Thread ID: {data.thread_id}")
    print(f"Respuesta Dada: {data.given_answer}")

    question_details = db_connector.get_question_details_by_id(data.question_id)

    if not question_details:
        raise HTTPException(status_code=404, detail=f"Pregunta con ID '{data.question_id}' no encontrada en la base de datos.")

    question = question_details.get('question')
    ponderation = question_details.get('ponderation')
    correct_answer = question_details.get('correct_answer')

    if not all([question, ponderation, correct_answer]):
        raise HTTPException(status_code=500, detail=f"Datos incompletos para la pregunta ID '{data.question_id}' recuperados de la DB. Faltan 'text', 'relevance_weight' o 'expected_response'.")

    print(f"Pregunta Recuperada: {question}")
    print(f"Ponderación Recuperada: {ponderation}")
    print(f"Respuesta Correcta Recuperada: {correct_answer}")

    llm_score, feedback = evaluator.evaluate_answer(
        question=question,
        correct_answer=correct_answer,
        given_answer=data.given_answer
    )

    if ponderation is None:
        print(f"Advertencia: ponderation para question_id '{data.question_id}' es None. Usando 1 por defecto para calcular final_score.")
        ponderation = 1
    final_score = float(llm_score) * ponderation
    print(f"Puntuación LLM (0-10): {llm_score}")
    print(f"Puntuación Final (LLM * Ponderación): {final_score}")
    print(f"Feedback: {feedback}")

    result_data_for_db = {
        'thread_id': data.thread_id,
        'question_id': data.question_id,
        'given_answer': data.given_answer,
        'score': llm_score,
        'puntuacion_final': final_score,
        'feedback': feedback
    }

    db_success = db_connector.update_evaluation_results(result_data_for_db)

    if not db_success:
        raise HTTPException(status_code=500, detail="Error al guardar/simular el resultado en la base de datos.")

    return EvaluationOutput(
        thread_id=data.thread_id,
        question_id=data.question_id,
        score=float(llm_score),
        puntuacion_final=final_score,
        feedback=feedback
    )