"""
Test suite for API endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
from backend.app.main import app
from backend.app.db import get_db, SessionLocal
from backend.app import models


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def db():
    """Create test database session."""
    db = SessionLocal()
    yield db
    db.close()


class TestHealthEndpoint:
    """Test health check endpoint."""
    
    def test_health(self, client):
        """Test health endpoint returns 200."""
        response = client.get("/health")
        assert response.status_code == 200
        assert "status" in response.json()


class TestLeagueEndpoints:
    """Test league CRUD endpoints."""
    
    def test_create_league(self, client, db):
        """Test creating a league."""
        response = client.post(
            "/api/leagues",
            params={"name": "Premier League", "country": "England", "tier": 1}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Premier League"
    
    def test_list_leagues(self, client, db):
        """Test listing leagues."""
        # Create a league first
        client.post("/api/leagues", params={"name": "La Liga", "country": "Spain"})
        
        response = client.get("/api/leagues")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestTeamEndpoints:
    """Test team CRUD endpoints."""
    
    def test_create_team(self, client):
        """Test creating a team."""
        response = client.post(
            "/api/teams",
            params={"name": "Manchester United", "elo_rating": 1550.0}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Manchester United"
        assert data["elo_rating"] == 1550.0
    
    def test_list_teams(self, client):
        """Test listing teams."""
        client.post("/api/teams", params={"name": "Liverpool"})
        
        response = client.get("/api/teams")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_update_team(self, client):
        """Test updating a team."""
        # Create team
        create_resp = client.post("/api/teams", params={"name": "Arsenal"})
        team_id = create_resp.json()["id"]
        
        # Update team
        response = client.put(
            f"/api/teams/{team_id}",
            params={"elo_rating": 1600.0}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["elo_rating"] == 1600.0


class TestMatchEndpoints:
    """Test match CRUD endpoints."""
    
    def test_get_upcoming_matches(self, client):
        """Test getting upcoming matches."""
        response = client.get("/api/matches/upcoming")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_live_matches(self, client):
        """Test getting live matches."""
        response = client.get("/api/matches/live")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestAnalyticsEndpoints:
    """Test analytics endpoints."""
    
    def test_get_roi_stats(self, client):
        """Test getting ROI statistics."""
        response = client.get("/api/analytics/roi")
        assert response.status_code == 200
        data = response.json()
        assert "roi_percent" in data
        assert "total_staked" in data
        assert "total_profit_loss" in data
