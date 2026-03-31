import os
import uuid
import shutil
import logging
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.resume_parser import extract_text
from backend.skill_extractor import extract_skills
from backend.job_matcher import recommend_jobs_with_scores
from backend.llm_engine import analyze_resume, chatbot_response
from backend.ats_score import calculate_ats_score
from backend.skill_gap import detect_skill_gap
from backend.auth import router as auth_router

# ─── LOGGING ───────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# ─── APP ───────────────────────────────────────────────────────
app = FastAPI(
    title="ResumeAI Backend",
    description="AI-powered resume analysis, skill extraction, and job matching API.",
    version="2.0.0"
)
app.include_router(auth_router)

# ─── CORS (allows Streamlit frontend to call this API) ─────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── UPLOAD DIRECTORY ──────────────────────────────────────────
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


# ─── MODELS ────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

class AnalysisResponse(BaseModel):
    skills: list[str]
    ats_score: float
    ats_level: str
    missing_skills: list[str]
    analysis: str
    recommended_jobs: list[dict]
    word_count: int
    filename: str


# ─── HELPERS ───────────────────────────────────────────────────
def ats_level(score: float) -> str:
    if score >= 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    elif score >= 40:
        return "Average"
    else:
        return "Needs Improvement"


# ─── ROUTES ────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def health_check():
    """Quick health check endpoint."""
    return {
        "status": "running",
        "version": "2.0.0",
        "message": "ResumeAI Backend is live ✅"
    }


@app.post("/analyze", response_model=AnalysisResponse, tags=["Resume"])
async def analyze(file: UploadFile = File(...)):
    """
    Upload a resume PDF and receive:
    - Extracted skills
    - ATS score + level
    - Missing skills (gap analysis)
    - AI-generated analysis
    - Top 5 job recommendations with match %
    """
    # Validate file type
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # Save with unique name to avoid collisions
    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = UPLOAD_DIR / unique_name

    try:
        logger.info(f"Received file: {file.filename}")

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # ── Extract text ──
        text = extract_text(str(file_path))
        if not text.strip():
            raise HTTPException(status_code=422, detail="Could not extract text from the PDF.")

        word_count = len(text.split())
        logger.info(f"Extracted {word_count} words from resume.")

        # ── NLP pipeline ──
        skills  = extract_skills(text)
        ats     = calculate_ats_score(skills)
        missing = detect_skill_gap(skills)
        jobs    = recommend_jobs_with_scores(text)

        # ── AI analysis (Ollama) ──
        analysis = analyze_resume(text)

        logger.info(f"Analysis complete — skills: {len(skills)}, ATS: {ats}%, jobs: {len(jobs)}")

        return AnalysisResponse(
            skills=skills,
            ats_score=ats,
            ats_level=ats_level(ats),
            missing_skills=missing,
            analysis=analysis,
            recommended_jobs=jobs,
            word_count=word_count,
            filename=file.filename
        )

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

    finally:
        # Always clean up uploaded file
        if file_path.exists():
            os.remove(file_path)
            logger.info(f"Cleaned up temp file: {unique_name}")


@app.post("/chat", response_model=ChatResponse, tags=["Chatbot"])
async def chat(request: ChatRequest):
    """
    Send a message to the AI career chatbot.
    Powered by Ollama (phi3 / llama3 / mistral).
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    logger.info(f"Chat message received: {request.message[:60]}...")

    reply = chatbot_response(request.message)
    return ChatResponse(reply=reply)