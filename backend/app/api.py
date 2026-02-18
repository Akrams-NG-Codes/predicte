from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from backend.app.schemas import MatchOut, OpportunityOut, PredictionOut, TeamOut, LeagueOut, AlertOut, BetOut
from backend.app import models
from backend.app.db import get_db
from backend.app.services import value_detection, prediction as pred_service
from loguru import logger

router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


# ========================
# Leagues CRUD
# ========================
@router.post("/leagues", response_model=LeagueOut)
async def create_league(name: str, country: Optional[str] = None, tier: int = 1, db: Session = Depends(get_db)):
    league = models.League(name=name, country=country, tier=tier, active=True)
    db.add(league)
    db.commit()
    db.refresh(league)
    return league


@router.get("/leagues", response_model=List[LeagueOut])
async def list_leagues(active: Optional[bool] = True, db: Session = Depends(get_db)):
    query = db.query(models.League)
    if active is not None:
        query = query.filter(models.League.active == active)
    return query.all()


@router.get("/leagues/{league_id}", response_model=LeagueOut)
async def get_league(league_id: int, db: Session = Depends(get_db)):
    league = db.query(models.League).filter(models.League.id == league_id).first()
    if not league:
        raise HTTPException(status_code=404, detail="League not found")
    return league


# ========================
# Teams CRUD
# ========================
@router.post("/teams", response_model=TeamOut)
async def create_team(name: str, league_id: Optional[int] = None, elo_rating: float = 1500.0, db: Session = Depends(get_db)):
    team = models.Team(name=name, league_id=league_id, elo_rating=elo_rating)
    db.add(team)
    db.commit()
    db.refresh(team)
    return team


@router.get("/teams", response_model=List[TeamOut])
async def list_teams(league_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(models.Team)
    if league_id:
        query = query.filter(models.Team.league_id == league_id)
    return query.all()


@router.get("/teams/{team_id}", response_model=TeamOut)
async def get_team(team_id: int, db: Session = Depends(get_db)):
    team = db.query(models.Team).filter(models.Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team


@router.put("/teams/{team_id}", response_model=TeamOut)
async def update_team(team_id: int, elo_rating: Optional[float] = None, home_attack_xg: Optional[float] = None, 
                      home_defense_xg: Optional[float] = None, away_attack_xg: Optional[float] = None, 
                      away_defense_xg: Optional[float] = None, db: Session = Depends(get_db)):
    team = db.query(models.Team).filter(models.Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    if elo_rating is not None:
        team.elo_rating = elo_rating
    if home_attack_xg is not None:
        team.home_attack_xg = home_attack_xg
    if home_defense_xg is not None:
        team.home_defense_xg = home_defense_xg
    if away_attack_xg is not None:
        team.away_attack_xg = away_attack_xg
    if away_defense_xg is not None:
        team.away_defense_xg = away_defense_xg
    team.last_updated = datetime.utcnow()
    db.commit()
    db.refresh(team)
    return team


# ========================
# Matches CRUD
# ========================
@router.post("/matches", response_model=MatchOut)
async def create_match(home_team_id: int, away_team_id: int, league_id: Optional[int] = None, 
                       match_time: datetime = None, db: Session = Depends(get_db)):
    if not match_time:
        match_time = datetime.utcnow()
    match = models.Match(home_team_id=home_team_id, away_team_id=away_team_id, league_id=league_id, 
                        match_time=match_time, status=models.MatchStatus.SCHEDULED)
    db.add(match)
    db.commit()
    db.refresh(match)
    return match


@router.get("/matches/upcoming", response_model=List[MatchOut])
async def get_upcoming_matches(days: int = 7, db: Session = Depends(get_db)):
    now = datetime.utcnow()
    future = now + timedelta(days=days)
    matches = db.query(models.Match).filter(
        models.Match.status == models.MatchStatus.SCHEDULED,
        models.Match.match_time >= now,
        models.Match.match_time <= future
    ).order_by(models.Match.match_time).all()
    return matches


@router.get("/matches/live", response_model=List[MatchOut])
async def get_live_matches(db: Session = Depends(get_db)):
    return db.query(models.Match).filter(models.Match.status == models.MatchStatus.LIVE).all()


@router.get("/matches/{match_id}", response_model=MatchOut)
async def get_match(match_id: int, db: Session = Depends(get_db)):
    match = db.query(models.Match).filter(models.Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    return match


@router.put("/matches/{match_id}", response_model=MatchOut)
async def update_match(match_id: int, status: Optional[str] = None, home_score: Optional[int] = None,
                       away_score: Optional[int] = None, home_xg: Optional[float] = None,
                       away_xg: Optional[float] = None, db: Session = Depends(get_db)):
    match = db.query(models.Match).filter(models.Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    if status:
        match.status = models.MatchStatus(status)
    if home_score is not None:
        match.home_score = home_score
    if away_score is not None:
        match.away_score = away_score
    if home_xg is not None:
        match.home_xg = home_xg
    if away_xg is not None:
        match.away_xg = away_xg
    db.commit()
    db.refresh(match)
    return match


# ========================
# Predictions
# ========================
@router.post("/predictions", response_model=PredictionOut)
async def create_prediction(match_id: int, model_version: str, home_prob: float, draw_prob: float, 
                           away_prob: float, confidence: float = 0.5, db: Session = Depends(get_db)):
    match = db.query(models.Match).filter(models.Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    
    prediction = models.Prediction(
        match_id=match_id, model_version=model_version, home_prob=home_prob, 
        draw_prob=draw_prob, away_prob=away_prob, confidence=confidence
    )
    db.add(prediction)
    db.commit()
    db.refresh(prediction)
    return prediction


@router.get("/predictions/match/{match_id}", response_model=List[PredictionOut])
async def get_match_predictions(match_id: int, db: Session = Depends(get_db)):
    return db.query(models.Prediction).filter(models.Prediction.match_id == match_id).all()


@router.get("/predictions/{prediction_id}", response_model=PredictionOut)
async def get_prediction(prediction_id: int, db: Session = Depends(get_db)):
    prediction = db.query(models.Prediction).filter(models.Prediction.id == prediction_id).first()
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    return prediction


# ========================
# Odds
# ========================
@router.post("/odds", response_model=dict)
async def record_odds(match_id: int, bookmaker: str, market: str, selection: str, 
                      odds: float, liquidity: float = 0.0, db: Session = Depends(get_db)):
    match = db.query(models.Match).filter(models.Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    
    implied_prob = (1.0 / odds) if odds > 0 else 0
    odd = models.Odds(match_id=match_id, bookmaker=bookmaker, market=market, selection=selection, 
                      odds=odds, implied_prob=implied_prob, liquidity=liquidity)
    db.add(odd)
    db.commit()
    db.refresh(odd)
    return {"id": odd.id, "market": odd.market, "selection": odd.selection, "odds": odd.odds}


@router.get("/odds/match/{match_id}")
async def get_match_odds(match_id: int, db: Session = Depends(get_db)):
    odds_list = db.query(models.Odds).filter(models.Odds.match_id == match_id).all()
    return [{"id": o.id, "bookmaker": o.bookmaker, "market": o.market, "selection": o.selection, "odds": o.odds} for o in odds_list]


# ========================
# Opportunities (Value Bets)
# ========================
@router.get("/opportunities/live", response_model=List[OpportunityOut])
async def get_live_opportunities(min_edge: float = 0.05, db: Session = Depends(get_db)):
    alerts = db.query(models.Alert).filter(
        models.Alert.status == models.AlertStatus.PENDING,
        models.Alert.edge >= min_edge
    ).order_by(models.Alert.sent_at.desc()).all()
    return alerts


@router.get("/opportunities/{opportunity_id}", response_model=OpportunityOut)
async def get_opportunity(opportunity_id: int, db: Session = Depends(get_db)):
    alert = db.query(models.Alert).filter(models.Alert.id == opportunity_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return alert


@router.post("/opportunities/{opportunity_id}/dismiss")
async def dismiss_opportunity(opportunity_id: int, db: Session = Depends(get_db)):
    alert = db.query(models.Alert).filter(models.Alert.id == opportunity_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    alert.status = models.AlertStatus.DISMISSED
    alert.dismissed_at = datetime.utcnow()
    db.commit()
    return {"status": "dismissed"}


@router.post("/opportunities/{opportunity_id}/place_bet")
async def place_bet_from_opportunity(opportunity_id: int, placed_odds: float, stake: float, 
                                    bookmaker: str, db: Session = Depends(get_db)):
    alert = db.query(models.Alert).filter(models.Alert.id == opportunity_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    alert.status = models.AlertStatus.PLACED
    bet = models.Bet(alert_id=opportunity_id, placed_odds=placed_odds, stake=stake, bookmaker=bookmaker)
    db.add(bet)
    db.commit()
    db.refresh(bet)
    return {"id": bet.id, "status": "placed", "stake": bet.stake, "odds": bet.placed_odds}


# ========================
# Bets
# ========================
@router.get("/bets", response_model=List[BetOut])
async def list_bets(settled: Optional[bool] = None, db: Session = Depends(get_db)):
    query = db.query(models.Bet)
    if settled is not None:
        if settled:
            query = query.filter(models.Bet.settled_at != None)
        else:
            query = query.filter(models.Bet.settled_at == None)
    return query.order_by(models.Bet.id.desc()).all()


@router.get("/bets/{bet_id}", response_model=BetOut)
async def get_bet(bet_id: int, db: Session = Depends(get_db)):
    bet = db.query(models.Bet).filter(models.Bet.id == bet_id).first()
    if not bet:
        raise HTTPException(status_code=404, detail="Bet not found")
    return bet


@router.put("/bets/{bet_id}")
async def settle_bet(bet_id: int, outcome: str, profit_loss: float, db: Session = Depends(get_db)):
    bet = db.query(models.Bet).filter(models.Bet.id == bet_id).first()
    if not bet:
        raise HTTPException(status_code=404, detail="Bet not found")
    bet.outcome = outcome
    bet.profit_loss = profit_loss
    bet.settled_at = datetime.utcnow()
    db.commit()
    db.refresh(bet)
    return {"id": bet.id, "outcome": bet.outcome, "profit_loss": bet.profit_loss}


# ========================
# Analytics & Reports
# ========================
@router.get("/analytics/roi")
async def get_roi_stats(days: int = 30, db: Session = Depends(get_db)):
    cutoff = datetime.utcnow() - timedelta(days=days)
    bets = db.query(models.Bet).filter(models.Bet.settled_at >= cutoff).all()
    
    total_staked = sum(b.stake for b in bets if b.stake)
    total_pl = sum(b.profit_loss for b in bets if b.profit_loss is not None)
    settlement_count = len([b for b in bets if b.outcome])
    
    roi = (total_pl / total_staked * 100) if total_staked > 0 else 0
    
    return {
        "period_days": days,
        "total_bets": len(bets),
        "settled_bets": settlement_count,
        "total_staked": round(total_staked, 2),
        "total_profit_loss": round(total_pl, 2),
        "roi_percent": round(roi, 2),
        "avg_stake": round(total_staked / len(bets), 2) if bets else 0
    }


@router.get("/analytics/model-performance")
async def get_model_performance(model_version: str, days: int = 30, db: Session = Depends(get_db)):
    cutoff = datetime.utcnow() - timedelta(days=days)
    perf_records = db.query(models.ModelPerformance).filter(
        models.ModelPerformance.model_version == model_version,
        models.ModelPerformance.created_at >= cutoff
    ).all()
    
    if not perf_records:
        raise HTTPException(status_code=404, detail="No performance data found")
    
    avg_brier = sum(p.brier_score for p in perf_records if p.brier_score) / len([p for p in perf_records if p.brier_score]) if perf_records else 0
    avg_log_loss = sum(p.log_loss for p in perf_records if p.log_loss) / len([p for p in perf_records if p.log_loss]) if perf_records else 0
    
    return {
        "model_version": model_version,
        "sample_count": len(perf_records),
        "period_days": days,
        "avg_brier_score": round(avg_brier, 4),
        "avg_log_loss": round(avg_log_loss, 4)
    }


@router.get("/analytics/league-stats")
async def get_league_stats(league_id: int, db: Session = Depends(get_db)):
    teams = db.query(models.Team).filter(models.Team.league_id == league_id).all()
    matches = db.query(models.Match).filter(models.Match.league_id == league_id).all()
    
    if not teams:
        raise HTTPException(status_code=404, detail="League not found")
    
    return {
        "league_id": league_id,
        "team_count": len(teams),
        "match_count": len(matches),
        "avg_elo": round(sum(t.elo_rating for t in teams) / len(teams), 2) if teams else 0,
        "top_team": max(teams, key=lambda t: t.elo_rating).name if teams else None
    }

