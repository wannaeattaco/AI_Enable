import os
import glob
import pandas as pd
from datetime import datetime

DATA_ROOT = os.getenv("SOILSENSE_DATA", "/data")
DAILY_DIR = os.path.join(DATA_ROOT, "Daily")
HOURLY_DIR = os.path.join(DATA_ROOT, "Hourly")
print(f"DEBUG: I am looking for daily data in: {os.path.abspath(DAILY_DIR)}")

DEPTHS = [30, 60, 90, 120, 150]
VW_COLS = [f"VW_{d}cm" for d in DEPTHS]
T_COLS = [f"T_{d}cm" for d in DEPTHS]


def _read_daily(path: str) -> pd.DataFrame:
    """Reads a daily data file."""
    df = pd.read_csv(path, sep="\t")

    df["Date"] = pd.to_datetime(df["Date"], errors='coerce')
    df = df.dropna(subset=["Date"]).sort_values("Date")

    df["granularity"] = "daily"
    df["timestamp"] = df["Date"]

    return df


def _read_hourly(path: str) -> pd.DataFrame:
    """Reads an hourly data file."""
    df = pd.read_csv(path, sep="\t")

    ts = df["Date"].astype(str) + " " + df["Time"].astype(str)
    df["timestamp"] = pd.to_datetime(ts, errors='coerce')

    df = df.dropna(subset=["timestamp"]).sort_values("timestamp")

    df["granularity"] = "hourly"

    return df


def list_locations() -> list:
    """Returns a sorted list of unique location IDs found in data folders."""
    daily = [os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(DAILY_DIR, "*.txt"))]
    hourly = [os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(HOURLY_DIR, "*.txt"))]

    return sorted(list(set(daily) | set(hourly)))


def load_data(location: str, granularity: str) -> pd.DataFrame:
    """Loads data for a specific location and granularity, standardizing the output."""

    if granularity not in {"daily", "hourly"}:
        raise ValueError("granularity must be 'daily' or 'hourly'")

    path = os.path.join(DAILY_DIR if granularity == "daily" else HOURLY_DIR, f"{location}.txt")

    if not os.path.exists(path):
        raise FileNotFoundError(f"Data file not found: {path}")

    if granularity == "daily":
        df = _read_daily(path)
    else:
        df = _read_hourly(path)

    for col in VW_COLS + T_COLS:
        if col not in df.columns:
            df[col] = pd.NA

    if "Location" not in df.columns:
        df["Location"] = location

    keep_cols = ["timestamp", "granularity", "Location"] + VW_COLS + T_COLS

    return df[keep_cols].copy()


def save_new_data(granularity: str, location: str, tsv_text: str) -> None:
    """Appends new TSV data to the appropriate file."""

    folder = DAILY_DIR if granularity == "daily" else HOURLY_DIR
    os.makedirs(folder, exist_ok=True)

    path = os.path.join(folder, f"{location}.txt")

    if os.path.exists(path):
        with open(path, "a", encoding="utf-8") as f:
            lines = [ln for ln in tsv_text.splitlines()
                     if not ln.lower().startswith(("date\t", "location\t"))]
            f.write("\n" + "\n".join(lines))
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(tsv_text.strip() + "\n")