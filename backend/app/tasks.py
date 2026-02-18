from celery import Celery
import os
from loguru import logger
from datetime import datetime, timedelta
from backend.app.db import SessionLocal
from backend.app import models
from backend.app.services import value_detection, api_football
from backend.app.services.prediction import ensemble_predict, update_elo
import asyncio

CELERY_BROKER = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0")
CELERY_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/1")

celery_app = Celery("predict_tasks", broker=CELERY_BROKER, backend=CELERY_BACKEND)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)


@celery_app.task(bind=True, max_retries=3)
def fetch_fixtures_task(self):
    """Fetch upcoming fixtures from API-Football and store in DB."""
    db = SessionLocal()
    try:
        logger.info("fetch_fixtures_task started")
        
        # Get all active leagues
        leagues = db.query(models.League).filter(models.League.active == True).all()
        
        for league in leagues:
            try:
                # Fetch fixtures for this league
                result = asyncio.run(api_football.fetch_fixtures(league_id=league.id, season=2025))
                
                if result and "response" in result:
                    fixtures = result["response"]
                    for fixture in fixtures[:10]:  # Process up to 10 fixtures per league
                        try:
                            # Parse fixture data
                            fixture_id = fixture.get("fixture", {}).get("id")
                            home_team_name = fixture.get("teams", {}).get("home", {}).get("name")
                            away_team_name = fixture.get("teams", {}).get("away", {}).get("name")
                            match_time_str = fixture.get("fixture", {}).get("date")
                            
                            if not all([fixture_id, home_team_name, away_team_name, match_time_str]):
                                continue
                            
                            # Parse datetime
                            match_time = datetime.fromisoformat(match_time_str.replace("Z", "+00:00"))
                            
                            # Get or create teams
                            home_team = db.query(models.Team).filter(models.Team.name == home_team_name).first()
                            if not home_team:
                                home_team = models.Team(name=home_team_name, league_id=league.id)
                                db.add(home_team)
                            
                            away_team = db.query(models.Team).filter(models.Team.name == away_team_name).first()
                            if not away_team:
                                away_team = models.Team(name=away_team_name, league_id=league.id)
                                db.add(away_team)
                            
                            db.flush()
                            
                            # Check if match already exists
                            existing = db.query(models.Match).filter(
                                models.Match.home_team_id == home_team.id,
                                models.Match.away_team_id == away_team.id,
                                models.Match.match_time == match_time
                            ).first()
                            
                            if not existing:
                                match = models.Match(
                                    home_team_id=home_team.id,
                                    away_team_id=away_team.id,
                                    league_id=league.id,
                                    match_time=match_time,
                                    status=models.MatchStatus.SCHEDULED
                                )
                                db.add(match)
                                logger.info(f"Created match: {home_team_name} vs {away_team_name}")
                        
                        except Exception as e:
                            logger.error(f"Error processing fixture: {e}")
                            continue
                    
                    db.commit()
                
            except Exception as e:
                logger.error(f"Error fetching fixtures for league {league.id}: {e}")
                continue
        
        logger.info("fetch_fixtures_task completed successfully")
        return {"status": "success", "message": "Fixtures fetched"}
    
    except Exception as e:
        logger.error(f"fetch_fixtures_task failed: {e}")
        db.rollback()
        raise self.retry(exc=e, countdown=60)
    
    finally:
        db.close()


@celery_app.task(bind=True)
def calculate_predictions_task(self, match_id: int):
    """Calculate predictions for a match using ensemble model."""
    db = SessionLocal()
    try:
        logger.info(f"calculate_predictions_task for match {match_id}")
        
        match = db.query(models.Match).filter(models.Match.id == match_id).first()
        if not match:
            logger.warning(f"Match {match_id} not found")
            return {"status": "error", "message": "Match not found"}
        
        home_team = db.query(models.Team).filter(models.Team.id == match.home_team_id).first()
        away_team = db.query(models.Team).filter(models.Team.id == match.away_team_id).first()
        
        if not home_team or not away_team:
            return {"status": "error", "message": "Teams not found"}
        
        # Build features from team stats
        features = {
            "home_xg": match.home_xg or home_team.home_attack_xg or 1.2,
            "away_xg": match.away_xg or away_team.away_attack_xg or 0.9,
            "home_elo": home_team.elo_rating,
            "away_elo": away_team.elo_rating,
            "home_xg_last5": home_team.home_attack_xg or 1.1,
            "away_xg_last5": away_team.away_attack_xg or 0.9,
            "home_defense_xg": home_team.home_defense_xg or 0.8,
            "away_defense_xg": away_team.away_defense_xg or 1.0,
        }
        
        # Get ensemble prediction
        result = ensemble_predict(features)
        probs = result["probs"]
        confidence = result.get("confidence", 0.5)
        
        # Check if prediction already exists for this match
        existing = db.query(models.Prediction).filter(
            models.Prediction.match_id == match_id,
            models.Prediction.model_version == "ensemble_v1"
        ).first()
        
        if existing:
            # Update existing prediction
            existing.home_prob = probs["home"]
            existing.draw_prob = probs["draw"]
            existing.away_prob = probs["away"]
            existing.confidence = confidence
            existing.features_json = features
            existing.calculated_at = datetime.utcnow()
        else:
            # Create new prediction
            prediction = models.Prediction(
                match_id=match_id,
                model_version="ensemble_v1",
                home_prob=probs["home"],
                draw_prob=probs["draw"],
                away_prob=probs["away"],
                confidence=confidence,
                features_json=features
            )
            db.add(prediction)
        
        db.commit()
        logger.info(f"Prediction calculated for match {match_id}: {probs}")
        return {"status": "success", "prediction": probs}
    
    except Exception as e:
        logger.error(f"calculate_predictions_task failed: {e}")
        db.rollback()
        raise
    
    finally:
        db.close()


@celery_app.task(bind=True)
def detect_value_opportunities_task(self):
    """Scan all matches for value betting opportunities and create alerts."""
    db = SessionLocal()
    try:
        logger.info("detect_value_opportunities_task started")
        
        # Get matches that need scanning (upcoming and live)
        matches = db.query(models.Match).filter(
            models.Match.status.in_([models.MatchStatus.SCHEDULED, models.MatchStatus.LIVE]),
            models.Match.match_time >= datetime.utcnow() - timedelta(hours=2),
            models.Match.match_time <= datetime.utcnow() + timedelta(days=7)
        ).all()
        
        opportunities_created = 0
        
        for match in matches:
            try:
                # Build features
                home_team = db.query(models.Team).filter(models.Team.id == match.home_team_id).first()
                away_team = db.query(models.Team).filter(models.Team.id == match.away_team_id).first()
                
                if not home_team or not away_team:
                    continue
                
                features = {
                    "home_xg": match.home_xg or home_team.home_attack_xg or 1.2,
                    "away_xg": match.away_xg or away_team.away_attack_xg or 0.9,
                    "home_elo": home_team.elo_rating,
                    "away_elo": away_team.elo_rating,
                    "home_xg_last5": home_team.home_attack_xg,
                    "away_xg_last5": away_team.away_attack_xg,
                }
                
                # Scan 1X2 market
                for selection in ["home", "draw", "away"]:
                    try:
                        alert_data = asyncio.run(
                            value_detection.detect_value(db, match, "1X2", selection, features, bankroll=5000.0)
                        )
                        
                        if alert_data:
                            # Check if similar alert already exists
                            existing = db.query(models.Alert).filter(
                                models.Alert.match_id == match.id,
                                models.Alert.market == "1X2",
                                models.Alert.selection == selection,
                                models.Alert.status == models.AlertStatus.PENDING
                            ).first()
                            
                            if not existing:
                                alert = models.Alert(
                                    match_id=match.id,
                                    market="1X2",
                                    selection=selection,
                                    detected_odds=alert_data["detected_odds"],
                                    true_prob=alert_data["true_prob"],
                                    edge=alert_data["edge"],
                                    recommended_stake=alert_data["recommended_stake"],
                                    confidence=alert_data["confidence"],
                                    status=models.AlertStatus.PENDING
                                )
                                db.add(alert)
                                opportunities_created += 1
                    
                    except Exception as e:
                        logger.error(f"Error detecting value for {match.id} {selection}: {e}")
                        continue
                
                db.commit()
            
            except Exception as e:
                logger.error(f"Error processing match {match.id}: {e}")
                db.rollback()
                continue
        
        logger.info(f"detect_value_opportunities_task completed: {opportunities_created} opportunities created")
        return {"status": "success", "opportunities_created": opportunities_created}
    
    except Exception as e:
        logger.error(f"detect_value_opportunities_task failed: {e}")
        db.rollback()
        raise
    
    finally:
        db.close()


@celery_app.task(bind=True)
def settle_finished_matches_task(self):
    """Update Elo ratings and model performance for finished matches."""
    db = SessionLocal()
    try:
        logger.info("settle_finished_matches_task started")
        
        # Get finished matches that haven't been processed yet
        finished_matches = db.query(models.Match).filter(
            models.Match.status == models.MatchStatus.FINISHED,
            models.Match.home_score is not None,
            models.Match.away_score is not None
        ).all()
        
        for match in finished_matches:
            try:
                home_team = db.query(models.Team).filter(models.Team.id == match.home_team_id).first()
                away_team = db.query(models.Team).filter(models.Team.id == match.away_team_id).first()
                
                if not home_team or not away_team:
                    continue
                
                # Update Elo ratings
                new_home_elo, new_away_elo = update_elo(
                    home_team.elo_rating,
                    away_team.elo_rating,
                    match.home_score,
                    match.away_score
                )
                
                home_team.elo_rating = new_home_elo
                away_team.elo_rating = new_away_elo
                
                # Get prediction for this match
                prediction = db.query(models.Prediction).filter(
                    models.Prediction.match_id == match.id
                ).first()
                
                if prediction:
                    # Calculate brier score
                    if match.home_score > match.away_score:
                        actual_result = 1
                    elif match.home_score < match.away_score:
                        actual_result = 0
                    else:
                        actual_result = 0.5
                    
                    brier = (prediction.home_prob - actual_result) ** 2
                    
                    # Log model performance
                    perf = models.ModelPerformance(
                        model_version=prediction.model_version,
                        match_id=match.id,
                        prediction_type="1X2",
                        predicted_prob=prediction.home_prob,
                        actual_result=actual_result,
                        brier_score=brier
                    )
                    db.add(perf)
                
                db.commit()
                logger.info(f"Settled match {match.id}: {home_team.name} vs {away_team.name}")
            
            except Exception as e:
                logger.error(f"Error settling match {match.id}: {e}")
                db.rollback()
                continue
        
        logger.info("settle_finished_matches_task completed")
        return {"status": "success", "matches_settled": len(finished_matches)}
    
    except Exception as e:
        logger.error(f"settle_finished_matches_task failed: {e}")
        raise
    
    finally:
        db.close()


@celery_app.task(bind=True)
def cleanup_old_data_task(self):
    """Clean up old data and logs."""
    db = SessionLocal()
    try:
        logger.info("cleanup_old_data_task started")
        
        cutoff_date = datetime.utcnow() - timedelta(days=90)
        
        # Delete old finished matches (keep 90 days)
        old_matches = db.query(models.Match).filter(
            models.Match.status == models.MatchStatus.FINISHED,
            models.Match.created_at < cutoff_date
        )
        count = old_matches.delete()
        
        # Delete old data source logs
        old_logs = db.query(models.DataSourceLog).filter(
            models.DataSourceLog.created_at < cutoff_date
        )
        log_count = old_logs.delete()
        
        db.commit()
        logger.info(f"cleanup_old_data_task completed: {count} matches, {log_count} logs deleted")
        return {"status": "success", "deleted": count + log_count}
    
    except Exception as e:
        logger.error(f"cleanup_old_data_task failed: {e}")
        db.rollback()
        raise
    
    finally:
        db.close()


# Schedule periodic tasks
from celery.schedules import crontab

celery_app.conf.beat_schedule = {
    'fetch-fixtures-every-6-hours': {
        'task': 'backend.app.tasks.fetch_fixtures_task',
        'schedule': crontab(minute=0, hour='*/6'),
    },
    'detect-value-every-hour': {
        'task': 'backend.app.tasks.detect_value_opportunities_task',
        'schedule': crontab(minute=0),
    },
    'settle-matches-every-30-min': {
        'task': 'backend.app.tasks.settle_finished_matches_task',
        'schedule': crontab(minute='*/30'),
    },
    'cleanup-daily': {
        'task': 'backend.app.tasks.cleanup_old_data_task',
        'schedule': crontab(hour=3, minute=0),
    },
}

