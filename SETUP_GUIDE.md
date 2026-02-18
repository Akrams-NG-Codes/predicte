# ValueBet Intelligence - Development Setup Guide

## ⚠️ Python Version Compatibility

This project is currently running on **Python 3.14.2**, which is a very recent development release. While this provides access to the latest Python features, several popular packages haven't fully adapted their code to Python 3.14 yet.

### Current Status
- **Python 3.14**: ❌ Not fully compatible (packages have type-checking issues)
- **Python 3.11/3.12**: ✅ Fully compatible (recommended)
- **Python 3.13**: ✅ Mostly compatible with occasional issues

## Recommended Solutions

### Option 1: Use Docker (Best for Development) ⭐ RECOMMENDED

Docker automatically manages Python versions and all dependencies:

```bash
# Start all services with Docker
docker-compose up -d

# Backend will be at: http://localhost:8000
# API Docs at: http://localhost:8000/api/docs
# Frontend will be at: http://localhost:3000
```

**Advantages:**
- ✅ No local Python version issues
- ✅ All services containerized and isolated
- ✅ Same environment as production
- ✅ Easy to manage databases (PostgreSQL) and cache (Redis)

### Option 2: Use Python 3.11 or 3.12 (Local Development)

If you want to develop without Docker:

1. **Install Python 3.11/3.12** from [python.org](https://www.python.org/downloads/)

2. **Create a new virtual environment** with the stable Python version:
```bash
# Remove old venv
rmdir /s .venv

# Create new venv with Python 3.12
py -3.12 -m venv .venv

# Activate it
.\.venv\Scripts\Activate.ps1

# Install dependencies
cd backend
pip install -r requirements.txt
cd ..
```

3. **Run the backend**:
```bash
cd backend
uvicorn app.main:app --reload
```

4. **Run the frontend** (in a new terminal):
```bash
cd web
npm install
npm run dev
```

### Option 3: Use pyenv (Advanced - Recommended for Multiple Python Versions)

Use pyenv to manage multiple Python versions:

```bash
# Install pyenv from https://github.com/pyenv-win/pyenv-win (Windows)

# List available versions
pyenv versions

# Install Python 3.12
pyenv install 3.12.0

# Create .python-version file
echo "3.12.0" > .python-version

# Rebuild venv
rmdir /s .venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## Current Environment Status

```
Installed Python: 3.14.2 (development version)
Virtual Environment: ✅ Created at .venv
Installed Packages: Attempted (may have compatibility issues)
```

### Known Issues with Python 3.14

1. **SQLAlchemy compatibility**: Type annotation changes in Python 3.14 cause issues
2. **NumPy/Pandas compatibility**: Certain versions incompatible
3. **General typing changes**: `TypingOnly` metaclass behavior changed

These issues don't exist with Python 3.11 or 3.12.

## What's in the Project

```
backend/          - FastAPI REST API (Python)
├── app/
│   ├── main.py  - Application entry point
│   ├── api.py   - 35+ API endpoints
│   ├── models.py - 13 database models
│   ├── tasks.py - 5 Celery background jobs
│   └── services/ - Business logic
├── tests/        - Test suite (pytest)
└── requirements.txt

web/              - React frontend (Node.js)
├── src/
│   ├── pages/   - 7 page components
│   ├── App.jsx  - Main routing
│   └── services/api.js - API client
└── package.json

docker-compose.yml - Complete infrastructure setup
.env.example       - Configuration template
```

## Quick Start (Choose One)

### 🐳 Using Docker (Recommended)
```bash
docker-compose up -d
# Visit http://localhost:3000
```

### 🐍 Using Python 3.12 Locally
```bash
# Install Python 3.12 first
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
cd backend && pip install -r requirements.txt && cd ..
cd backend && uvicorn app.main:app --reload
# In new terminal:
cd web && npm install && npm run dev
```

## Environment Configuration

Before running the application, create a `.env` file from `.env.example`:

```bash
cp .env.example .env
```

Edit `.env` with your values:

```env
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/predict_db

# API Keys (get from providers)
API_FOOTBALL_KEY=your_key
BETFAIR_API_KEY=your_key
PINNACLE_API_KEY=your_key

# Security
JWT_SECRET_KEY=your-secret-key-here
```

## Troubleshooting

### "Import could not be resolved" errors in VS Code

These are type-checking warnings and can be safely ignored:
- VS Code Pylance will disable import checking on Python 3.14
- The code will still run correctly in Docker or with Python 3.11/3.12

### Database connection errors

Make sure PostgreSQL is running:
```bash
# Using Docker
docker-compose up postgres
```

### Port already in use

Change ports in `docker-compose.yml`:
```yaml
backend:
  ports:
    - "8001:8000"  # Use 8001 instead of 8000
```

### Frontend not loading

Make sure Node.js is installed (v18+):
```bash
node --version
```

## Development Workflow

### 1. Start services
```bash
docker-compose up -d
```

### 2. Create a user
```bash
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"password123"}'
```

### 3. Access the app
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/api/docs
- API Health: http://localhost:8000/api/health

### 4. Run tests
```bash
cd backend
pytest
pytest --cov=app  # With coverage
```

### 5. Database migrations
```bash
cd backend
alembic upgrade head  # Apply migrations
alembic revision --autogenerate -m "Add new table"  # Create migration
```

## Project Structure Reference

```
predict/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI application
│   │   ├── api.py           # REST API (35+ endpoints)
│   │   ├── auth.py          # Authentication
│   │   ├── models.py        # Database models (13)
│   │   ├── schemas.py       # Pydantic models (15+)
│   │   ├── db.py            # Database connection
│   │   ├── config.py        # Settings
│   │   ├── security.py      # JWT & password handling
│   │   ├── tasks.py         # Celery tasks (5)
│   │   └── services/        # Business logic
│   │       ├── prediction.py     # ML ensemble
│   │       ├── value_detection.py
│   │       ├── kelly.py
│   │       ├── api_football.py
│   │       ├── betfair.py
│   │       └── pinnacle_scraper.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_api.py
│   │   ├── test_auth.py
│   │   ├── test_prediction.py
│   │   ├── test_kelly.py
│   │   └── test_value_detection.py
│   ├── alembic/             # Database migrations
│   ├── requirements.txt     # Python dependencies
│   ├── pytest.ini
│   └── Dockerfile
├── web/
│   ├── src/
│   │   ├── main.jsx         # React entry
│   │   ├── App.jsx          # Router
│   │   ├── index.css        # Styles (Tailwind)
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Login.jsx
│   │   │   ├── Register.jsx
│   │   │   ├── Opportunities.jsx
│   │   │   ├── Bets.jsx
│   │   │   ├── Matches.jsx
│   │   │   └── Analytics.jsx
│   │   ├── components/
│   │   │   └── Layout.jsx
│   │   ├── services/
│   │   │   └── api.js       # HTTP client
│   │   └── store/
│   │       └── auth.js      # Zustand auth
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── Dockerfile
├── models/
│   ├── train_xgboost.py     # ML model training
│   └── README.md
├── docker-compose.yml       # Services: postgres, redis, backend, web, etc.
├── .env.example            # Configuration template
├── requirements.txt        # Copy from backend/
├── README.md               # Project overview
├── ARCHITECTURE.md         # System design
├── DEPLOYMENT.md           # Deployment guide
├── COMPLETION_SUMMARY.md   # Project status
├── FILE_REFERENCE.md       # File index
└── INDEX.md               # This guide
```

## API Endpoints

The API provides 35+ endpoints across these groups:

**Authentication**
- `POST /api/register` - Create user
- `POST /api/login` - Get JWT token
- `GET /api/profile` - Get current user

**Leagues**
- `GET /api/leagues` - List all
- `POST /api/leagues` - Create
- `GET /api/leagues/{id}` - Get one

**Teams**
- `GET /api/teams` - List all
- `POST /api/teams` - Create
- `PATCH /api/teams/{id}` - Update Elo

**Matches**
- `GET /api/matches` - List all
- `POST /api/matches` - Create
- `PATCH /api/matches/{id}/score` - Update score

**And many more** for predictions, opportunities, bets, odds, analytics...

See `http://localhost:8000/api/docs` when running for complete interactive documentation.

## Next Steps

1. **Choose your setup method** (Docker recommended)
2. **Configure `.env`** with API keys
3. **Start services**: `docker-compose up -d`
4. **Register user**: Go to http://localhost:3000/register
5. **Start betting** 🎯

## Support Resources

- **API Docs**: http://localhost:8000/api/docs (Swagger UI)
- **Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)
- **Deployment**: See [DEPLOYMENT.md](DEPLOYMENT.md)
- **Files Guide**: See [FILE_REFERENCE.md](FILE_REFERENCE.md)
- **Completion**: See [COMPLETION_SUMMARY.md](COMPLETION_SUMMARY.md)

---

Good luck with the project! 🚀
