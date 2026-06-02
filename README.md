# ARI (AI Recruitment Interviewer) - Proof of Concept

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.25%2B-FF4B4B.svg)](https://streamlit.io/)
[![Chainlit](https://img.shields.io/badge/Chainlit-1.0%2B-F39C12.svg)](https://chainlit.io/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14%2B-336791.svg)](https://www.postgresql.org/)

**ARI (AI Recruitment Interviewer)** is an automated recruitment platform and proof of concept (POC) designed to optimize the initial screening phase of technical hiring processes. Leveraging generative artificial intelligence, ARI interacts conversationally with candidates, evaluates their technical answers in real time, and provides recruiters with detailed metrics and consolidated visual reports of each interview.

---

## 🌟 Key Features

*   **Multimodal Conversational Interviewing (Voice & Text):** Fluid voice-to-voice interaction (STT & TTS) powered by the OpenAI Realtime WebSockets API via the Chainlit user interface.
*   **Automated Technical Evaluation:** Precision grading on a 0-10 scale based on the candidate's response and the expected technical answer, powered by **Google Gemini**.
*   **Dynamic Score Weighting:** Scores are automatically calculated and weighted according to the relevance level of each question in the job profile.
*   **Recruiter Dashboard:** Interactive visual dashboard built with Streamlit to monitor candidate performance, review transcripts, analyze category scores, and generate AI executive summaries.
*   **Relational Data Model:** Robust PostgreSQL schema managing users, roles, jobs, question banks, interview sessions, and granular evaluation histories.

---

## 🏗️ System Architecture

The project is structured under an independent multi-module architecture that communicates via REST APIs and WebSockets, sharing persistent state in the PostgreSQL database:

```mermaid
graph TD
    Candidate[Candidate / Audio Interface] <-->|Real-time Audio (WebSockets)| AgentChain[ari-agent-chain<br>Chainlit / LangGraph Orchestrator]
    AgentChain -->|Fetch Questions| DB[(PostgreSQL Database)]
    AgentChain -->|Send Answers for Evaluation (HTTP POST)| EvalAPI[ari-eval-api<br>FastAPI Backend]
    EvalAPI -->|Evaluate Answers| Gemini[Google Gemini API]
    EvalAPI -->|Persist Answers & Scores| DB
    Recruiter[Recruiter / Dashboard] <-->|View Reports & Metrics| Dashboard[ari-dashboard<br>Streamlit Application]
    Dashboard -->|Load Candidate Data| DB
    Dashboard -->|Request Consolidated Summary| Gemini
```

---

## 🔄 Interview Workflow

The evaluation lifecycle follows this sequence of interactive events:

```mermaid
sequenceDiagram
    autonumber
    actor Candidate as Candidate
    participant Agent as ari-agent-chain
    participant Eval as ari-eval-api
    participant DB as PostgreSQL
    participant LLM as Google Gemini
    actor Recruiter as Recruiter
    participant Dash as ari-dashboard

    Candidate->>Agent: Starts session (Provides Name)
    Agent->>DB: Saves candidate record (User)
    Agent->>DB: Fetches job questions (JobPosition)
    DB-->>Agent: Returns list of questions
    Agent->>Candidate: Plays Question 1 (Audio / Text)
    Candidate->>Agent: Answers question (Real-time Audio stream)
    Agent->>Eval: Sends candidate response (HTTP POST)
    Eval->>LLM: Requests technical evaluation (Prompt + Expected Answer)
    LLM-->>Eval: Returns Score (0-10) and detailed Feedback
    Eval->>DB: Saves ResponseMetadata & ResponseEvaluation (Weighted Score)
    Agent->>Candidate: Plays Question 2... (Until complete)
    Note over Candidate, Agent: Interview Concluded
    Recruiter->>Dash: Accesses Recruiter Dashboard
    Dash->>DB: Fetches completed interviews
    DB-->>Dash: Returns scores and transcripts
    Dash->>LLM: Requests executive summary (Consolidated Feedback)
    LLM-->>Dash: Returns synthesized overall feedback
    Dash->>DB: Saves overall feedback to Interview
    Dash-->>Recruiter: Displays charts and key hiring summaries
```

---

## 💻 Tech Stack

| Module / Layer | Key Technologies | Purpose |
| :--- | :--- | :--- |
| **Interview Orchestration** (`ari-agent-chain`) | Python, Chainlit, LangGraph, OpenAI Realtime API, Uvicorn | Manages real-time audio chunking, WebSockets streaming, and the candidate conversational UI. |
| **Evaluation API** (`ari-eval-api`) | Python, FastAPI, Pydantic, Google Gemini API (google-generativeai) | REST backend that evaluates text responses using Gemini LLM and calculates weighted scores. |
| **Recruiter Dashboard** (`ari-dashboard`) | Python, Streamlit, SQLAlchemy, Plotly, Google Gemini API | Renders database analytics, charts candidate metrics, and synthesizes final interview reports. |
| **Data Persistence** | PostgreSQL, SQLAlchemy (ORM) | Relational schema storing users, job positions, interviews, and evaluations. |

---

## 🗄️ Database Schema Design (ERD)

The relational database schema is structured as follows to ensure transactional consistency and detailed tracking of evaluations:

```mermaid
erDiagram
    users {
        int id PK
        string full_name
        string email
        timestamp created_at
        timestamp updated_at
    }
    job_positions {
        int id PK
        string title
        string description
        timestamp created_at
    }
    questions {
        int id PK
        text text
        int job_position_id FK
        int relevance_weight
        text expected_response
        text notes
        timestamp created_at
    }
    interviews {
        string id PK
        int user_id FK
        decimal score_total
        text final_feedback
        string status
        timestamp created_at
        timestamp updated_at
    }
    responses_metadata {
        int id PK
        string interview_id FK
        int question_id FK
        text answer_text
        timestamp created_at
        timestamp updated_at
    }
    response_evaluations {
        int id PK
        int response_id FK
        decimal score
        decimal calc_score
        text llm_feedback
        timestamp created_at
    }

    users ||--o{ interviews : "owns"
    job_positions ||--o{ questions : "contains"
    interviews ||--o{ responses_metadata : "records"
    questions ||--o{ responses_metadata : "linked_to"
    responses_metadata ||--|| response_evaluations : "evaluated_by"
```

---

## 📁 Repository Structure

The repository is organized into three major independent modules:

*   **[`ari-agent-chain/`](./ari-agent-chain)**: Orquestrates the candidate-facing conversational chat.
    *   `api.py`: FastAPI server exposing helper API endpoints.
    *   `app.py`: Core logic for the Chainlit UI hooks and OpenAI Realtime WebSocket client.
    *   `bd/database/`: Defines ORM models, migration scripts, and seed files for PostgreSQL.
    *   `realtime/`: Real-time WebSocket connection handling and custom tools callable by the LLM.
*   **[`ari-eval-api/`](./ari-eval-api)**: Evaluation API and REST backend.
    *   `app/api/routes/evaluation.py`: REST routes for scoring individual answers and initializing interview entries.
    *   `app/services/evaluation_service.py`: Google Gemini API integration, prompt templates, and evaluation parser.
    *   `app/db/`: Relational client (`client.py`) and mock client (`mock_client.py`) for offline automated testing.
*   **[`ari-dashboard/`](./ari-dashboard)**: Streamlit dashboard application for recruiters.
    *   `app_streamlit.py`: Dashboard UI featuring database tables, Plotly charts, and overall feedback generator.
    *   `LLM_final_feedback.py`: Core service generating consolidated overall candidate feedback using Google Gemini.
    *   `utils.py`: SQL queries built on top of SQLAlchemy.

---

## 🚀 Local Installation & Deployment Guide

### Prerequisites
*   Python 3.10 or higher.
*   An active PostgreSQL server.
*   API keys for **OpenAI** and **Google Gemini (AI Studio)**.

---

### Step 1: Set Up the PostgreSQL Database
1. Create a PostgreSQL database (e.g., named `poc_ari_db`).
2. Configure the database connection string in each module's configuration (`DATABASE_URL=postgresql+psycopg2://<user>:<password>@<host>:<port>/poc_ari_db`).

---

### Step 2: Run the Evaluation API (`ari-eval-api`)
This backend service must be running to grade candidate answers in real time.

1. Navigate to the directory:
   ```bash
   cd ari-eval-api
   ```
2. Set up a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Create your `.env` configuration file based on `.env.example`:
   ```env
   DATABASE_URL=postgresql+psycopg2://postgres:password@localhost:5432/poc_ari_db
   GEMINI_API_KEY=your_gemini_api_key
   USE_MOCK_DB=False
   ```
4. Run the API server:
   ```bash
   python run.py
   ```
   *The API will be available at `http://localhost:8000`. You can inspect the interactive Swagger docs at `http://localhost:8000/docs`.*

---

### Step 3: Run the Candidate Agent (`ari-agent-chain`)
This module handles the WebSocket-based voice and text interview.

1. Open a new terminal and navigate to the folder:
   ```bash
   cd ari-agent-chain
   ```
2. Set up the virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Initialize the database schema and load seed data (questions and jobs):
   ```bash
   python bd/database/create_db.py
   python bd/database/seed.py
   ```
4. Create your `.env` configuration based on `.env.example`:
   ```env
   OPENAI_API_KEY=your_openai_api_key
   DB_CONNECTION_STRING=postgresql+psycopg2://postgres:password@localhost:5432/poc_ari_db
   EVALUATION_API_URL=http://localhost:8000/api
   ```
5. Run the Chainlit application:
   ```bash
   chainlit run app.py -w
   ```
   *The UI will open automatically in your browser at `http://localhost:8000` (or your configured Chainlit port).*

---

### Step 4: Run the Recruiter Dashboard (`ari-dashboard`)
This module allows recruiters to review completed evaluations.

1. Open a new terminal and navigate to the directory:
   ```bash
   cd ari-dashboard
   ```
2. Set up the virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Create your `.env` file:
   ```env
   DATABASE_URL=postgresql+psycopg2://postgres:password@localhost:5432/poc_ari_db
   GEMINI_API_KEY=your_gemini_api_key
   ```
4. Start the Streamlit application:
   ```bash
   streamlit run app_streamlit.py
   ```
   *The dashboard will be active at `http://localhost:8501`.*

---

## 🛠️ Technical Highlights (For Reviewers)

*   **Multi-Model Strategy:** Leveraging the OpenAI Realtime API for ultra-low latency conversational voice (native STT/TTS streaming) and Google Gemini (via FastAPI) asynchronously for technical answer evaluations and reporting.
*   **Structured Pydantic Validation:** Strict API models enforce expected output schemas (`Score: [val]`, `Feedback: [text]`) from the LLM, validating responses before saving them to the PostgreSQL database.
*   **Dependency Injection & Abstraction:** Designed using a service pattern that dynamically binds either the production SQLAlchemy client (`client.py`) or a simulated mock client (`mock_client.py`) based on environmental variables. This allows running unit tests without spinning up a database.
*   **Weighted Scoring Logic:** Evaluated answers are multiplied by a question importance index (`relevance_weight`), generating balanced interview results reflecting the core needs of the job profile.
