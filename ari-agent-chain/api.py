from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import get_vector_router

# Create FastAPI app
app = FastAPI(
    title="ARI Backend API",
    description="API for ARI (AI Recruitment Interview) backend services",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include vector search router
app.include_router(get_vector_router())

@app.get("/")
async def root():
    return {"message": "Welcome to ARI Backend API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True) 