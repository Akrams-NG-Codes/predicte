from backend.app.services.kelly import recommend_stake


def test_kelly_basic():
    stake = recommend_stake(5000.0, 0.06, 2.5, 0.2)
    assert stake >= 1.0
