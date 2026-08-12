"""
tutor_engine.py
----------------
The "brain" of the AI Tutor.

Two modes, chosen automatically:

  1. OFFLINE (default, zero keys):
     A lightweight retrieval engine matches the learner's question against the
     knowledge base in content.py using bag-of-words cosine similarity (pure
     Python, no libraries, no internet). It returns the best explanation, or a
     helpful fallback that lists what it can teach.

  2. LLM (optional):
     If an environment variable GROQ_API_KEY is present AND the `groq` package
     is installed, the tutor sends the question to Groq's chat API using the
     knowledge base as grounding context. This mirrors your existing Voice_Bot
     stack (Groq LLM). Nothing here is required to run the demo.

Keeping the brain in one file makes it easy to swap for your LangGraph agent
later: just replace `answer_question()`.
"""

import os
import re
import math
from collections import Counter

from content import KB

# ---------------------------------------------------------------------------
# Text utilities for the offline retrieval engine
# ---------------------------------------------------------------------------

_WORD = re.compile(r"[a-zA-Z0-9']+")
_STOP = {
    "the", "a", "an", "is", "are", "of", "to", "in", "and", "or", "what",
    "how", "why", "do", "does", "can", "you", "i", "me", "my", "explain",
    "tell", "about", "please", "for", "with", "on", "it", "this", "that",
}


def _tokens(text: str):
    return [w.lower() for w in _WORD.findall(text) if w.lower() not in _STOP]


def _vector(tokens):
    return Counter(tokens)


def _cosine(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    common = set(a) & set(b)
    dot = sum(a[t] * b[t] for t in common)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


# Pre-index the knowledge base once at import time.
_INDEX = []
for entry in KB:
    text = entry["topic"] + " " + " ".join(entry["keywords"]) + " " + entry["answer"]
    _INDEX.append((entry, _vector(_tokens(text)), _vector(_tokens(
        entry["topic"] + " " + " ".join(entry["keywords"])))))


def _retrieve(question: str):
    """Return (best_entry, score) for a question against the KB."""
    qv = _vector(_tokens(question))
    best, best_score = None, 0.0
    for entry, full_vec, key_vec in _INDEX:
        # Weight keyword/topic matches higher than body matches.
        score = 0.65 * _cosine(qv, key_vec) + 0.35 * _cosine(qv, full_vec)
        if score > best_score:
            best, best_score = entry, score
    return best, best_score


def _offline_answer(question: str) -> dict:
    entry, score = _retrieve(question)
    if entry and score >= 0.12:
        return {
            "reply": entry["answer"],
            "topic": entry["topic"],
            "source": "offline-kb",
            "confidence": round(score, 3),
        }
    # Fallback: no confident match.
    topics = ", ".join(e["topic"] for e in KB[:8])
    return {
        "reply": (
            "I don't have a confident answer for that in offline mode. "
            "I can explain these topics well: " + topics + ". "
            "Try rephrasing, or add a Groq API key to enable full LLM answers "
            "(see README)."
        ),
        "topic": None,
        "source": "offline-fallback",
        "confidence": round(score, 3),
    }


# ---------------------------------------------------------------------------
# Optional LLM path (Groq) -- mirrors your Voice_Bot stack. Never required.
# ---------------------------------------------------------------------------

def _llm_answer(question: str, history=None) -> dict:
    """Try Groq if configured; on any problem, fall back to offline."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return _offline_answer(question)
    try:
        from groq import Groq  # imported lazily; optional dependency
    except Exception:
        return _offline_answer(question)

    try:
        # Ground the model with the most relevant KB entry.
        entry, _ = _retrieve(question)
        grounding = entry["answer"] if entry else ""
        client = Groq(api_key=api_key)
        model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

        messages = [{
            "role": "system",
            "content": (
                "You are a friendly, concise study tutor for students. "
                "Explain clearly with a short example. Keep answers under 130 "
                "words. If helpful context is provided, use it.\n\n"
                f"Context: {grounding}"
            ),
        }]
        for turn in (history or [])[-6:]:
            role = "user" if turn.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": turn.get("content", "")})
        messages.append({"role": "user", "content": question})

        resp = client.chat.completions.create(
            model=model, messages=messages, max_tokens=300, temperature=0.4,
        )
        text = resp.choices[0].message.content.strip()
        return {"reply": text, "topic": entry["topic"] if entry else None,
                "source": "groq-llm", "confidence": 1.0}
    except Exception as exc:  # any API / network issue -> offline
        out = _offline_answer(question)
        out["note"] = f"LLM unavailable, used offline mode ({type(exc).__name__})."
        return out


# ---------------------------------------------------------------------------
# Public entry point used by main.py
# ---------------------------------------------------------------------------

def answer_question(question: str, history=None) -> dict:
    question = (question or "").strip()
    if not question:
        return {"reply": "Ask me anything about your studies!",
                "topic": None, "source": "empty", "confidence": 0.0}
    # Auto-select: LLM if a key is set, else pure offline.
    if os.getenv("GROQ_API_KEY"):
        return _llm_answer(question, history)
    return _offline_answer(question)


def mode() -> str:
    return "llm (groq)" if os.getenv("GROQ_API_KEY") else "offline"
