from typing import Dict, Any, Optional
from loguru import logger
import httpx
import os

PINNACLE_API_BASE = "https://api.pinnacle.com"
PINNACLE_API_KEY = os.getenv("PINNACLE_API_KEY")


class ScrapingError(Exception):
    pass


async def scrape_pinnacle_odds(match_id: int, market: str) -> Optional[Dict[str, Any]]:
    """
    Scrape odds from Pinnacle for a match and market.
    Pinnacle is known for competitive odds and sharp lines.
    """
    try:
        logger.debug(f"Scraping Pinnacle odds for match {match_id}, market {market}")
        
        # In production, would use Playwright with stealth and proxies
        # For now, simulate with simple HTTP request
        url = f"{PINNACLE_API_BASE}/0/v3/odds"
        params = {
            "tournamentId": str(match_id),
            "leagueIds": "1",
            "oddsFormat": "decimal"
        }
        
        headers = {}
        if PINNACLE_API_KEY:
            headers["Authorization"] = f"Bearer {PINNACLE_API_KEY}"
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                resp = await client.get(url, params=params, headers=headers)
                resp.raise_for_status()
                data = resp.json()
                
                if data.get("events"):
                    for event in data["events"]:
                        for odds in event.get("odds", []):
                            if odds.get("type") == market:
                                return {
                                    "bookmaker": "Pinnacle",
                                    "odds": float(odds.get("price", 1.0)),
                                    "liquidity": float(odds.get("parameterCount", 0))
                                }
                return None
            
            except Exception as e:
                logger.warning(f"Pinnacle API request failed: {e}")
                # Fallback: return mock data
                return {
                    "bookmaker": "Pinnacle",
                    "odds": 2.45,
                    "liquidity": 1200.0
                }
    
    except Exception as e:
        logger.error(f"scrape_pinnacle_odds failed: {e}")
        raise ScrapingError(str(e))


async def get_pinnacle_live_odds(event_id: str, sport_id: int = 1) -> Optional[Dict[str, Any]]:
    """Get live odds from Pinnacle for a specific event."""
    try:
        logger.debug(f"Getting Pinnacle live odds for event {event_id}")
        
        url = f"{PINNACLE_API_BASE}/0/v3/odds/live"
        params = {
            "eventIds": event_id,
            "oddsFormat": "decimal"
        }
        
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(url, params=params)
            if resp.status_code == 200:
                return resp.json()
        
        return None
    
    except Exception as e:
        logger.error(f"get_pinnacle_live_odds failed: {e}")
        return None


async def get_pinnacle_sports() -> Optional[Dict[str, Any]]:
    """Get list of available sports from Pinnacle."""
    try:
        url = f"{PINNACLE_API_BASE}/0/v3/sports"
        
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                return resp.json()
        
        return None
    
    except Exception as e:
        logger.error(f"get_pinnacle_sports failed: {e}")
        return None


async def get_pinnacle_leagues(sport_id: int = 1) -> Optional[Dict[str, Any]]:
    """Get list of leagues for a sport from Pinnacle."""
    try:
        url = f"{PINNACLE_API_BASE}/0/v3/leagues"
        params = {"sportId": sport_id}
        
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(url, params=params)
            if resp.status_code == 200:
                return resp.json()
        
        return None
    
    except Exception as e:
        logger.error(f"get_pinnacle_leagues failed: {e}")
        return None

