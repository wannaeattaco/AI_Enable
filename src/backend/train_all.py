import os
import itertools
from data_io import list_locations, load_data, DEPTHS
from modeler import train, save_model, model_key

def train_all_models():
    """Train and save models for all combinations of locations, granularities, variables, and depths."""
    locations = list_locations()
    granularities = ["daily", "hourly"]
    variables = ["VW", "T"]
    
    print(f"Found {len(locations)} locations. Starting training for all combinations...")
    
    for loc, gran, var, depth in itertools.product(locations, granularities, variables, DEPTHS):
        print(f"---\nTraining model for: {loc}, {gran}, {var}, {depth}cm")
        try:
            df = load_data(loc, gran)
            if df.empty or len(df) < 50:
                print(" -> Skipping, not enough data.")
                continue
            
            model, meta = train(df, gran, var, depth)
            key = model_key(loc, gran, var, depth)
            save_model(key, model, meta)
            print(f" -> Model saved. MAE: {meta.get('mae'):.4f}")
            
        except FileNotFoundError:
            print(" -> Skipping, data file not found.")
        except Exception as e:
            print(f" -> An error occurred: {e}")

if __name__ == "__main__":
    train_all_models()