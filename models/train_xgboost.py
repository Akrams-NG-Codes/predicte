"""
XGBoost model training script for football match prediction.
Trains an XGBoost model on historical match data.
"""
import xgboost as xgb
import numpy as np
import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from typing import Tuple
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "xgboost_1x2_v1.pkl")


def create_synthetic_training_data(n_samples: int = 10000) -> pd.DataFrame:
    """
    Create synthetic training data for demonstration.
    In production, this would load real historical data.
    """
    np.random.seed(42)
    
    data = {
        "home_elo": np.random.normal(1500, 200, n_samples),
        "away_elo": np.random.normal(1500, 200, n_samples),
        "home_xg": np.random.exponential(1.2, n_samples),
        "away_xg": np.random.exponential(0.9, n_samples),
        "home_form": np.random.normal(1.1, 0.3, n_samples),
        "away_form": np.random.normal(1.0, 0.3, n_samples),
        "rest_days_home": np.random.randint(3, 8, n_samples),
        "rest_days_away": np.random.randint(3, 8, n_samples),
        "home_league_pos": np.random.randint(1, 21, n_samples),
        "away_league_pos": np.random.randint(1, 21, n_samples),
    }
    
    df = pd.DataFrame(data)
    
    # Generate synthetic labels (1: home win, 0: draw/away)
    # Based on features
    df["home_win_prob"] = (
        0.15 +  # Home advantage base
        0.0002 * (df["home_elo"] - df["away_elo"]) +
        0.08 * (df["home_xg"] - df["away_xg"]) +
        0.05 * (df["home_form"] - df["away_form"]) +
        0.001 * (df["away_league_pos"] - df["home_league_pos"])
    )
    df["home_win_prob"] = np.clip(df["home_win_prob"], 0.1, 0.85)
    df["target_home_win"] = (np.random.random(n_samples) < df["home_win_prob"]).astype(int)
    
    return df


def train_xgboost_model(df: pd.DataFrame = None) -> xgb.XGBClassifier:
    """
    Train XGBoost model for home win prediction.
    """
    if df is None:
        df = create_synthetic_training_data()
    
    feature_cols = [
        "home_elo", "away_elo", "home_xg", "away_xg",
        "home_form", "away_form", "rest_days_home", "rest_days_away",
        "home_league_pos", "away_league_pos"
    ]
    
    X = df[feature_cols]
    y = df["target_home_win"]
    
    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train model
    model = xgb.XGBClassifier(
        objective='binary:logistic',
        max_depth=6,
        learning_rate=0.1,
        n_estimators=100,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        use_label_encoder=False,
        eval_metric='logloss'
    )
    
    model.fit(
        X_train_scaled, y_train,
        eval_set=[(X_test_scaled, y_test)],
        verbose=False
    )
    
    # Evaluate
    train_score = model.score(X_train_scaled, y_train)
    test_score = model.score(X_test_scaled, y_test)
    
    print(f"XGBoost Training Score: {train_score:.4f}")
    print(f"XGBoost Test Score: {test_score:.4f}")
    
    # Feature importance
    importances = model.feature_importances_
    for feature, importance in zip(feature_cols, importances):
        print(f"  {feature}: {importance:.4f}")
    
    return model


def save_model(model: xgb.XGBClassifier, path: str = MODEL_PATH):
    """Save trained model to disk."""
    with open(path, 'wb') as f:
        pickle.dump(model, f)
    print(f"Model saved to {path}")


def load_model(path: str = MODEL_PATH) -> xgb.XGBClassifier:
    """Load trained model from disk."""
    if not os.path.exists(path):
        print(f"Model not found at {path}, training new model...")
        model = train_xgboost_model()
        save_model(model)
        return model
    
    with open(path, 'rb') as f:
        model = pickle.load(f)
    print(f"Model loaded from {path}")
    return model


if __name__ == "__main__":
    print("Training XGBoost model for match prediction...")
    model = train_xgboost_model()
    save_model(model)
    print("Training complete!")
