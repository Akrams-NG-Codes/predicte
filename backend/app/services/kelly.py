from typing import Optional
import math


def recommend_stake(bankroll: float, edge: float, odds: float, confidence: float) -> float:
    # Kelly fraction (full): f* = edge / (odds - 1)
    if odds <= 1.0:
        return 0.0
    kelly_full = edge / (odds - 1)
    kelly_quarter = kelly_full * 0.25
    # constraints
    kelly_quarter = max(kelly_quarter, 0.0)
    stake = bankroll * kelly_quarter
    # apply limits
    max_stake = bankroll * 0.05
    stake = min(stake, max_stake)
    stake = max(stake, 1.0)
    # adjust for low confidence
    if confidence < 0.05:
        stake *= 0.5
    return round(stake, 2)
