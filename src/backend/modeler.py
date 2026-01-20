import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from featurize import build_feature_table

MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "models"))
os.makedirs(MODELS_DIR, exist_ok=True)

def model_key(location: str, granularity: str, variable: str, depth_cm: int) -> str:
    return f"{location}_{granularity}_{variable}_{depth_cm}cm"

def target_column(variable: str, depth_cm: int) -> str:
    if variable.upper() == "VW":
        return f"VW_{depth_cm}cm"
    elif variable.upper() == "T":
        return f"T_{depth_cm}cm"
    raise ValueError("variable must be 'VW' or 'T'")

def train(df: pd.DataFrame, granularity: str, variable: str, depth_cm: int):
    y_col = target_column(variable, depth_cm)
    assert y_col in df.columns, f"Target column {y_col} missing"
    
    work = df[["timestamp", y_col]].dropna().copy()
    table = build_feature_table(work.rename(columns={y_col: "y"}), target_col="y", granularity=granularity)
    
    feature_cols = [c for c in table.columns if c not in {"timestamp", "y"}]
    X = table[feature_cols].values
    y = table["y"].values
    
    n_estimators = 300 if len(table) >= 100 else 100
    rf = RandomForestRegressor(n_estimators=n_estimators, random_state=42, n_jobs=-1)
    rf.fit(X, y)
    
    split = int(len(X) * 0.8)
    mae = float('nan')
    if split < len(X) and split > 0:
        y_hat = rf.predict(X[split:])
        mae = float(mean_absolute_error(y[split:], y_hat))
        
    meta = {
        "granularity": granularity,
        "variable": variable,
        "depth_cm": depth_cm,
        "feature_cols": feature_cols,
        "mae": mae,
    }
    return rf, meta


def save_model(key: str, model, meta: dict):
    path = os.path.join(MODELS_DIR, f"{key}.joblib")
    joblib.dump({"model": model, "meta": meta}, path)

def load_model(key: str):
    path = os.path.join(MODELS_DIR, f"{key}.joblib")
    if not os.path.exists(path):
        return None
    return joblib.load(path)

def forecast(model_pack, history_df: pd.DataFrame, granularity: str, steps: int) -> pd.DataFrame:
    model = model_pack["model"]
    meta = model_pack["meta"]
    feature_cols = meta["feature_cols"]
    
    df = history_df.copy().sort_values("timestamp").reset_index(drop=True)
    delta = pd.Timedelta(hours=1) if granularity == "hourly" else pd.Timedelta(days=1)
    
    preds = []
    work = df[["timestamp", "y"]].copy()
    
    for _ in range(steps):
        table = build_feature_table(work.copy(), target_col="y", granularity=granularity)
        x = table[feature_cols].iloc[[-1]].values
        
        y_hat = float(model.predict(x)[0])
        new_ts = work["timestamp"].iloc[-1] + delta
        
        work = pd.concat([work, pd.DataFrame({"timestamp": [new_ts], "y": [y_hat]})], ignore_index=True)
        preds.append({"timestamp": new_ts, "yhat": y_hat})
        
    return pd.DataFrame(preds)