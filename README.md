# ValueBet Intelligence - Football Value Betting System

[![FastAPI](https://img.shields.io/badge/FastAPI-0.95.2-green?style=flat-square)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.2-blue?style=flat-square)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?style=flat-square)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square)](https://www.docker.com/)

A comprehensive AI-powered football value betting intelligence platform. Analyzes odds across multiple bookmakers, detects positive expected value betting opportunities, and provides predictive models for match outcomes.

## Features

### Core Intelligence
- **Ensemble Prediction Model** combining:
  - Poisson goal distribution models
  - Elo-based team strength ratings
  - XGBoost gradient boosting classifier
- **Automated Value Detection** - Scans betting markets for +EV opportunities
- **Kelly Criterion Staking** - Optimal bet sizing based on edge and confidence
- **Model Performance Tracking** - Brier score, log loss, and ROI metrics

### Betting Features
- **Opportunity Detection** - Real-time scanning across betting markets
- **Bet Management** - Track placed bets, outcomes, and P&L
- **Risk Management** - Bankroll allocation and Kelly fraction control
- **Analytics Dashboard** - ROI tracking, model performance, league statistics
- **Multi-Market Support** - 1X2, Over/Under 2.5, BTTS, and more

### Technical Stack
- **Backend**: FastAPI + SQLAlchemy with PostgreSQL
- **Task Queue**: Celery with Redis
- **ML**: XGBoost, scikit-learn, NumPy, Pandas
- **Frontend**: React 18 with Tailwind CSS
- **Containerization**: Docker & Docker Compose

## Project Structure

```
predict/
├── backend/                 # FastAPI backend service
│   ├── app/
│   │   ├── main.py         # FastAPI app initialization
│   │   ├── api.py          # REST API endpoints (30+ routes)
│   │   ├── auth.py         # Authentication routes
│   │   ├── models.py       # SQLAlchemy ORM models
│   │   ├── schemas.py      # Pydantic request/response schemas
│   │   ├── config.py       # Configuration management
│   │   ├── security.py     # JWT & password utilities
│   │   ├── db.py           # Database configuration
│   │   ├── tasks.py        # Celery background jobs
│   │   └── services/       # Business logic
│   │       ├── prediction.py      # Ensemble models
│   │       ├── value_detection.py # Opportunity scanning
│   │       ├── kelly.py           # Stake calculations
│   │       ├── api_football.py    # API-Football integration
│   │       ├── betfair.py         # Betfair API client
│   │       └── pinnacle_scraper.py # Pinnacle odds scraping
│   ├── tests/              # Comprehensive test suite
│   │   ├── conftest.py     # Pytest fixtures
│   │   ├── test_api.py     # API endpoint tests
│   │   ├── test_auth.py    # Authentication tests
│   │   ├── test_prediction.py # Model tests
│   │   ├── test_kelly.py   # Staking tests
│   │   └── test_value_detection.py # Detection tests
│   ├── alembic/            # Database migrations
│   │   └── versions/
│   ├── requirements.txt    # Python dependencies
│   ├── pytest.ini          # Pytest config
│   ├── Dockerfile          # Backend container
│   └── README.md

├── web/                     # React frontend application
│   ├── src/
│   │   ├── App.jsx         # Main app component with routing
│   │   ├── main.jsx        # React entry point
│   │   ├── pages/          # Page components
│   │   │   ├── Dashboard.jsx    # Main dashboard
│   │   │   ├── Opportunities.jsx # Value opportunities
│   │   │   ├── Bets.jsx         # Bet tracking
│   │   │   ├── Matches.jsx      # Match data
│   │   │   ├── Analytics.jsx    # Analytics & reports
│   │   │   ├── Login.jsx        # Login page
│   │   │   └── Register.jsx     # Registration page
│   │   ├── components/     # Reusable components
│   │   │   └── Layout.jsx  # Main layout with sidebar
│   │   ├── services/       # API client
│   │   │   └── api.js      # Axios API wrapper
│   │   ├── store/          # Zustand state management
│   │   │   └── auth.js     # Auth store
│   │   └── index.css       # Tailwind styles
│   ├── package.json
│   ├── vite.config.js      # Vite bundler config
│   ├── Dockerfile          # Frontend container
│   ├── index.html
│   └── README.md

├── models/                  # ML model training
│   ├── train_xgboost.py   # XGBoost model training
│   └── README.md

├── scraper/                 # Data scraper service
│   └── README.md

├── docker-compose.yml      # Multi-container orchestration
├── .env.example            # Environment variables template
├── .gitignore              # Git ignore rules
├── DEPLOYMENT.md           # Deployment guide
└── README.md              # This file
```

## Quick Start

### Using Docker (Recommended)

```bash
# Clone and setup
git clone <repo>
cd predict
cp .env.example .env
# Edit .env with your API keys

# Start all services
docker-compose up -d

# Access services
- Backend API: http://localhost:8000/api
- API Docs: http://localhost:8000/api/docs
- Frontend: http://localhost:3000
- Database: localhost:5432
```

### Local Development

#### Backend
```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Setup database
export DATABASE_URL=postgresql://postgres:password@localhost:5432/predict_db
alembic upgrade head

# Run development server
uvicorn backend.app.main:app --reload
```

#### Frontend
```bash
cd web

# Install dependencies
npm install

# Start dev server
npm run dev
```

#### Celery Workers (separate terminal)
```bash
cd backend
celery -A backend.app.tasks worker --loglevel=info
```

## API Documentation

All API endpoints are auto-documented at `/api/docs` (Swagger UI)

### Key Endpoints

**Authentication**
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user profile

**Value Opportunities**
- `GET /api/opportunities/live` - Get active +EV opportunities
- `POST /api/opportunities/{id}/place_bet` - Place bet on opportunity
- `POST /api/opportunities/{id}/dismiss` - Dismiss opportunity

**Matches & Predictions**
- `GET /api/matches/upcoming` - Upcoming matches (7 days)
- `GET /api/matches/live` - Currently live matches
- `POST /api/predictions` - Create match prediction
- `GET /api/predictions/match/{id}` - Get match predictions

**Bets**
- `GET /api/bets` - List all bets
- `PUT /api/bets/{id}` - Settle/resolve a bet

**Analytics**
- `GET /api/analytics/roi` - ROI statistics
- `GET /api/analytics/model-performance` - Model performance metrics
- `GET /api/analytics/league-stats` - League statistics

See [Swagger docs](http://localhost:8000/api/docs) for complete API reference.

## Configuration

### Environment Variables

Create `.env` file (copy from `.env.example`):

```env
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/predict_db

# Redis
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1

# API Keys
API_FOOTBALL_KEY=your_api_football_key
BETFAIR_API_KEY=your_betfair_key
PINNACLE_API_KEY=your_pinnacle_key

# Security
SECRET_KEY=your-super-secret-key
JWT_SECRET_KEY=your-jwt-secret

# Betting Parameters
DEFAULT_BANKROLL=5000.0
DEFAULT_KELLY_FRACTION=0.25
MIN_EDGE_THRESHOLD=0.05
```

## Database Models

- **User** - User accounts with bankroll tracking
- **League** - Football leagues
- **Team** - Team data with Elo ratings and xG stats
- **Match** - Match fixtures and scores
- **Odds** - Market odds from bookmakers
- **Prediction** - Model predictions for matches
- **Alert** - Detected value opportunities
- **Bet** - Placed bets and outcomes
- **ModelPerformance** - Model accuracy metrics
- **ModelWeights** - Ensemble weighting configuration

## Prediction Models

### Poisson Model (30% weight)
- Uses expected goals (xG) to model goal distribution
- Calculates match outcome probabilities
- Handles draws, over/under scenarios

### Elo Model (20% weight)
- Team strength ratings based on history
- Home advantage adjustment (~65 rating points)
- Updates dynamically after each match

### XGBoost Model (50% weight)
- Gradient boosting classifier
- Trained on historical match data
- Features: form, xG, team stats, head-to-head
- Highest individual weight due to superior performance

**Ensemble Combination**
- Weighted average of three models
- Dynamically adjustable weights via database
- Confidence score based on model agreement

## Background Tasks

Celery tasks run automatically via Beat scheduler:

- **fetch_fixtures** (every 6 hours) - Import new matches from API-Football
- **calculate_predictions** (manual) - Generate model predictions for match
- **detect_value_opportunities** (every hour) - Scan for +EV betting opportunities
- **settle_finished_matches** (every 30 min) - Update Elo ratings, log performance
- **cleanup_old_data** (daily 3am) - Archive old finished matches and logs

## Testing

Run tests locally or in Docker:

```bash
# Backend tests
cd backend
pytest                          # Run all tests
pytest tests/test_api.py       # Run specific test file
pytest -v --cov=app           # With coverage report

# Frontend tests
cd web
npm test
npm run lint
```

## Performance Metrics

Typical throughput and latencies (local environment):
- Prediction generation: ~150ms
- Value detection scan: ~2s per 20 matches
- API response: <100ms (p95)
- Database queries: <50ms average

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for:
- Docker deployment
- Kubernetes setup
- AWS/GCP/Azure deployment
- Performance optimization
- Scaling strategies
- Monitoring & logging

## Development Roadmap

- [ ] Mobile app (iOS/Android) with push notifications
- [ ] Live streaming odds integration
- [ ] Advanced player availability tracking
- [ ] Injury and suspension prediction
- [ ] Weather impact modeling
- [ ] Market movement analysis
- [ ] Automated bet placement API
- [ ] Multi-currency support

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

This project is proprietary. All rights reserved.

## Support

- Documentation: See README.md files in each directory
- API Docs: http://localhost:8000/api/docs
- Issues: Create an issue in the repository

## Disclaimer

This software is for educational and informational purposes only. While models are trained on historical data, betting always carries risk. Users are solely responsible for their betting decisions and outcomes. Past performance is not indicative of future results.

