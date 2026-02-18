from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from backend.app.services.prediction import ensemble_predict
from backend.app.services.kelly import recommend_stake
from backend.app import models
from datetime import datetime
from loguru import logger


async def get_best_odds(db: Session, match_id: int, market: str, selection: str) -> Optional[Dict[str, Any]]:
    """Fetch best odds for a selection from the odds table."""
    odds_list = db.query(models.Odds).filter(
        models.Odds.match_id == match_id,
        models.Odds.market == market,
        models.Odds.selection == selection
    ).all()
    
    if not odds_list:
        logger.warning(f"No odds found for match {match_id}, {market}, {selection}")
        return None
    
    # Get best (highest) odds
    best_odd = max(odds_list, key=lambda o: o.odds)
    return {
        "bookmaker": "Unknown",
        "odds": best_odd.odds,
        "liquidity": best_odd.liquidity or 0.0,
        "id": best_odd.id
    }


async def detect_value(db: Session, match: models.Match, market: str, selection: str, 
                       features: Dict[str, Any], bankroll: float = 5000.0) -> Optional[Dict[str, Any]]:
    """
    Detect value betting opportunity from ensemble prediction vs market odds.
    Returns an Alert dict if value is detected, None otherwise.
    """
    try:
        # Calculate true probability
        result = ensemble_predict(features)
        probs = result["probs"]
        confidence = result.get("confidence", 0.0)
        
        # Map selection to probability
        if selection.lower() in ["home", "home_win", "1"]:
            true_prob = probs["home"]
        elif selection.lower() in ["draw", "x"]:
            true_prob = probs["draw"]
        else:
            true_prob = probs["away"]

        # Get best available odds
        best = await get_best_odds(db, match.id, market, selection)
        if not best:
            logger.debug(f"No odds available for {match.id} {market} {selection}")
            return None
        
        odds = best["odds"]
        implied_prob = (1.0 / odds) * 0.95  # remove 5% margin
        edge = true_prob - implied_prob

        # Filter: only alert on significant edges with reasonable probabilities
        if edge < 0.05 or true_prob < 0.15 or true_prob > 0.85:
            logger.debug(f"Edge too small or probability outside bounds: edge={edge}, true_prob={true_prob}")
            return None

        stake = recommend_stake(bankroll, edge, odds, confidence)

        alert = {
            "match_id": match.id,
            "market": market,
            "selection": selection,
            "detected_odds": odds,
            "implied_prob": implied_prob,
            "true_prob": true_prob,
            "edge": edge,
            "confidence": confidence,
            "liquidity": best.get("liquidity", 0.0),
            "recommended_stake": stake,
            "bookmaker": best.get("bookmaker"),
        }

        logger.info(f"Value detected: {alert}")
        return alert
    
    except Exception as e:
        logger.exception(f"Value detection failed: {e}")
        return None


async def scan_for_opportunities(db: Session, bankroll: float = 5000.0) -> list[Dict[str, Any]]:
    """
    Scan all upcoming/live matches for value opportunities.
    Returns list of alerts ready to be stored.
    """
    alerts = []
    
    # Get all live and upcoming matches
    matches = db.query(models.Match).filter(
        models.Match.status.in_([models.MatchStatus.LIVE, models.MatchStatus.SCHEDULED])
    ).all()
    
    for match in matches:
        # Build feature dict from match data
        home_team = db.query(models.Team).filter(models.Team.id == match.home_team_id).first()
        away_team = db.query(models.Team).filter(models.Team.id == match.away_team_id).first()
        
        if not home_team or not away_team:
            continue
        
        features = {
            "home_xg": match.home_xg or home_team.home_attack_xg,
            "away_xg": match.away_xg or away_team.away_attack_xg,
            "home_elo": home_team.elo_rating,
            "away_elo": away_team.elo_rating,
            "home_xg_last5": home_team.home_attack_xg,
            "away_xg_last5": away_team.away_attack_xg,
        }
        
        # Check 1X2 market
        for selection in ["home", "draw", "away"]:
            alert_data = await detect_value(db, match, "1X2", selection, features, bankroll)
            if alert_data:
                alerts.append(alert_data)
        
        # Check Over/Under 2.5
        alert_data = await detect_value(db, match, "Over/Under", "over_2_5", features, bankroll)
        if alert_data:
            alerts.append(alert_data)
    
    return alerts

