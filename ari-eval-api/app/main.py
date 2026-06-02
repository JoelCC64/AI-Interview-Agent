from fastapi import FastAPI
from app.api.routes.evaluation import router as evaluation_router

app = FastAPI(
    title="AI Interviewer - Evaluation API",
    description="API for evaluating interview answers using Gemini LLM.",
)

app.include_router(evaluation_router, prefix="/api", tags=["evaluation"])

@app.get("/")
async def root():
    return {"message": "AI Interviewer Evaluation API is running"}