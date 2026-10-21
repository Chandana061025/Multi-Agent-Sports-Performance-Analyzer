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

def process_basketball_row(row):
    try:
        minutes = float(row.get("minutes", 36)) or 36
        points = float(row.get("points", 0))
        assists = float(row.get("assists", 0))
        rebounds = float(row.get("rebounds", 0))
        steals = float(row.get("steals", 0))
        blocks = float(row.get("blocks", 0))
        turnovers = float(row.get("turnovers", 0))
        three_pointers = float(row.get("three_pointers", 0))
        fga = float(row.get("field_goals_attempted", 0))
        fta = float(row.get("free_throws_attempted", 0))

        # Per-36 calculations (same as training)
        pts_per36 = (points / minutes) * 36
        ast_per36 = (assists / minutes) * 36
        reb_per36 = (rebounds / minutes) * 36
        stl_per36 = (steals / minutes) * 36
        blk_per36 = (blocks / minutes) * 36
        tov_per36 = (turnovers / minutes) * 36
        three_per36 = (three_pointers / minutes) * 36

        # Scores
        relevance = points + rebounds + assists

        contribution = (
            2.5 * pts_per36 +
            1.5 * ast_per36 +
            1.0 * reb_per36 +
            0.8 * stl_per36 +
            0.8 * blk_per36 -
            0.5 * tov_per36
        )

        consistency = (three_per36 * 2) + (fga * 0.5) + (fta * 0.3)

        combined = (relevance * 0.4) + (contribution * 0.4) + (consistency * 0.2)

        if combined > 90:
            category = "Excellent"
        elif combined > 60:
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

