# LearnSphere

**A Learning and Career Development Platform**

LearnSphere is a web-based platform designed to support students throughout their learning and career preparation journey. It brings together interactive tutoring, skill assessment, career recommendations, placement preparation, and personalized progress tracking in one place.

## Features

### 1. AI Tutor
- Ask questions through text or voice.
- Receive explanations and responses from the tutor.
- Listen to spoken responses using browser-supported speech features.

### 2. Skill Assessment
- Take multiple-choice quizzes across four subjects.
- View scores and performance levels.
- Identify strengths and areas that need improvement.

### 3. Career Guidance
- Get career recommendations based on assessment performance.
- Explore suitable career paths.
- View suggested next steps for skill development.

### 4. Placement Preparation
- Practice with mock interview questions.
- Respond using text or voice.
- Access model-answer pointers to guide preparation.

### 5. Personalized Progress Tracking
- Track learning activities and assessment performance.
- Review learning progress.
- Get recommendations for topics to explore next.

## Technology Stack

**Backend**
- Python
- FastAPI
- Uvicorn

**Frontend**
- HTML
- CSS
- JavaScript
- Web Speech API

**Storage**
- JSON-based local progress storage

## Getting Started

### Prerequisites

- Python 3.10 or later
- A modern web browser
- Chrome or Edge recommended for voice features

### Installation and Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/trishahanda2008/LearnSphere.git
   ```

2. Navigate to the project directory:

   ```bash
   cd LearnSphere
   ```

3. Start the application:

   **Windows**
   ```bat
   run.bat
   ```

   **macOS / Linux**
   ```bash
   chmod +x run.sh
   ./run.sh
   ```

4. Once the server starts, open `http://localhost:8000` in your browser.

The launch script creates a virtual environment, installs the required dependencies, and starts the application.

To stop the server, press `Ctrl + C` in the terminal.

## Project Structure

```text
LearnSphere/
│
├── backend/
│   ├── main.py
│   ├── tutor_engine.py
│   ├── content.py
│   ├── requirements.txt
│   └── progress_store.json
│
├── frontend/
│   ├── index.html
│   └── static/
│       ├── style.css
│       └── app.js
│
├── run.bat
├── run.sh
└── README.md
```

## Voice Features

LearnSphere uses browser-supported speech recognition and speech synthesis for voice interactions.

For the best experience:
- Use Google Chrome or Microsoft Edge.
- Allow microphone access when prompted.
- Open the application through the local server rather than directly opening the HTML file.

Text-based features can still be used without microphone access.

## Data Storage

Learning progress and activity information are stored locally in a JSON file within the backend directory. The application does not require a separate database.

## Configuration

The tutor supports offline responses using its built-in knowledge base. An optional Groq API integration can be configured to enable LLM-based responses.

See `.env.example` for the available configuration options.

---

**LearnSphere** — Bringing learning, skill development, and career preparation together.
