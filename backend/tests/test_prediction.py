"""
Test suite for prediction service.
"""
import asyncio
import pytest
from backend.app.services.prediction import (
    poisson_prob_matrix, poisson_1x2_over_btts, 
    expected_home_prob, update_elo, ensemble_predict
)


class TestPoissonModel:
    """Test Poisson probability calculations."""
    
    def test_poisson_matrix_shape(self):
        """Test that Poisson matrix has correct dimensions."""
        mat = poisson_prob_matrix(1.2, 0.9, max_goals=6)
        assert len(mat) == 49  # 7x7
        
    def test_poisson_probs_sum_to_one(self):
        """Test that probabilities sum to 1."""
        mat = poisson_prob_matrix(1.5, 1.0, max_goals=5)
        total = sum(mat.values())
        assert abs(total - 1.0) < 0.001
    
    def test_poisson_1x2_over_btts(self):
        """Test 1X2 and Over/Under calculations."""
        result = poisson_1x2_over_btts(1.2, 0.8)
        
        assert "home" in result
        assert "draw" in result
        assert "away" in result
        assert "over25" in result
        assert "btts_yes" in result
        
        # Probabilities should sum to 1
        total = result["home"] + result["draw"] + result["away"]
        assert abs(total - 1.0) < 0.001


class TestEloRating:
    """Test Elo rating calculations."""
    
    def test_expected_home_prob(self):
        """Test home probability calculation."""
        # Equal teams
        prob = expected_home_prob(1500, 1500)
        assert 0.4 < prob < 0.6  # Home advantage
        
        # Stronger home team
        prob_strong = expected_home_prob(1600, 1500)
        assert prob_strong > prob
        
        # Weaker home team
        prob_weak = expected_home_prob(1400, 1500)
        assert prob_weak < prob
    
    def test_elo_update(self):
        """Test Elo rating updates."""
        home_elo, away_elo = 1500, 1500
        
        # Home win
        new_home, new_away = update_elo(home_elo, away_elo, 2, 0)
        assert new_home > home_elo
        assert new_away < away_elo
        
        # Draw
        new_home_d, new_away_d = update_elo(home_elo, away_elo, 1, 1)
        assert abs(new_home_d - home_elo) < abs(new_home - home_elo)
        
        # Away win
        new_home_l, new_away_l = update_elo(home_elo, away_elo, 0, 1)
        assert new_home_l < home_elo
        assert new_away_l > away_elo


class TestEnsemblePredict:
    """Test ensemble prediction."""
    
    def test_ensemble_returns_valid_probs(self):
        """Test that ensemble returns valid probabilities."""
        features = {
            "home_xg": 1.5,
            "away_xg": 0.8,
            "home_elo": 1600,
            "away_elo": 1400,
            "home_xg_last5": 1.4,
            "away_xg_last5": 0.9,
        }
        
        result = ensemble_predict(features)
        
        assert "probs" in result
        assert "confidence" in result
        
        probs = result["probs"]
        assert "home" in probs
        assert "draw" in probs
        assert "away" in probs
        
        # Probabilities should sum to 1
        total = sum(probs.values())
        assert abs(total - 1.0) < 0.001
        
        # Each probability should be between 0 and 1
        assert all(0 <= p <= 1 for p in probs.values())
        
        # Confidence should be between 0 and 1
        assert 0 <= result["confidence"] <= 1


class TestValueDetection:
    """Test value detection logic."""
    
    def test_kelly_fraction(self):
        """Test Kelly criterion calculations."""
        from backend.app.services.kelly import recommend_stake
        
        # Edge 6%, odds 2.5, bankroll 5000
        stake = recommend_stake(5000, 0.06, 2.5, 0.8)
        assert stake > 0
        assert stake <= 5000 * 0.05  # Max 5% of bankroll
        
        # Zero edge should give minimum stake
        stake_zero = recommend_stake(5000, 0.0, 2.5, 0.5)
        assert stake_zero >= 1.0
        
        # Low confidence should reduce stake
        stake_low_conf = recommend_stake(5000, 0.06, 2.5, 0.1)
        assert stake_low_conf < stake
