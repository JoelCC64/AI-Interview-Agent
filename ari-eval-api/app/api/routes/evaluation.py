from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import EvaluationInput, EvaluationOutput, SaveInstanceInput, SaveInstanceOutput, SaveCandidateInput, SaveCandidateOutput
from app.core.dependencies import get_evaluation_service, get_database_service
from app.services.evaluation_service import EvaluationService
from app.services.database_service import DatabaseService

router = APIRouter()

@router.post("/save-instance", response_model=SaveInstanceOutput)
async def save_instance(
    data: SaveInstanceInput,
    db_service: DatabaseService = Depends(get_database_service)
):
    """
    Create a new interview instance based on the provided thread_id.
    """
    result = db_service.create_interview_instance(data.thread_id)
    
    if not result:
        raise HTTPException(
            status_code=500, 
            detail="Error to create interview instance. Please try again later."
        )
    
    message = "Interview already exist" if result.get('already_exists') else "Interview created successfully"
    
    return SaveInstanceOutput(
        interview_id=result['interview_id'],
        user_id=result['user_id'],
        status=result['status'],
        message=message,
        created_at=result['created_at']
    )

@router.post("/save-candidate", response_model=SaveCandidateOutput)
async def save_candidate(
    data: SaveCandidateInput,
    db_service: DatabaseService = Depends(get_database_service)
):
    """
    Create a new candidate/user and update the interview with the user_id.
    """
    print(f"\nRecibida solicitud para crear candidato: '{data.name}' en interview: {data.interview_id}")
    
    result = db_service.create_candidate_and_update_interview(data.name, data.interview_id)
    
    if not result:
        raise HTTPException(
            status_code=500, 
            detail="Error creating candidate or updating interview. Please verify the interview_id exists."
        )
    
    message = "Candidate already existed and interview updated" if result.get('already_exists') else "Candidate created and interview updated successfully"
    
    return SaveCandidateOutput(
        user_id=result['user_id'],
        interview_id=result['interview_id'],
        name=result['name'],
        email=result['email'],
        message=message,
        created_at=result['created_at']
    )

@router.post("/evaluate-answer", response_model=EvaluationOutput)
async def evaluate_answer(
    data: EvaluationInput,
    evaluator: EvaluationService = Depends(get_evaluation_service),
    db_service: DatabaseService = Depends(get_database_service)
):
    question_details = db_service.get_question_details_by_id(data.question_id)

    if not question_details:
        raise HTTPException(status_code=404, detail=f"Question:ID '{data.question_id}' not found.")

    question = question_details.get('question')
    ponderation = question_details.get('ponderation', 1) 
    correct_answer = question_details.get('correct_answer')

    if not all([question, correct_answer]):
        raise HTTPException(status_code=500, detail=f"Incomplete data to Question: '{data.question_id}'.")

    llm_score, feedback = evaluator.evaluate_answer(
        question=question,
        correct_answer=correct_answer,
        given_answer=data.given_answer
    )

    calc_score = (float(llm_score)/10) * ponderation

    result_data_for_db = {
        'interview_id': data.interview_id,
        'question_id': data.question_id,
        'given_answer': data.given_answer,
        'score': llm_score,
        'calc_score': calc_score,
        'feedback': feedback
    }

    db_success = db_service.update_evaluation_results(result_data_for_db)

    if not db_success:
        raise HTTPException(status_code=500, detail="Error saving evaluation results. Please try again later.")

    print(f"Actualizando score total de interview {data.interview_id} con +{calc_score}")
    score_update_success = db_service.update_interview_score(data.interview_id, calc_score)
    
    if not score_update_success:
        print(f"Warning: No se pudo actualizar el score total de la interview {data.interview_id}")
    else:
        print(f"Score total actualizado exitosamente para interview {data.interview_id}")

    return EvaluationOutput(
        interview_id=data.interview_id,
        question_id=data.question_id,
        response_id=result_data_for_db.get('response_id', 0),
        score=float(llm_score),
        calc_score=calc_score,
        feedback=feedback
    )