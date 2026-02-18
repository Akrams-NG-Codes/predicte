# Backend

FastAPI backend for the value-betting system.

Run locally (inside repo root):

```bash
pip install -r backend/requirements.txt
export DATABASE_URL=postgresql://postgres:password@localhost:5432/predict_db
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

Windows PowerShell (recommended) - create virtual environment and install dependencies:

```powershell
cd c:/Users/This Pc/Desktop/predict
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r backend/requirements.txt
$env:DATABASE_URL = "postgresql://postgres:password@localhost:5432/predict_db"
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

Quick dependency check (useful for IDEs reporting missing imports):

```powershell
python backend/check_deps.py
```

If Pylance still shows missing imports in VS Code, ensure the workspace Python interpreter is set to the created `.venv`.
