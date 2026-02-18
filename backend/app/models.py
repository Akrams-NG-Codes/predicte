from __future__ import annotations
from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float, Boolean, JSON, Enum
from sqlalchemy.orm import relationship
from backend.app.db import Base
import enum


class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    role = Column(Enum(UserRole), default=UserRole.USER)
    bankroll = Column(Float, default=5000.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class MatchStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    LIVE = "live"
    FINISHED = "finished"

class League(Base):
    __tablename__ = "leagues"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    country = Column(String, nullable=True)
    tier = Column(Integer, default=1)
    active = Column(Boolean, default=True)

class Team(Base):
    __tablename__ = "teams"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    league_id = Column(Integer, ForeignKey("leagues.id"), nullable=True)
    elo_rating = Column(Float, default=1500)
    home_attack_xg = Column(Float, default=0.0)
    home_defense_xg = Column(Float, default=0.0)
    away_attack_xg = Column(Float, default=0.0)
    away_defense_xg = Column(Float, default=0.0)
    last_updated = Column(DateTime, default=datetime.utcnow)

class Match(Base):
    __tablename__ = "matches"
    id = Column(Integer, primary_key=True)
    home_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    away_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    league_id = Column(Integer, ForeignKey("leagues.id"), nullable=True)
    match_time = Column(DateTime, nullable=False)
    status = Column(Enum(MatchStatus), default=MatchStatus.SCHEDULED)
    home_score = Column(Integer, default=0)
    away_score = Column(Integer, default=0)
    home_xg = Column(Float, nullable=True)
    away_xg = Column(Float, nullable=True)
    weather = Column(String, nullable=True)
    attendance = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Odds(Base):
    __tablename__ = "odds"
    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    bookmaker = Column(String, nullable=False)
    market = Column(String, nullable=False)
    selection = Column(String, nullable=False)
    odds = Column(Float, nullable=False)
    implied_prob = Column(Float, nullable=True)
    liquidity = Column(Float, nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow)

class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    model_version = Column(String, nullable=False)
    home_prob = Column(Float, nullable=False)
    draw_prob = Column(Float, nullable=False)
    away_prob = Column(Float, nullable=False)
    over_2_5_prob = Column(Float, nullable=True)
    under_2_5_prob = Column(Float, nullable=True)
    btts_yes_prob = Column(Float, nullable=True)
    btts_no_prob = Column(Float, nullable=True)
    confidence = Column(Float, nullable=True)
    features_json = Column(JSON, nullable=True)
    calculated_at = Column(DateTime, default=datetime.utcnow)

class AlertStatus(str, enum.Enum):
    PENDING = "pending"
    DISMISSED = "dismissed"
    PLACED = "placed"

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    market = Column(String, nullable=False)
    selection = Column(String, nullable=False)
    detected_odds = Column(Float, nullable=False)
    true_prob = Column(Float, nullable=False)
    edge = Column(Float, nullable=False)
    recommended_stake = Column(Float, nullable=True)
    confidence = Column(Float, nullable=True)
    status = Column(Enum(AlertStatus), default=AlertStatus.PENDING)
    sent_at = Column(DateTime, default=datetime.utcnow)
    dismissed_at = Column(DateTime, nullable=True)

class Bet(Base):
    __tablename__ = "bets"
    id = Column(Integer, primary_key=True)
    alert_id = Column(Integer, ForeignKey("alerts.id"), nullable=True)
    placed_odds = Column(Float, nullable=False)
    stake = Column(Float, nullable=False)
    bookmaker = Column(String, nullable=False)
    outcome = Column(String, nullable=True)
    profit_loss = Column(Float, nullable=True)
    settled_at = Column(DateTime, nullable=True)
    notes = Column(String, nullable=True)

class ModelPerformance(Base):
    __tablename__ = "model_performance"
    id = Column(Integer, primary_key=True)
    model_version = Column(String, nullable=False)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    prediction_type = Column(String, nullable=False)
    predicted_prob = Column(Float, nullable=False)
    actual_result = Column(Integer, nullable=False)
    brier_score = Column(Float, nullable=True)
    log_loss = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class ModelWeights(Base):
    __tablename__ = "model_weights"
    id = Column(Integer, primary_key=True)
    version = Column(String, nullable=False)
    poisson_weight = Column(Float, default=0.3)
    elo_weight = Column(Float, default=0.2)
    xgboost_weight = Column(Float, default=0.5)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class DataSourceLog(Base):
    __tablename__ = "data_source_logs"
    id = Column(Integer, primary_key=True)
    source_name = Column(String, nullable=False)
    endpoint = Column(String, nullable=True)
    status = Column(String, nullable=False)
    records_fetched = Column(Integer, nullable=True)
    error_message = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
