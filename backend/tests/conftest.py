"""
Pytest configuration and fixtures.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.db import Base, get_db
from backend.app import models

# Use in-memory SQLite for tests
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db: Session):
    """Create test client with test database."""
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_user(db: Session):
    """Create a sample user for testing."""
    from backend.app.security import hash_password
    
    user = models.User(
        username="testuser",
        email="test@example.com",
        hashed_password=hash_password("password123"),
        is_active=True,
        bankroll=5000.0
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def sample_league(db: Session):
    """Create a sample league for testing."""
    league = models.League(
        name="Premier League",
        country="England",
        tier=1,
        active=True
    )
    db.add(league)
    db.commit()
    db.refresh(league)
    return league


@pytest.fixture
def sample_teams(db: Session, sample_league):
    """Create sample teams for testing."""
    home_team = models.Team(
        name="Manchester United",
        league_id=sample_league.id,
        elo_rating=1600.0,
        home_attack_xg=1.5,
        home_defense_xg=0.8,
        away_attack_xg=1.2,
        away_defense_xg=1.0
    )
    away_team = models.Team(
        name="Liverpool",
        league_id=sample_league.id,
        elo_rating=1550.0,
        home_attack_xg=1.6,
        home_defense_xg=0.7,
        away_attack_xg=1.3,
        away_defense_xg=0.9
    )
    db.add_all([home_team, away_team])
    db.commit()
    return home_team, away_team


@pytest.fixture
def sample_match(db: Session, sample_league, sample_teams):
    """Create a sample match for testing."""
    from datetime import datetime, timedelta
    
    home_team, away_team = sample_teams
    match = models.Match(
        home_team_id=home_team.id,
        away_team_id=away_team.id,
        league_id=sample_league.id,
        match_time=datetime.utcnow() + timedelta(days=1),
        status=models.MatchStatus.SCHEDULED
    )
    db.add(match)
    db.commit()
    db.refresh(match)
    return match
