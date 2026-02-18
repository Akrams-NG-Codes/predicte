from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# ========================
# League Schemas
# ========================
class LeagueOut(BaseModel):
    id: int
    name: str
    country: Optional[str]
    tier: int
    active: bool

    class Config:
        orm_mode = True


# ========================
# Team Schemas
# ========================
class TeamOut(BaseModel):
    id: int
    name: str
    league_id: Optional[int]
    elo_rating: float
    home_attack_xg: float
    home_defense_xg: float
    away_attack_xg: float
    away_defense_xg: float
    last_updated: datetime

    class Config:
        orm_mode = True


# ========================
# Match Schemas
# ========================
class MatchOut(BaseModel):
    id: int
    home_team_id: int
    away_team_id: int
    league_id: Optional[int]
    match_time: datetime
    status: str
    home_score: int
    away_score: int
    home_xg: Optional[float]
    away_xg: Optional[float]
    weather: Optional[str]
    attendance: Optional[int]
    created_at: datetime

    class Config:
        orm_mode = True


# ========================
# Prediction Schemas
# ========================
class PredictionOut(BaseModel):
    id: int
    match_id: int
    model_version: str
    home_prob: float
    draw_prob: float
    away_prob: float
    over_2_5_prob: Optional[float]
    under_2_5_prob: Optional[float]
    btts_yes_prob: Optional[float]
    btts_no_prob: Optional[float]
    confidence: float
    features_json: Optional[Dict[str, Any]]
    calculated_at: datetime

    class Config:
        orm_mode = True


# ========================
# Alert & Opportunity Schemas
# ========================
class OpportunityOut(BaseModel):
    id: int
    match_id: int
    market: str
    selection: str
    detected_odds: float
    true_prob: float
    edge: float
    recommended_stake: Optional[float]
    confidence: Optional[float]
    status: str
    sent_at: datetime

    class Config:
        orm_mode = True


class AlertOut(BaseModel):
    id: int
    match_id: int
    market: str
    selection: str
    detected_odds: float
    true_prob: float
    edge: float
    recommended_stake: Optional[float]
    confidence: Optional[float]
    status: str
    sent_at: datetime
    dismissed_at: Optional[datetime]

    class Config:
        orm_mode = True


# ========================
# Bet Schemas
# ========================
class BetOut(BaseModel):
    id: int
    alert_id: Optional[int]
    placed_odds: float
    stake: float
    bookmaker: str
    outcome: Optional[str]
    profit_loss: Optional[float]
    settled_at: Optional[datetime]
    notes: Optional[str]

    class Config:
        orm_mode = True


# ========================
# Request Schemas
# ========================
class MatchCreate(BaseModel):
    home_team_id: int
    away_team_id: int
    league_id: Optional[int]
    match_time: datetime


class PredictionCreate(BaseModel):
    match_id: int
    model_version: str
    home_prob: float
    draw_prob: float
    away_prob: float
    confidence: float = 0.5
    over_2_5_prob: Optional[float] = None
    btts_yes_prob: Optional[float] = None
