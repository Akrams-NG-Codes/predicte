import asyncio
from backend.app.services.value_detection import detect_value


def test_detect_value_no_odds():
    match = {"id": 1}
    features = {"home_xg": 1.2, "away_xg": 0.8, "home_elo": 1550, "away_elo": 1500}
    # get_best_odds returns a stub, so ensure function returns alert or None
    loop = asyncio.get_event_loop()
    alert = loop.run_until_complete(detect_value(match, "1X2", "home", features, bankroll=5000.0))
    assert alert is None or isinstance(alert, dict)
