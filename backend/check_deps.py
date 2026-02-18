"""Simple dependency checker to report missing Python packages used by the project.
Run: python backend/check_deps.py
"""

modules = [
    "fastapi",
    "uvicorn",
    "sqlalchemy",
    "psycopg2",
    "alembic",
    "celery",
    "redis",
    "httpx",
    "numpy",
    "pandas",
    "xgboost",
    "loguru",
]

missing = []
for m in modules:
    try:
        __import__(m)
    except Exception as e:
        missing.append((m, str(e)))

if not missing:
    print("All checked dependencies import successfully.")
else:
    print("The following dependencies failed to import:")
    for name, err in missing:
        print(f" - {name}: {err}")
    print("\nInstall missing packages with:\n  pip install -r backend/requirements.txt")
