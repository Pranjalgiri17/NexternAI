# Nextern AI

A lightweight internship intelligence project with a FastAPI backend and static HTML/CSS/JS frontend.

## Structure

- `backend/` — FastAPI application and API endpoints
- `frontend/` — static frontend pages and styles
- `NEXTERN.ipynb` — notebook asset

## Getting Started

```powershell
cd "c:\Users\Pranjal Giri\OneDrive\Desktop\NexternAI"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
cd backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Then open `frontend/nextern-ai.html` in a browser.
