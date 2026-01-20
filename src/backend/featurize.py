import numpy as np
import pandas as pd

def add_time_features(df: pd.DataFrame, granularity: str) -> pd.DataFrame:
    df = df.copy()
    ts = pd.to_datetime(df["timestamp"])
    
    # Extract absolute date parts
    df["year"] = ts.dt.year
    df["month"] = ts.dt.month
    df["day"] = ts.dt.day
    df["doy"] = ts.dt.dayofyear # Day of year (1-365/366)
    df["dow"] = ts.dt.dayofweek # Day of week (0=Monday)
    df["hour"] = ts.dt.hour    # Hour of day (0-23)
    
    # Cyclical encoding for day of year
    df["sin_doy"] = np.sin(2 * np.pi * df["doy"] / 366.0)
    df["cos_doy"] = np.cos(2 * np.pi * df["doy"] / 366.0)
    
    # Hourly cyclical encoding
    if granularity == "hourly":
        df["sin_hour"] = np.sin(2 * np.pi * df["hour"] / 24.0)
        df["cos_hour"] = np.cos(2 * np.pi * df["hour"] / 24.0)
    else:
        df["sin_hour"] = 0.0
        df["cos_hour"] = 0.0
        
    return df

def add_lag_roll(df: pd.DataFrame, target_col: str, lags=(1, 24, 168), rolls=(24, 168)) -> pd.DataFrame:
    df = df.copy().sort_values("timestamp")
    
    # Create lag features (previous values)
    for L in lags:
        df[f"lag_{L}"] = df[target_col].shift(L)
        
    # Create rolling window features (mean and std)
    for W in rolls:
        df[f"rollmean_{W}"] = df[target_col].rolling(W, min_periods=max(3, W//3)).mean()
        df[f"rollstd_{W}"] = df[target_col].rolling(W, min_periods=max(3, W//3)).std()
        
    return df

def build_feature_table(raw: pd.DataFrame, target_col: str, granularity: str) -> pd.DataFrame:
    df = add_time_features(raw, granularity)
    
    # Define lags/rolls based on frequency
    if granularity == "daily":
        lags = (1, 7, 30)  # yesterday, 1 week ago, 1 month ago
        rolls = (7, 30)    # weekly, monthly averages
    else:
        lags = (1, 24, 168) # last hour, 1 day ago, 1 week ago
        rolls = (24, 168)   # 1-day, 1-week windows
        
    df = add_lag_roll(df, target_col, lags=lags, rolls=rolls)
    return df.dropna().reset_index(drop=True)