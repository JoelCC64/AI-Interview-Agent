from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class EvaluationInput(BaseModel):
    interview_id: str 
    question_id: int
    given_answer: str

class EvaluationOutput(BaseModel):
    interview_id: str 
    question_id: int
    response_id: int 
    score: float
    calc_score: float
    feedback: str

class QuestionDetails(BaseModel):
    id: int
    text: str
    expected_response: str
    relevance_weight: Optional[int] = 1

class SaveInstanceInput(BaseModel):
    thread_id: str = Field(..., max_length=40, description="Thread ID")

class SaveInstanceOutput(BaseModel):
    interview_id: str
    user_id: int
    status: str
    message: str
    created_at: datetime

class SaveCandidateInput(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Candidate full name")
    interview_id: str = Field(..., max_length=40, description="Interview ID")

class SaveCandidateOutput(BaseModel):
    user_id: int
    interview_id: str
    name: str
    email: str
    message: str
    created_at: datetime

class InterviewBase(BaseModel):
    id: str
    user_id: Optional[int] = None
    score_total: Optional[float] = 0.0
    final_feedback: Optional[str] = None
    status: str = "OPEN"

class InterviewCreate(InterviewBase):
    pass

class InterviewResponse(InterviewBase):
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True