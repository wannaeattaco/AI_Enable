import os
import glob
import pandas as pd
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Navigate up two levels from src/backend/ to project root, then to data/
PROJECT_ROOT = os.path.dirname(os.path.dirname(BASE_DIR))
DATA_ROOT = os.path.join(PROJECT_ROOT, "data")
DAILY_DIR = os.path.join(DATA_ROOT, "Daily")
HOURLY_DIR = os.path.join(DATA_ROOT, "Hourly")

# Constants for consistency
DEPTHS = [30, 60, 90, 120, 150]
VW_COLS = [f"VW_{d}cm" for d in DEPTHS]
T_COLS = [f"T_{d}cm" for d in DEPTHS]

def _read_daily(path: str) -> pd.DataFrame:
    # Daily format: Date\tLocation\tVW_xxx...\tT_xxx...
    df = pd.read_csv(path, sep="\t")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"]).sort_values("Date")
    df["granularity"] = "daily"
    df["timestamp"] = df["Date"]
    return df

def _read_hourly(path: str) -> pd.DataFrame:
    # Hourly format: Location\tDate\tTime\tVW_xxx...\tT_xxx...
    df = pd.read_csv(path, sep="\t")
    ts = pd.to_datetime(df["Date"].astype(str) + " " + df["Time"].astype(str), errors="coerce")
    df["timestamp"] = ts
    df = df.dropna(subset=["timestamp"]).sort_values("timestamp")
    df["granularity"] = "hourly"
    return df

def list_locations() -> list:
    """List all available locations from data files."""
    daily = [os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(DAILY_DIR, "*.txt"))]
    hourly = [os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(HOURLY_DIR, "*.txt"))]
    return sorted(list(set(daily) | set(hourly)))

def load_data(location: str, granularity: str) -> pd.DataFrame:
    if granularity not in {"daily", "hourly"}:
        raise ValueError("granularity must be 'daily' or 'hourly'")
        
    path = os.path.join(DAILY_DIR if granularity == "daily" else HOURLY_DIR, f"{location}.txt")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Data file not found: {path}")
        
    df = _read_daily(path) if granularity == "daily" else _read_hourly(path)

    # Ensure standard columns exist; if missing, create with NaN
    for col in VW_COLS + T_COLS:
        if col not in df.columns:
            df[col] = pd.NA
            
    # Keep standard schema
    keep_cols = [
        "timestamp", "granularity", "Location"
    ] + VW_COLS + T_COLS
    
    if "Location" not in df.columns:
        df["Location"] = location
        
    return df[keep_cols].copy()

def save_new_data(granularity: str, location: str, tsv_text: str) -> None:
    folder = DAILY_DIR if granularity == "daily" else HOURLY_DIR
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{location}.txt")
    
    if os.path.exists(path):
        with open(path, "a", encoding="utf-8") as f:
            # Filter out header rows if they exist in the new text
            lines = [ln for ln in tsv_text.splitlines() if not ln.lower().startswith(("date\t", "location\t"))]
            f.write("\n" + "\n".join(lines))
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(tsv_text.strip() + "\n")