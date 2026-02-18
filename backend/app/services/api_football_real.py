"""
Real API-Football Integration
Fetches live football data from api-football-v1.p.rapidapi.com
"""
import httpx
import asyncio
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import os

API_KEY = os.getenv("API_FOOTBALL_KEY", "")
API_HOST = os.getenv("API_FOOTBALL_HOST", "api-football-v1.p.rapidapi.com")
BASE_URL = "https://api-football-v1.p.rapidapi.com"

class APIFootballClient:
    """Client for api-football.com API"""
    
    def __init__(self):
        self.api_key = API_KEY
        self.api_host = API_HOST
        self.base_url = BASE_URL
        self.headers = {
            "X-RapidAPI-Key": self.api_key,
            "X-RapidAPI-Host": self.api_host,
        }
    
    async def _request(self, endpoint: str, params: Dict = None) -> Dict[str, Any]:
        """Make HTTP request to API-Football"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                url = f"{self.base_url}{endpoint}"
                response = await client.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                data = response.json()
                
                if data.get("response"):
                    return data["response"]
                return data
        except Exception as e:
            print(f"API-Football error: {e}")
            return []
    
    async def get_fixtures(
        self, 
        league_id: int = 39,  # Premier League
        season: int = 2025,
        status: str = "scheduled"
    ) -> List[Dict[str, Any]]:
        """Get fixtures for a league"""
        params = {
            "league": league_id,
            "season": season,
            "status": status,
        }
        return await self._request("/fixtures", params)
    
    async def get_all_upcoming_fixtures(self, days_ahead: int = 30) -> List[Dict[str, Any]]:
        """Get upcoming fixtures across popular leagues"""
        popular_leagues = [
            39,  # Premier League
            140,  # La Liga
            78,  # Bundesliga
            135,  # Serie A
            61,  # Ligue 1
        ]
        
        all_fixtures = []
        for league_id in popular_leagues:
            try:
                fixtures = await self.get_fixtures(league_id=league_id, status="scheduled")
                all_fixtures.extend(fixtures)
            except Exception as e:
                print(f"Error fetching fixtures for league {league_id}: {e}")
                continue
        
        return all_fixtures
    
    async def get_teams(self, league_id: int = 39, season: int = 2025) -> List[Dict[str, Any]]:
        """Get all teams in a league"""
        params = {
            "league": league_id,
            "season": season,
        }
        return await self._request("/teams", params)
    
    async def get_standings(self, league_id: int = 39, season: int = 2025) -> List[Dict[str, Any]]:
        """Get league standings (table)"""
        params = {
            "league": league_id,
            "season": season,
        }
        return await self._request("/standings", params)
    
    async def get_match_statistics(self, fixture_id: int) -> Dict[str, Any]:
        """Get statistics for a specific match"""
        params = {"fixture": fixture_id}
        return await self._request("/fixtures/statistics", params)
    
    async def get_match_events(self, fixture_id: int) -> List[Dict[str, Any]]:
        """Get events (goals, cards, etc) for a match"""
        params = {"fixture": fixture_id}
        return await self._request("/fixtures/events", params)
    
    async def get_leagues(self) -> List[Dict[str, Any]]:
        """Get all available leagues"""
        return await self._request("/leagues")
    
    async def search_team(self, team_name: str) -> List[Dict[str, Any]]:
        """Search for a team by name"""
        params = {"search": team_name}
        return await self._request("/teams", params)

# Singleton instance
_api_client = None

def get_api_client() -> APIFootballClient:
    """Get or create API client"""
    global _api_client
    if _api_client is None:
        _api_client = APIFootballClient()
    return _api_client

# Utility functions for demo server

async def fetch_premier_league_fixtures() -> List[Dict]:
    """Fetch real Premier League upcoming fixtures"""
    client = get_api_client()
    fixtures = await client.get_fixtures(league_id=39, status="scheduled")
    
    return [
        {
            "id": f.get("fixture", {}).get("id"),
            "home_team": f.get("teams", {}).get("home", {}).get("name"),
            "away_team": f.get("teams", {}).get("away", {}).get("name"),
            "date": f.get("fixture", {}).get("date", "").split("T")[0],
            "status": "SCHEDULED",
            "home_score": None,
            "away_score": None,
            "league_id": 39,
        }
        for f in fixtures[:10]  # Limit to 10 for demo
    ]

async def fetch_all_leagues() -> List[Dict]:
    """Fetch all available leagues"""
    client = get_api_client()
    leagues = await client.get_leagues()
    
    result = []
    for league_data in leagues[:50]:  # Limit to 50 leagues
        league = league_data.get("league", {})
        result.append({
            "id": league.get("id"),
            "name": league.get("name"),
            "country": league.get("country"),
            "season": league_data.get("seasons", [{}])[0].get("year"),
            "logo": league.get("logo"),
        })
    
    return result

async def fetch_league_teams(league_id: int) -> List[Dict]:
    """Fetch teams in a league"""
    client = get_api_client()
    teams = await client.get_teams(league_id=league_id)
    
    return [
        {
            "id": t.get("team", {}).get("id"),
            "name": t.get("team", {}).get("name"),
            "logo_url": t.get("team", {}).get("logo"),
        }
        for t in teams
    ]

async def test_connection() -> bool:
    """Test if API connection works"""
    try:
        client = get_api_client()
        leagues = await client.get_leagues()
        return len(leagues) > 0
    except Exception as e:
        print(f"Connection test failed: {e}")
        return False

if __name__ == "__main__":
    # Test the integration
    async def main():
        # Test connection
        connected = await test_connection()
        print(f"✅ API Connected: {connected}")
        
        # Test fetching premier league fixtures
        fixtures = await fetch_premier_league_fixtures()
        print(f"✅ Found {len(fixtures)} Premier League fixtures")
        for fixture in fixtures[:3]:
            print(f"  - {fixture['home_team']} vs {fixture['away_team']} ({fixture['date']})")
    
    asyncio.run(main())
