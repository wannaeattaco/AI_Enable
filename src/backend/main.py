from curses import meta
import os
from typing import  Optional, Literal
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd

from data_io import list_locations, load_data, save_new_data, DEPTHS, VW_COLS, T_COLS
from modeler import model_key, target_column, train, save_model, load_model, forecast
from evaluation import evaluate_model

app = FastAPI(title="AI in Agriculture", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TrainRequest(BaseModel):
    location: str
    granularity: Literal["daily", "hourly"]
    variable: Literal["VW", "T"]
    depth_cm: int

class PredictRequest(TrainRequest):
    steps: int

class IngestRequest(BaseModel):
    location: str
    granularity: Literal["daily", "hourly"]
    tsv_text: str

    
@app.get("/meta")
async def get_meta():
    return {
        "locations": list_locations(),
        "depths_cm": DEPTHS,
        "variables": {"VW", "T"},
        "granularities": ["daily", "hourly"],
    }

@app.post("/batch_evaluate")
async def batch_evaluate_api():
    """Run evaluation for all combinations of lacations, granularities, variables, and depths."""
    result = []
    locations = list_locations()
    granularities = ["daily", "hourly"]
    variables = ["VW", "T"]

    for loc in locations:
        for gran in granularities:
            try:
                df = load_data(loc, gran)
                for var in variables:
                    for depth in DEPTHS:
                        key = model_key(loc, gran, var, depth)
                        metrics = evaluate_model(df, gran, var, depth)
                        result.append({
                            "model_key": key,
                            **metrics
                        })
            except FileNotFoundError:
                pass
            except Exception as e:
                result.append({
                    "model_key": model_key(loc, gran, var, "unknown", 0),
                    "error": str(e)
                })

    return {"evaluations": result}


@app.get("/data")
async def data(
    location: str,
    granularity: Literal["daily", "hourly"],
    variable: Literal["VW", "T"] = 'VW',
    depth_cm: int = 30,
    start: Optional[str] = None,
    end: Optional[str] = None,
):
    try:
        df = load_data(location, granularity)
    except Exception as e:
        raise HTTPException(400, detail=f"Cannot load data: {e}")

    y_col = target_column(variable, depth_cm)

    if y_col not in df.columns:
        raise HTTPException(
            400,
            detail=f"Column '{y_col}' not found. Available columns: {list(df.columns)}"
        )

    df = df[["timestamp", y_col]].rename(columns={y_col: "value"})

    if start:
        df = df[df["timestamp"] >= pd.to_datetime(start)]
    if end:
        df = df[df["timestamp"] <= pd.to_datetime(end)]

    return {
        "location": location,
        "granularity": granularity,
        "variable": variable,
        "depth_cm": depth_cm,
        "rows": [
            {
                "timestamp": pd.to_datetime(r.timestamp).isoformat(),
                "value": None if pd.isna(r.value) else float(r.value),
            }
            for r in df.itertuples(index=False)
        ],
    }

@app.post("/train")
async def train_api(req: TrainRequest):
    df = load_data(req.location, req.granularity)
    y_col = target_column(req.variable, req.depth_cm)
    
    work = df[["timestamp", y_col]].dropna().rename(columns={y_col: "y"})
    if len(work) < 50:
        raise HTTPException(400, detail="Not enough data to train (min 50 observations)")
        
    model, meta = train(df, req.granularity, req.variable, req.depth_cm)
    key = model_key(req.location, req.granularity, req.variable, req.depth_cm)
    save_model(key, model, meta)
    
    return {"model_key": key, "mae": meta.get("mae")}

@app.post("/predict")
async def predict_api(req: PredictRequest):
    df = load_data(req.location, req.granularity)
    y_col = target_column(req.variable, req.depth_cm)

    work = df[["timestamp", y_col]].dropna().rename(columns={y_col: "y"})
    if len(work) < 30:
        raise HTTPException(400, detail="Not enough history to predict (need at least 30 observations)")
    key = model_key(req.location, req.granularity, req.variable, req.depth_cm)
    pack = load_model(key)
    if pack is None:
        model, meta = train(df, req.granularity, req.variable, req.depth_cm)
        save_model(key, model, meta)
        pack = {"model": model, "meta": meta}
    preds = forecast(pack, work, req.granularity, req.steps)
    return {
        "model_key": key,
        "rows": [
            {"timestamp": pd.to_datetime(r.timestamp).isoformat(), 
             "yhat": float(r.yhat)}
            for r in preds.itertuples(index=False)
        ],
    }
@app.post("/ingest")
async def ingest_api(req: IngestRequest):
    try:
        save_new_data(req.granularity, req.location, req.tsv_text)
    except Exception as e:
        raise HTTPException(400, detail=str(e))
    return {"status": "ok"}
