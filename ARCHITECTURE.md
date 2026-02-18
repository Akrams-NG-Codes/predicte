# System Architecture

## Overview

ValueBet Intelligence is a microservices-based application with three main components:

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface                            │
│                    React Web Dashboard                           │
│                    (Port 3000)                                   │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP/WebSocket
                           │
┌──────────────────────────┴──────────────────────────────────────┐
│                    API Gateway                                   │
│              FastAPI + Uvicorn                                  │
│              (Port 8000 /api)                                   │
├────────────────────────────────────────────────────────────────┤
│  Routes:                                                        │
│  • Authentication (JWT)                                        │
│  • Opportunities API (Value detection)                         │
│  • Bets Management                                             │
│  • Match Data                                                  │
│  • Analytics & Reports                                        │
└──────────────────────────┬──────────────────────────────────────┘
                           │
            ┌──────────────┼──────────────┐
            │              │              │
            ▼              ▼              ▼
       ┌────────┐    ┌─────────┐   ┌──────────┐
       │Database│    │Job Queue│   │Cache/   │
       │        │    │         │   │Sessions │
       │Postgre │    │Celery + │   │         │
       │SQL     │    │Redis    │   │Redis    │
       │        │    │         │   │         │
       └────────┘    └────┬────┘   └──────────┘
                          │
                          ▼
                  ┌─────────────────┐
                  │ Background Jobs │
                  │                 │
                  │ • Fetch fixtures│
                  │ • Predict       │
                  │ • Detect value  │
                  │ • Settle bets   │
                  └─────────────────┘
```

---

## Component Details

### 1. Frontend (React Web App)

**Technology**: React 18 + Vite + Tailwind CSS + Zustand

**Responsibilities**:
- User authentication (login/register)
- Dashboard visualization
- Opportunity management UI
- Bet tracking interface
- Analytics presentation
- Real-time updates

**State Management**:
- Zustand for auth state
- React Query patterns for API caching
- Local component state for UI

**Key Features**:
- Responsive design (mobile-friendly)
- Dark theme optimized for trading
- Real-time opportunity alerts
- Analytics charts

---

### 2. Backend (FastAPI)

**Technology**: FastAPI + SQLAlchemy + Pydantic

**Architecture Layers**:

#### API Layer (`/app/api.py`)
- REST endpoints for CRUD operations
- Request validation with Pydantic
- Response formatting
- Error handling
- ~35 endpoints covering:
  - League, Team, Match CRUD
  - Prediction management
  - Opportunity detection
  - Bet lifecycle
  - Analytics

#### Service Layer (`/app/services/`)
- **prediction.py**: Ensemble models (Poisson, Elo, XGBoost)
- **value_detection.py**: Opportunity scanning logic
- **kelly.py**: Stake sizing calculations
- **api_football.py**: External API integration
- **betfair.py**: Betfair odds fetching
- **pinnacle_scraper.py**: Pinnacle odds scraping
- **utils/http.py**: Resilient HTTP client

#### Model Layer (`/app/models.py`)
- SQLAlchemy ORM models
- Database schema
- Relationships and constraints

#### Database Layer (`/app/db.py`)
- Connection pooling
- Session management
- Database initialization
- Dependency injection for Sessions

#### Authentication (`/app/auth.py`, `/app/security.py`)
- User registration/login
- JWT token generation/validation
- Password hashing (bcrypt)
- Role-based access control

---

### 3. Task Queue (Celery + Redis)

**Technology**: Celery + Redis

**Background Jobs**:

| Task | Schedule | Purpose |
|------|----------|---------|
| `fetch_fixtures_task` | Every 6 hours | Imports new matches from API-Football |
| `calculate_predictions_task` | On-demand | Generates predictions for specific match |
| `detect_value_opportunities_task` | Every hour | Scans all matches for +EV opportunities |
| `settle_finished_matches_task` | Every 30 min | Updates Elo, logs model performance |
| `cleanup_old_data_task` | Daily @ 3 AM | Archives old data, maintains DB health |

**Technology Stack**:
- Worker: Processes background jobs
- Beat: Schedules periodic tasks
- Redis: Message broker and result backend

---

### 4. Database (PostgreSQL)

**Schema**:

```
users
├── id (PK)
├── username (UNIQUE)
├── email (UNIQUE)
├── hashed_password
├── role (ENUM: user, admin)
└── bankroll (Float)

leagues
├── id (PK)
├── name
├── country
├── tier (INT)
└── active (BOOL)

teams
├── id (PK)
├── name
├── league_id (FK)
├── elo_rating
├── home_attack_xg / home_defense_xg
└── away_attack_xg / away_defense_xg

matches
├── id (PK)
├── home_team_id (FK)
├── away_team_id (FK)
├── league_id (FK)
├── match_time (DateTime)
├── status (ENUM: SCHEDULED, LIVE, FINISHED)
├── home_score / away_score
├── home_xg / away_xg
└── created_at / updated_at

odds
├── id (PK)
├── match_id (FK)
├── bookmaker
├── market
├── selection
├── odds (Float)
├── implied_prob
└── recorded_at

predictions
├── id (PK)
├── match_id (FK)
├── model_version
├── home_prob / draw_prob / away_prob
├── confidence
├── features_json
└── calculated_at

alerts
├── id (PK)
├── match_id (FK)
├── market
├── selection
├── detected_odds
├── true_prob
├── edge
├── recommended_stake
├── status (ENUM: PENDING, DISMISSED, PLACED)
└── sent_at / dismissed_at

bets
├── id (PK)
├── alert_id (FK)
├── placed_odds
├── stake
├── bookmaker
├── outcome
├── profit_loss
├── settled_at
└── notes

model_performance
├── id (PK)
├── model_version
├── match_id (FK)
├── predicted_prob
├── actual_result
├── brier_score / log_loss
└── created_at
```

---

## Data Flow

### Prediction Pipeline

```
1. Fixture Import
   API-Football → Fetch → Team/Match data → Database

2. Feature Engineering
   Team stats (Elo, xG) + Match context → Feature vector

3. Model Prediction (Ensemble)
   Feature vector → [Poisson, Elo, XGBoost] → Weighted avg → Probabilities

4. Value Detection
   Predicted prob vs Market odds → Edge > threshold → Alert

5. Stake Sizing
   Edge + Odds + Confidence + Bankroll → Kelly criterion → Stake

6. Bet Settlement
   Match result → Update Elo → Log model performance → Calculate P&L
```

### Request/Response Cycle

```
User → Frontend UI → HTTP Request → FastAPI Endpoint
                           ↓
                    Pydantic validation
                           ↓
                    Service layer logic
                           ↓
                    SQLAlchemy ORM queries
                           ↓
                    PostgreSQL Database
                           ↓
                    Return Response JSON
                           ↓
State update → React Re-render → User sees changes
```

---

## Deployment Architecture

### Local Development

```
Docker Compose (Single host)
├── PostgreSQL container
├── Redis container
├── FastAPI container (dev mode with hot reload)
├── Celery Worker container
├── Celery Beat container
└── React container (Vite dev server)
```

### Production (Recommended)

```
Load Balancer (Nginx/HAProxy)
│
├── FastAPI Pods (Kubernetes)
│   ├── Instance 1
│   ├── Instance 2
│   └── Instance N
│
├── Managed Database (RDS/Cloud SQL)
│   └── PostgreSQL (replicated, backed up)
│
├── Managed Cache (ElastiCache/Memorystore)
│   └── Redis (replicated, persistent)
│
├── Celery Worker Pods (Kubernetes)
│   ├── Instance 1
│   ├── Instance 2
│   └── Instance N
│
└── React Distribution (CDN)
    └── Served from S3/Cloud Storage
```

---

## Security Architecture

### Authentication & Authorization

```
Registration → Hash pwd → Store in DB
Login → Verify pwd → Generate JWT → Return token
API Call → Extract JWT → Validate signature & expiry → Get user_id
Request → Check user_id → Load user role → Authorize action
```

### Data Protection

- **At Rest**: Database encryption enabled
- **In Transit**: HTTPS/TLS for all endpoints
- **API Keys**: Environment variables, never in code
- **Passwords**: bcrypt hashing (cost=12)
- **Tokens**: JWT with 24-hour expiry, RS256 signing (in production)

---

## Performance Optimization

### Database
- Connection pooling (SQLAlchemy)
- Indexed queries on frequently searched columns
- Read replicas for analytics queries
- Query optimization and monitoring

### Caching
- Redis for session storage
- Celery result caching
- HTTP cache headers for frontend assets
- API response caching for slow endpoints

### API
- Pagination for list endpoints
- Async/await for I/O operations
- Request rate limiting
- GZIP compression

### Frontend
- Code splitting and lazy loading
- Asset minification and compression
- Service worker for offline support
- Image optimization

---

## Monitoring & Logging

### Application Logs
- Structured JSON logging with Loguru
- Log levels: DEBUG, INFO, WARNING, ERROR
- Centralizable: Docker stdout, stdout to ELK stack

### Metrics
- API response times (FastAPI middleware)
- Database query performance (SQLAlchemy)
- Queue depth (Celery)
- Model prediction accuracy (stored in DB)

### Alerts
- Model performance degradation
- Database connection pool exhaustion
- High error rates
- Prediction failures

---

## Scalability Considerations

### Horizontal Scaling
- FastAPI stateless: scale with Kubernetes HPA
- Celery workers: scale independently based on queue depth
- Database: managed RDS with read replicas
- Redis: cluster mode for high throughput

### Vertical Scaling
- FastAPI: uvicorn worker configuration
- Celery: task routing and prefetch limits
- Database: instance type and storage
- Redis: memory limit and eviction policies

### Future Architecture Enhancements
- Microservices (split prediction, odds, bets services)
- Event streaming (Kafka) for real-time data
- Distributed tracing (Jaeger)
- GraphQL for flexible queries
- gRPC for internal service communication
