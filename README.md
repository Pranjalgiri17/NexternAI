# Nextern AI

Nextern AI is an internship intelligence platform that combines resume analysis, company fit insights, and a member dashboard experience.

## Features

- Resume intelligence with text upload or paste support
- Member sign in / sign up flow backed by FastAPI
- Resume analysis, skills extraction, top company match suggestions, strengths, and improvement recommendations
- Frontend pages for landing, dashboard, and analytics

## Repository structure

- `backend/` — FastAPI backend, auth endpoints, and resume analysis API
- `frontend/` — static HTML/CSS/JS frontend pages and UI interactions
- `NEXTERN.ipynb` — notebook asset included in the project

## Setup

```powershell
cd "c:\Users\Pranjal Giri\OneDrive\Desktop\NexternAI"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

## Run locally

```powershell
cd backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Then open `frontend/nextern-ai.html` in your browser.

## Notes

- The backend is configured to run on `http://127.0.0.1:8000`
- `frontend/nextern-ai.html` includes the auth and resume analysis flow
- The project uses a simple file-based user store for local testing

## License

This project is provided as-is for demonstration and learning purposes.
