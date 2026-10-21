import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.decomposition import PCA
import joblib
import json
from pathlib import Path

MODELS_DIR = Path(__file__).parent / 'models'
DATA_DIR = Path(__file__).parent / 'data'

MODELS_DIR.mkdir(exist_ok=True)

def process_cricket_row(row):
    try:
        runs = float(row.get("runs", 0))
        balls = float(row.get("balls", 1))
        fours = float(row.get("fours", 0))
        sixes = float(row.get("sixes", 0))
        strike_rate = float(row.get("strike_rate", 0))
        wickets = float(row.get("wickets", 0))
        overs = float(row.get("overs", 1))
        economy = float(row.get("economy", 0))
        maidens = float(row.get("maidens", 0))
        catches = float(row.get("catches", 0))

        # Derived features (same logic as training)
        boundary_rate = (fours + sixes) / balls
        economy_inv = 1 / (economy + 1)

        relevance = runs + (wickets * 20)
        contribution = (
            2.0 * runs / 50 +
            1.5 * (strike_rate / 100) +
            3.0 * wickets +
            2.0 * economy_inv * 10
        )

        consistency = (catches * 5) + (maidens * 5)

        combined = (relevance * 0.4) + (contribution * 0.3) + (consistency * 0.3)

        if combined > 80:
            category = "Excellent"
        elif combined > 50:
            category = "Good"
        else:
            category = "Average"

        return {
            "relevance": relevance,
            "contribution": contribution,
            "consistency": consistency,
            "combined": combined,
            "category": category
        }

    except Exception as e:
        return {"error": str(e)}
