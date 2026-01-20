import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
from featurize import build_feature_table
from modeler import target_column

def evaluate_model(df: pd.DataFrame, granularity: str, variable: str, depth_cm: int):
    """
    Train a model and evaluate it on a hold-out test set.
    """
    y_col = target_column(variable, depth_cm)
    if y_col not in df.columns:
        raise ValueError(f"Target column {y_col} missing from DataFrame")

    # Keep only timestamp + target column and remove NaNs
    work = df[["timestamp", y_col]].dropna().copy()
    if len(work) < 50:
        return {
            "error": "Not enough data to evaluate (need at least 50 non-NaN observations)",
            "n_observations": len(work),
        }

    table = build_feature_table(work.rename(columns={y_col: "y"}), target_col="y", granularity=granularity)
    feature_cols = [c for c in table.columns if c not in {"timestamp", "y"}]

    # Time-based split
    split_idx = int(len(table) * 0.8)
    train_df = table.iloc[:split_idx]
    test_df = table.iloc[split_idx:]
    
    if len(train_df) == 0 or len(test_df) == 0:
        return {
            "error": "Not enough data for a train/test split.",
            "n_observations": len(work),
        }

    X_train, y_train = train_df[feature_cols].values, train_df["y"].values
    X_test, y_test = test_df[feature_cols].values, test_df["y"].values

    # Train model
    n_estimators = 300 if len(train_df) >= 100 else 100
    rf = RandomForestRegressor(n_estimators=n_estimators, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)

    # Evaluate
    y_hat = rf.predict(X_test)

    metrics = {
        "mae": float(mean_absolute_error(y_test, y_hat)),
        "r2_score": float(r2_score(y_test, y_hat)),
        "rmse": float(mean_squared_error(y_test, y_hat, squared=False)),
        "n_observations": len(work),
        "n_train": len(train_df),
        "n_test": len(test_df),
    }

    return metrics
