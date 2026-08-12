"""
main.py
--------
FastAPI backend for the AI Learning Platform (Problem Statement 8).

Serves the frontend and exposes a small JSON API for the five features:
  - AI Tutor            POST /api/tutor
  - Skill Assessment    GET  /api/quiz/topics, GET /api/quiz, POST /api/quiz/grade
  - Career Guidance     POST /api/careers
  - Placement Prep      GET  /api/interview/roles, GET /api/interview
  - Personalized track  POST /api/progress, GET /api/progress/{user}

Runs fully offline. No database: lightweight progress is kept in a JSON file
next to this script so it survives restarts without any external service.
"""

import json
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional

import tutor_engine
import content

BASE = Path(__file__).resolve().parent
FRONTEND = BASE.parent / "frontend"
PROGRESS_FILE = BASE / "progress_store.json"

app = FastAPI(title="AI Learning Platform", version="1.0")


# --------------------------------------------------------------------------
# Tiny JSON "database" for personalized progress (no external DB needed)
# --------------------------------------------------------------------------

def _load_progress() -> dict:
    if PROGRESS_FILE.exists():
        try:
            return json.loads(PROGRESS_FILE.read_text())
        except Exception:
            return {}
    return {}


def _save_progress(data: dict):
    PROGRESS_FILE.write_text(json.dumps(data, indent=2))


# --------------------------------------------------------------------------
# Request models
# --------------------------------------------------------------------------

class TutorMsg(BaseModel):
    message: str
    history: Optional[List[dict]] = None


class GradeReq(BaseModel):
    topic: str
    answers: List[int]          # learner's chosen option index per question


class CareerReq(BaseModel):
    strengths: List[str] = []   # skill tags the learner is strong in


class ProgressReq(BaseModel):
    user: str
    event: str                  # e.g. "tutor", "quiz", "interview"
    detail: Optional[str] = None
    score: Optional[float] = None


# --------------------------------------------------------------------------
# API: health / meta
# --------------------------------------------------------------------------

@app.get("/api/health")
def health():
    return {"status": "ok", "tutor_mode": tutor_engine.mode()}


# --------------------------------------------------------------------------
# API: AI Tutor
# --------------------------------------------------------------------------

@app.post("/api/tutor")
def tutor(msg: TutorMsg):
    result = tutor_engine.answer_question(msg.message, msg.history)
    return JSONResponse(result)


# --------------------------------------------------------------------------
# API: Skill Assessment (quiz)
# --------------------------------------------------------------------------

@app.get("/api/quiz/topics")
def quiz_topics():
    return {"topics": list(content.QUIZZES.keys())}


@app.get("/api/quiz")
def quiz(topic: str):
    questions = content.QUIZZES.get(topic)
    if not questions:
        return JSONResponse({"error": "unknown topic"}, status_code=404)
    # Never send the correct answer to the client.
    safe = [{"q": q["q"], "options": q["options"]} for q in questions]
    return {"topic": topic, "questions": safe}


@app.post("/api/quiz/grade")
def grade(req: GradeReq):
    questions = content.QUIZZES.get(req.topic)
    if not questions:
        return JSONResponse({"error": "unknown topic"}, status_code=404)

    correct = 0
    weak_skills = []
    review = []
    for i, q in enumerate(questions):
        chosen = req.answers[i] if i < len(req.answers) else -1
        is_ok = chosen == q["answer"]
        correct += int(is_ok)
        if not is_ok:
            weak_skills.append(q["skill"])
        review.append({
            "q": q["q"],
            "your_answer": q["options"][chosen] if 0 <= chosen < len(q["options"]) else "(skipped)",
            "correct_answer": q["options"][q["answer"]],
            "is_correct": is_ok,
        })

    total = len(questions)
    pct = round(100 * correct / total) if total else 0
    if pct >= 80:
        band = "Strong"
    elif pct >= 50:
        band = "Developing"
    else:
        band = "Needs work"

    return {
        "topic": req.topic,
        "score": correct,
        "total": total,
        "percent": pct,
        "band": band,
        "weak_skills": sorted(set(weak_skills)),
        "review": review,
    }


# --------------------------------------------------------------------------
# API: Career Guidance
# --------------------------------------------------------------------------

@app.post("/api/careers")
def careers(req: CareerReq):
    strengths = set(s.lower() for s in req.strengths)
    ranked = []
    for c in content.CAREERS:
        skills = set(s.lower() for s in c["skills"])
        overlap = len(strengths & skills)
        match = round(100 * overlap / len(skills)) if skills else 0
        ranked.append({
            "title": c["title"],
            "match": match,
            "why": c["why"],
            "next_steps": c["next"],
            "matched_skills": sorted(strengths & skills),
        })
    ranked.sort(key=lambda x: x["match"], reverse=True)
    return {"recommendations": ranked}


# --------------------------------------------------------------------------
# API: Placement Prep (interview practice)
# --------------------------------------------------------------------------

@app.get("/api/interview/roles")
def interview_roles():
    return {"roles": list(content.INTERVIEWS.keys())}


@app.get("/api/interview")
def interview(role: str):
    qs = content.INTERVIEWS.get(role)
    if not qs:
        return JSONResponse({"error": "unknown role"}, status_code=404)
    return {"role": role, "questions": qs}


# --------------------------------------------------------------------------
# API: Personalized progress
# --------------------------------------------------------------------------

@app.post("/api/progress")
def add_progress(req: ProgressReq):
    data = _load_progress()
    user = data.setdefault(req.user, {"events": [], "topics": {}})
    user["events"].append({
        "event": req.event, "detail": req.detail, "score": req.score,
    })
    if req.detail:
        user["topics"][req.detail] = user["topics"].get(req.detail, 0) + 1
    _save_progress(data)

    # Simple next-topic recommendation: least-studied KB topic.
    studied = set(user["topics"].keys())
    suggestions = [e["topic"] for e in content.KB if e["topic"] not in studied]
    return {"ok": True,
            "events_logged": len(user["events"]),
            "recommend_next": suggestions[:3]}


@app.get("/api/progress/{user}")
def get_progress(user: str):
    data = _load_progress()
    return data.get(user, {"events": [], "topics": {}})


# --------------------------------------------------------------------------
# Serve the frontend (mounted LAST so /api/* wins)
# --------------------------------------------------------------------------

@app.get("/")
def index():
    return FileResponse(FRONTEND / "index.html")


app.mount("/static", StaticFiles(directory=FRONTEND / "static"), name="static")
