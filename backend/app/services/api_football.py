from typing import Dict, Any, Optional
import os
import httpx
from loguru import logger

API_KEY = os.getenv("API_FOOTBALL_KEY")
BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {"x-apisports-key": API_KEY} if API_KEY else {}


class APIFootballError(Exception):
    pass


async def fetch_fixtures(league_id: int, season: int = 2025) -> Optional[Dict[str, Any]]:
    """Fetch fixtures for a league and season."""
    if not API_KEY:
        logger.warning("API_FOOTBALL_KEY not set, using mock data")
        return {
            "response": [
                {
                    "fixture": {"id": i, "date": "2025-03-01T15:00:00Z"},
                    "teams": {
                        "home": {"name": f"Team {i*2}", "id": i*2},
                        "away": {"name": f"Team {i*2+1}", "id": i*2+1}
                    }
                } for i in range(1, 6)
            ]
        }
    
    url = f"{BASE_URL}/fixtures"
    params = {"league": league_id, "season": season}
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, headers=HEADERS, params=params)
            resp.raise_for_status()
            return resp.json()
    except Exception as e:
        logger.warning(f"API-Football fetch_fixtures failed: {e}")
        raise APIFootballError(str(e))


async def fetch_lineup(match_id: int) -> Optional[Dict[str, Any]]:
    """Fetch lineup information for a match."""
    if not API_KEY:
        logger.warning("API_FOOTBALL_KEY not set, using mock data")
        return {"response": []}
    
    url = f"{BASE_URL}/fixtures/lineups"
    params = {"fixture": match_id}
    
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(url, headers=HEADERS, params=params)
            resp.raise_for_status()
            return resp.json()
    except Exception as e:
        logger.warning(f"API-Football fetch_lineup failed: {e}")
        raise APIFootballError(str(e))


async def fetch_standings(league_id: int, season: int = 2025) -> Optional[Dict[str, Any]]:
    """Fetch league standings."""
    if not API_KEY:
        logger.warning("API_FOOTBALL_KEY not set, using mock data")
        return {"response": []}
    
    url = f"{BASE_URL}/standings"
    params = {"league": league_id, "season": season}
    
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(url, headers=HEADERS, params=params)
            resp.raise_for_status()
            return resp.json()
    except Exception as e:
        logger.warning(f"API-Football fetch_standings failed: {e}")
        raise APIFootballError(str(e))


async def fetch_statistics(match_id: int) -> Optional[Dict[str, Any]]:
    """Fetch statistics for a match (goals, shots, possession, etc)."""
    if not API_KEY:
        logger.warning("API_FOOTBALL_KEY not set")
        return None
    
    url = f"{BASE_URL}/fixtures/statistics"
    params = {"fixture": match_id}
    
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(url, headers=HEADERS, params=params)
            resp.raise_for_status()
            return resp.json()
    except Exception as e:
        logger.warning(f"API-Football fetch_statistics failed: {e}")
        return None

