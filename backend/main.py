from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from database import (
    init_db, verify_user, get_questions, get_questions_with_answers,
    calculate_score, add_question, update_question, delete_question
)

app = FastAPI(title="Quiz Application API")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.mount("/static", StaticFiles(directory="frontend"), name="static")



class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    success: bool
    user: Optional[dict] = None
    message: Optional[str] = None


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


class QuestionWithAnswer(BaseModel):
    id: int
    question_text: str
    option1: str
    option2: str
    option3: str
    option4: str
    correct_option: int


class QuestionCreate(BaseModel):
    question_text: str
    option1: str
    option2: str
    option3: str
    option4: str
    correct_option: int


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
    return {"message": "Quiz Application API", "version": "2.0"}


@app.post("/api/login", response_model=LoginResponse)
async def login(credentials: LoginRequest):
    
    try:
        user = verify_user(credentials.username, credentials.password)
        
        if user:
            return LoginResponse(
                success=True,
                user=user,
                message="Login successful"
            )
        else:
            return LoginResponse(
                success=False,
                message="Invalid username or password"
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login error: {str(e)}")


@app.get("/api/questions", response_model=List[QuestionResponse])
async def fetch_questions():
    
    try:
        questions = get_questions()
        return questions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching questions: {str(e)}")


@app.get("/api/admin/questions", response_model=List[QuestionWithAnswer])
async def fetch_admin_questions():
    
    try:
        questions = get_questions_with_answers()
        return questions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching questions: {str(e)}")


@app.post("/api/admin/questions")
async def create_question(question: QuestionCreate):
    
    try:
        question_id = add_question(
            question.question_text,
            question.option1,
            question.option2,
            question.option3,
            question.option4,
            question.correct_option
        )
        return {"success": True, "id": question_id, "message": "Question created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating question: {str(e)}")


@app.put("/api/admin/questions/{question_id}")
async def modify_question(question_id: int, question: QuestionCreate):
    
    try:
        success = update_question(
            question_id,
            question.question_text,
            question.option1,
            question.option2,
            question.option3,
            question.option4,
            question.correct_option
        )
        
        if success:
            return {"success": True, "message": "Question updated successfully"}
        else:
            raise HTTPException(status_code=404, detail="Question not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating question: {str(e)}")


@app.delete("/api/admin/questions/{question_id}")
async def remove_question(question_id: int):
    
    try:
        success = delete_question(question_id)
        
        if success:
            return {"success": True, "message": "Question deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Question not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting question: {str(e)}")


@app.post("/api/submit", response_model=ScoreResponse)
async def submit_quiz(submission: SubmitAnswers):
    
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
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)