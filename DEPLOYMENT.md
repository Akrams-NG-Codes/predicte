# Deployment Guide

## Prerequisites

- Docker and Docker Compose installed
- Python 3.11+ (for local development)
- Node.js 18+ (for web development)
- PostgreSQL credentials
- API keys for external services

## Environment Setup

1. Copy `.env.example` to `.env` and fill in your API keys:
   ```bash
   cp .env.example .env
   ```

2. Set required keys:
   - `DATABASE_URL`: PostgreSQL connection string
   - `CELERY_BROKER_URL` and `CELERY_RESULT_BACKEND`: Redis URLs
   - `API_FOOTBALL_KEY`: API-Football.com API key
   - `BETFAIR_API_KEY`: Betfair API credentials
   - `JWT_SECRET_KEY`: Random secret for JWT tokens

## Local Development

### Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
export DATABASE_URL="postgresql://postgres:password@localhost:5432/predict_db"
uvicorn backend.app.main:app --reload
```

### Web Setup
```bash
cd web
npm install
npm run dev
```

### Database Initialization
```bash
python backend/check_deps.py
# Run migrations if needed
alembic upgrade head
```

## Docker Deployment

### Quick Start
```bash
docker-compose up -d
```

This will start:
- PostgreSQL database (port 5432)
- Redis (port 6379)
- FastAPI backend (port 8000, http://localhost:8000/api/docs)
- Celery worker for background tasks
- Celery Beat for scheduled tasks
- React web frontend (port 3000)

### Stop Services
```bash
docker-compose down
```

### View Logs
```bash
docker-compose logs -f backend
docker-compose logs -f celery_worker
docker-compose logs -f web
```

## Production Deployment

### Using Docker

1. Build and push images to registry:
   ```bash
   docker build -t your-registry/predict-backend:latest ./backend
   docker build -t your-registry/predict-web:latest ./web
   docker push your-registry/predict-backend:latest
   docker push your-registry/predict-web:latest
   ```

2. Deploy with `docker-compose.yml` or k8s manifests

### Environment Variables
Set these in production:
- `DEBUG=false`
- `LOG_LEVEL=WARNING`
- Change `SECRET_KEY` and `JWT_SECRET_KEY` to strong random values
- Update CORS_ORIGINS to production domains
- Use managed PostgreSQL and Redis services

### Database Migration
```bash
docker-compose exec backend alembic upgrade head
```

### Health Checks
- Backend: `GET http://localhost:8000/health`
- Frontend: `GET http://localhost:3000/`

## Scaling

### Celery Workers
Add more workers by scaling:
```bash
docker-compose up -d --scale celery_worker=3
```

### Load Balancing
Use Nginx/HAProxy in front of backend instances

## Monitoring

### Logs
All services log to standard output (visible via docker-compose logs)

### Metrics
- Database: Monitor PostgreSQL performance
- Redis: Monitor queue depth
- Backend: API response times and error rates
- Frontend: Track user sessions

## Troubleshooting

### Database Connection Error
```bash
docker-compose logs postgres
# Check credentials and DATABASE_URL
```

### Celery Tasks Not Running
```bash
docker-compose logs celery_worker
# Ensure Redis is accessible
```

### Frontend Can't Connect to API
```bash
# Check REACT_APP_API_URL in web service
# Ensure backend is running: curl http://backend:8000/health
```

## Performance Optimization

1. **Database**: Enable connection pooling, add indexes
2. **Redis**: Tune memory policies for caching
3. **Frontend**: Enable gzip compression, use CDN
4. **API**: Add rate limiting, caching headers
5. **Celery**: Monitor queue depth, add more workers if needed
