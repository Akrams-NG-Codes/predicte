from typing import Tuple, Dict
import math
import numpy as np
from loguru import logger

def poisson_prob_matrix(home_xg: float, away_xg: float, max_goals: int = 6) -> Dict[Tuple[int,int], float]:
    """Return a probability matrix for scores 0..max_goals x 0..max_goals using Poisson."""
    mat = {}
    for i in range(0, max_goals+1):
        for j in range(0, max_goals+1):
            p_i = math.exp(-home_xg) * (home_xg**i) / math.factorial(i)
            p_j = math.exp(-away_xg) * (away_xg**j) / math.factorial(j)
            mat[(i,j)] = p_i * p_j
    return mat


def poisson_1x2_over_btts(home_xg: float, away_xg: float) -> Dict[str, float]:
    mat = poisson_prob_matrix(home_xg, away_xg, max_goals=6)
    home_prob = 0.0
    draw_prob = 0.0
    away_prob = 0.0
    over25_prob = 0.0
    btts_yes = 0.0
    for (i,j), p in mat.items():
        if i>j:
            home_prob += p
        elif i==j:
            draw_prob += p
        else:
            away_prob += p
        if i + j > 2:
            over25_prob += p
        if i>0 and j>0:
            btts_yes += p
    return {
        "home": home_prob,
        "draw": draw_prob,
        "away": away_prob,
        "over25": over25_prob,
        "btts_yes": btts_yes,
    }

# Simple Elo implementation

def expected_home_prob(home_elo: float, away_elo: float, home_adv: float = 65.0) -> float:
    exp = 1 / (1 + 10 ** ((away_elo - home_elo - home_adv) / 400))
    return exp


def update_elo(home_elo: float, away_elo: float, home_goals: int, away_goals: int, k: float = 30.0, home_adv: float = 65.0) -> Tuple[float,float]:
    e_home = expected_home_prob(home_elo, away_elo, home_adv)
    # result: 1 win, 0 draw, -1 loss simplified to 1/0/ -1
    if home_goals > away_goals:
        score = 1.0
    elif home_goals == away_goals:
        score = 0.5
    else:
        score = 0.0
    new_home = home_elo + k * (score - e_home)
    new_away = away_elo + k * ((1 - score) - (1 - e_home))
    return new_home, new_away

# XGBoost model placeholder - real training and prediction pipeline lives in /models

def xgboost_predict_proba(features: Dict) -> Dict[str, float]:
    # Placeholder: in production load trained model from models/ and run predict_proba
    # For now provide a naive split based on feature signals
    home_bias = features.get("home_xg_last5", 0.9)
    away_bias = features.get("away_xg_last5", 0.6)
    total = home_bias + away_bias + 1e-6
    home = home_bias / total
    away = away_bias / total
    draw = max(0.0, 1.0 - home - away)
    # normalize
    s = home + away + draw
    return {"home": home / s, "draw": draw / s, "away": away / s}


def ensemble_predict(features: Dict) -> Dict[str, float]:
    # Compose Poisson, Elo, XGBoost using placeholder weights
    try:
        poisson = poisson_1x2_over_btts(features.get("home_xg", 1.1), features.get("away_xg", 0.9))
        elo_home = expected_home_prob(features.get("home_elo", 1500), features.get("away_elo", 1500))
        elo = {"home": elo_home, "draw": 1 - elo_home - 0.05, "away": 1 - elo_home}
        xgb = xgboost_predict_proba(features)
        weights = {"xgboost": 0.5, "poisson": 0.3, "elo": 0.2}
        home = weights["xgboost"] * xgb["home"] + weights["poisson"] * poisson["home"] + weights["elo"] * elo["home"]
        draw = weights["xgboost"] * xgb["draw"] + weights["poisson"] * poisson["draw"] + weights["elo"] * elo["draw"]
        away = weights["xgboost"] * xgb["away"] + weights["poisson"] * poisson["away"] + weights["elo"] * elo["away"]
        probs = {"home": home, "draw": draw, "away": away}
        arr = np.array([home, draw, away])
        confidence = 1.0 - float(np.std(arr))
        return {"probs": probs, "confidence": confidence}
    except Exception as e:
        logger.exception("Ensemble prediction failed: %s", e)
        # fallback
        return {"probs": {"home": 0.45, "draw": 0.25, "away": 0.30}, "confidence": 0.2}
