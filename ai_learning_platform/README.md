# LearnSphere — AI-Powered Learning Platform

**Hackathon submission for Problem Statement 8 · Education & Digital Learning.**

A self-contained web app that improves learning outcomes and student engagement
with an **AI Tutor (voice + text)**, **Skill Assessment**, **Career Guidance**,
**Placement Preparation**, and **Personalized Progress** tracking.

> Runs **100% offline with zero API keys**. Voice works through your browser's
> built-in speech engine. Optionally upgrade the tutor's brain to a real LLM by
> adding a free Groq key (see below).

---

## The five features (mapped to the problem statement)

| Suggested feature       | In this app |
|-------------------------|-------------|
| AI tutor                | Chat + **voice** tutor. Speak or type a question; it answers in text and speaks back. |
| Personalized learning   | Every action is logged per learner; the app recommends what to study next. |
| Skill assessment        | Timed-free MCQ quizzes across 4 subjects, scored with a strength band + weak-area detection. |
| Career guidance         | Matches your strengths (auto-carried from your quiz) to career paths with next steps. |
| Placement preparation   | Voice-enabled mock interviews with model-answer pointers. |

---

## Quick start (the easy way — one command)

### Windows
1. Install **Python 3.10+** from https://python.org (tick "Add Python to PATH").
2. Double-click **`run.bat`**.
3. Open **http://localhost:8000** in Chrome or Edge.

### Mac / Linux
```bash
cd ai_learning_platform
./run.sh
```
Then open **http://localhost:8000**.

The script creates a virtual environment, installs the two dependencies, and
starts the server automatically.

---

## Manual start (if you prefer to run each step)

```bash
# 1. Go into the backend folder
cd ai_learning_platform/backend

# 2. (Recommended) create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

# 3. Install dependencies (only fastapi + uvicorn)
pip install -r requirements.txt

# 4. Run the server
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000** in your browser. To stop the server, press
`Ctrl + C` in the terminal.

> **Use Chrome or Edge for voice.** The speech-to-text (microphone) feature uses
> the Web Speech API, which is best supported there. Allow microphone access when
> the browser prompts you. Text chat and every other feature work in any browser.

---

## How to demo it (90-second script for judges)

1. **AI Tutor** — click the mic, say *"What is a loop?"* → it transcribes,
   answers, and speaks the reply. Toggle "Speak replies" on/off.
2. **Skill Assessment** — pick *Programming Basics*, submit answers → see the
   score, band, and weak areas.
3. **Career Guidance** — your weak areas auto-remove from strengths; click
   *Recommend Careers* → ranked matches with next steps.
4. **Placement Prep** — pick *Software Engineer*, hear a question, answer by
   voice, reveal the model pointer.
5. **My Progress** — shows the activity log and recommended next topics.

---

## Project structure

```
ai_learning_platform/
├── run.sh / run.bat          # one-command launchers
├── .env.example              # optional config (Groq key)
├── README.md
├── backend/
│   ├── main.py               # FastAPI app + all API routes
│   ├── tutor_engine.py       # tutor "brain": offline retrieval + optional Groq
│   ├── content.py            # knowledge base, quizzes, careers, interview Qs
│   └── requirements.txt
└── frontend/
    ├── index.html            # single-page UI (5 tabs)
    └── static/
        ├── style.css
        └── app.js            # UI logic + Web Speech (voice in/out)
```

No database is required — lightweight progress is stored in a small
`progress_store.json` created next to `main.py` at runtime.

---

## Optional: upgrade the tutor to a real LLM (Groq)

The offline tutor answers from a curated knowledge base. To get full,
open-ended LLM answers (the same Groq stack your voice bot uses):

1. Get a free key at https://console.groq.com
2. `pip install groq`
3. Set the key before running:
   ```bash
   # Mac/Linux
   export GROQ_API_KEY=your_key_here
   # Windows (PowerShell)
   setx GROQ_API_KEY "your_key_here"
   ```
4. Restart the server. The badge at the top-right will switch from
   `offline` to `llm (groq)` automatically. If the key is missing or the
   network fails, it silently falls back to offline mode.

---

## About the voice integration (and your original Voice_Bot)

Your uploaded `Voice_Bot` is a powerful full-stack agent, but it depends on
**four external paid services** — Groq (ASR + LLM), Murf (TTS), Clerk (auth),
and Supabase (DB) — plus a React build. That's heavy to run for a live demo.

This platform uses the **same speech-to-text → LLM → text-to-speech loop**, but
implemented with the **browser's built-in Web Speech API**, so it works instantly
with no keys. When you're ready to plug in your exact stack:

- **Speech-to-text** — replace the browser `SpeechRecognition` call in
  `frontend/static/app.js` with a WebSocket to your FastAPI `groq_asr_bytes`.
- **Text-to-speech** — replace `speechSynthesis` with a call that fetches audio
  from your Murf `murf_tts` (voice `en-IN-isha`) and plays it.
- **LLM** — `backend/tutor_engine.py` already has a Groq hook; swap it for your
  LangGraph agent by editing `answer_question()`.

The hooks are isolated so you can migrate one piece at a time without rewriting
the app.

---

## Troubleshooting

- **`python` not found** → try `python3` instead, or reinstall Python with
  "Add to PATH" checked (Windows).
- **Port 8000 in use** → change the port: `... --port 8080` and open
  `http://localhost:8080`.
- **Mic does nothing** → use Chrome/Edge, allow mic permission, and make sure
  you opened the site via `http://localhost` (not by double-clicking the HTML).
- **No spoken reply** → some browsers need a first user interaction before audio;
  click anywhere once, then try again.
