# MindHarbor

**AI-powered mental wellness awareness and self-reflection platform with an independent, rule-based safety engine.**

![Status](https://img.shields.io/badge/status-in%20development-yellow)
![Backend](https://img.shields.io/badge/backend-FastAPI-009688)
![Frontend](https://img.shields.io/badge/frontend-React%20%2B%20TypeScript-61DAFB)
![Database](https://img.shields.io/badge/database-PostgreSQL-336791)
![AI](https://img.shields.io/badge/AI-Gemini-4285F4)

> **Important:** MindHarbor is an awareness and self-reflection tool. It is **not** a healthcare provider and does not diagnose conditions, recommend medication, assess suicide risk, or provide treatment. It is not a substitute for professional care.
>
> If you or someone you know is in crisis, contact local emergency services. In India, **Tele-MANAS (14416)** offers free, confidential, 24x7 mental health support.

---

## Overview

Many people experience everyday stress (academic pressure, work overload, feeling overwhelmed) without knowing where to start. Generic AI chatbots can also give overconfident or unsafe answers in sensitive conversations.

MindHarbor combines supportive AI conversations, wellness education and guided self-reflection with a safety layer that the language model **cannot override**.

**Core design principle:** the LLM generates supportive conversation, but the Python backend owns safety decisions, routing, authentication, privacy and response validation.

## Planned Features

- **AI Wellness Companion:** context-aware supportive chat powered by Gemini
- **Safety Engine:** input checks, policy routing, output validation and human-support escalation
- **Daily Check-ins:** optional, non-diagnostic mood reflection and history
- **Wellness Activities:** guided breathing, grounding exercises and journaling prompts
- **Knowledge Hub:** reviewed, sourced educational articles
- **Support Centre:** crisis and professional-support resources
- **Privacy Controls:** optional chat history, conversation deletion and account deletion

## How It Works

```
User message
    -> Input validation and safety classification
    -> Policy routing
        -> Escalation route: predefined safety protocol and support resources
        -> Standard route: Gemini generates a response
    -> Output validation (unsafe responses replaced with a safe fallback)
    -> Approved response returned to the user
```

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy 2.0, Alembic |
| AI | Google Gemini API (`google-genai`) |
| Auth | JWT, Argon2 |
| Testing | Pytest, Vitest |
| Deployment | Vercel (frontend), Render (backend), managed PostgreSQL |

**Architecture:** modular monolith. One FastAPI backend split into independent modules (`api`, `services`, `ai`, `safety`, `models`, `schemas`).

## Project Structure

```
MindHarbor/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/        # configuration
│   │   └── database/    # engine and sessions
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   └── src/
│       └── services/    # API client
├── docs/
└── postman/             # API request collection
```

The structure will grow as modules are added (see the roadmap).

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 14+

### 1. Clone the repository

```bash
git clone https://github.com/aditi-1731/MindHarbor.git
cd MindHarbor
```

### 2. Create the database

```sql
CREATE DATABASE mindharbor_db;
```

### 3. Backend

```bash
cd backend
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env        # then edit .env with your values
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`. Interactive docs are at `http://localhost:8000/docs`.

### 4. Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The app runs at `http://localhost:5173`.

### Environment variables

**`backend/.env`**
```
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@localhost:5432/mindharbor_db
FRONTEND_URL=http://localhost:5173
```

**`frontend/.env`**
```
VITE_API_BASE_URL=http://localhost:8000/api/v1
```


## Roadmap

### Week 1: Foundation
- [x] Repository structure
- [x] FastAPI backend with PostgreSQL connection
- [x] Health check endpoint
- [x] React + Vite + TypeScript + Tailwind frontend
- [x] Frontend-to-backend connection
- [ ] Alembic migrations
- [ ] Landing page

### Week 2: Authentication and core platform
- [ ] Registration, login and JWT authentication
- [ ] User profiles
- [ ] Chat session APIs
- [ ] Protected routes and dashboard layout

### Week 3: AI companion and safety engine
- [ ] Gemini integration and prompt management
- [ ] Conversation context management
- [ ] Input classification, policy routing and output validation
- [ ] Crisis-support handling

### Week 4: Wellness features
- [ ] Mood check-ins and history
- [ ] Breathing, grounding and journaling activities
- [ ] Knowledge hub and support centre

### Week 5: Testing and deployment
- [ ] Automated tests and safety evaluation dataset
- [ ] Rate limiting, privacy review and security checks
- [ ] Deployment and documentation

## Safety and Privacy Principles

- No diagnosis, medication advice or treatment claims
- Uncertain cases are handled conservatively, with supportive responses and human-support options
- Raw crisis-message content is not stored in safety logs
- Users control their data: optional history, deletable conversations and accounts
- A good test score is never presented as proof of clinical safety

## Author

**Aditi Tripathi**
