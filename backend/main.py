from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from database import init_db, get_questions, calculate_score

app = FastAPI(title="Quiz Application API")

# CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for frontend
app.mount("/static", StaticFiles(directory="frontend"), name="static")


class Answer(BaseModel):
    question_id: int
    selected_option: int


class SubmitAnswers(BaseModel):
    answers: List[Answer]


class QuestionResponse(BaseModel):
    id: int
    question_text: str
    option1: str
    option2: str
    option3: str
    option4: str


class ScoreResponse(BaseModel):
    score: int
    total: int
    percentage: float
    details: Optional[List[dict]] = None


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Quiz Application API", "version": "1.0"}


@app.get("/api/questions", response_model=List[QuestionResponse])
async def fetch_questions():
    """
    Fetch all quiz questions without correct answers
    """
    try:
        questions = get_questions()
        return questions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching questions: {str(e)}")


@app.post("/api/submit", response_model=ScoreResponse)
async def submit_quiz(submission: SubmitAnswers):
    """
    Submit quiz answers and get score with details
    """
    try:
        if not submission.answers:
            raise HTTPException(status_code=400, detail="No answers provided")
        
        # Convert answers to dictionary format
        user_answers = {ans.question_id: ans.selected_option for ans in submission.answers}
        
        # Calculate score and get details
        score, total, details = calculate_score(user_answers)
        percentage = round((score / total * 100), 2) if total > 0 else 0
        
        return ScoreResponse(
            score=score,
            total=total,
            percentage=percentage,
            details=details
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating score: {str(e)}")


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)