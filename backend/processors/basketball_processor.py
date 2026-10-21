import numpy as np
import joblib
import json
from pathlib import Path

MODELS_DIR = Path(__file__).parent.parent / 'models'


def calculate_fitness_score(player_data):
    """Calculate a simple 0-100 score from three major physical attributes."""
    vo2 = float(player_data.get('vo2_max', 0))
    sprint = float(player_data.get('sprint_30m_sec', 6))
    strength = float(player_data.get('strength_index', 0))
    vo2_score = max(0, min(100, (vo2 - 35) / 25 * 100))
    sprint_score = max(0, min(100, (5.5 - sprint) / 1.8 * 100))
    strength_score = max(0, min(100, strength))
    return 0.40 * vo2_score + 0.30 * sprint_score + 0.30 * strength_score

def load_basketball_models():
    """Load basketball models and scalers"""
    try:
        scaler = joblib.load(MODELS_DIR / 'basketball_scaler.joblib')
        pca = joblib.load(MODELS_DIR / 'basketball_pca.joblib')
        contribution_scaler = joblib.load(MODELS_DIR / 'basketball_contribution_scaler.joblib')
        consistency_scaler = joblib.load(MODELS_DIR / 'basketball_consistency_scaler.joblib')
        
        with open(MODELS_DIR / 'basketball_features.json', 'r') as f:
            features = json.load(f)
        
        return scaler, pca, contribution_scaler, consistency_scaler, features
    except Exception as e:
        return None, None, None, None, None

def process_basketball_row(player_data):
    """Process a single basketball player row and compute KPIs"""
    try:
        # Load models
        scaler, pca, contribution_scaler, consistency_scaler, features = load_basketball_models()
        
        if scaler is None:
            return calculate_basketball_fallback(player_data)
        
        # Extract fields
        minutes = float(player_data.get('minutes', 36))
        if minutes == 0:
            minutes = 36
        
        points = float(player_data.get('points', 0))
        assists = float(player_data.get('assists', 0))
        rebounds = float(player_data.get('rebounds', 0))
        steals = float(player_data.get('steals', 0))
        blocks = float(player_data.get('blocks', 0))
        turnovers = float(player_data.get('turnovers', 0))
        three_pointers = float(player_data.get('three_pointers', 0))
        field_goals_attempted = float(player_data.get('field_goals_attempted', 0))
        free_throws_attempted = float(player_data.get('free_throws_attempted', 0))
        
        # Compute per-36 metrics
        pts_per36 = (points / minutes) * 36
        ast_per36 = (assists / minutes) * 36
        reb_per36 = (rebounds / minutes) * 36
        stl_per36 = (steals / minutes) * 36
        blk_per36 = (blocks / minutes) * 36
        tov_per36 = (turnovers / minutes) * 36
        three_per36 = (three_pointers / minutes) * 36
        
        fitness_score = calculate_fitness_score(player_data)

        # Create feature vector
        feature_vector = np.array([[
            pts_per36,
            ast_per36,
            reb_per36,
            stl_per36,
            blk_per36,
            tov_per36,
            three_per36,
            field_goals_attempted,
            free_throws_attempted,
            float(player_data.get('vo2_max', 0)),
            float(player_data.get('sprint_30m_sec', 6)),
            float(player_data.get('strength_index', 0))
        ]])
        
        # Compute Relevance (PCA-based)
        scaled_features = scaler.transform(feature_vector)
        pca_result = pca.transform(scaled_features)
        relevance_raw = pca_result[0][0]
        
        relevance = float(consistency_scaler.transform([[relevance_raw]])[0][0]) * 100
        relevance = max(0, min(100, relevance))
        
        # Compute Contribution
        contribution_raw = (
            2.5 * pts_per36 +
            1.5 * ast_per36 +
            1.0 * reb_per36 +
            0.8 * stl_per36 +
            0.8 * blk_per36 -
            0.5 * tov_per36
        )
        
        contribution = float(contribution_scaler.transform([[contribution_raw]])[0][0]) * 100
        contribution = max(0, min(100, contribution))
        
        # Consistency
        consistency = 50.0
        
        # Combined Score
        combined = 0.45 * relevance + 0.30 * contribution + 0.15 * consistency + 0.10 * fitness_score
        
        if combined >= 66:
            category = 'Good'
        elif combined >= 40:
            category = 'Average'
        else:
            category = 'Poor'
        
        return {
            'relevance': relevance,
            'contribution': contribution,
            'consistency': consistency,
            'combined': combined,
            'fitness_score': fitness_score,
            'category': category
        }
        
    except Exception as e:
        return {'error': str(e)}

def calculate_basketball_fallback(player_data):
    """Fallback calculation when models are not available"""
    try:
        minutes = float(player_data.get('minutes', 36))
        if minutes == 0:
            minutes = 36
        
        points = float(player_data.get('points', 0))
        assists = float(player_data.get('assists', 0))
        rebounds = float(player_data.get('rebounds', 0))
        steals = float(player_data.get('steals', 0))
        blocks = float(player_data.get('blocks', 0))
        
        relevance = min(100, (points * 3 + assists * 2 + rebounds * 1.5) * (36/minutes))
        contribution = min(100, (points * 4 + assists * 3 + rebounds * 2 + steals * 2 + blocks * 2) * (36/minutes))
        consistency = 50.0
        
        fitness_score = calculate_fitness_score(player_data)
        combined = 0.45 * relevance + 0.30 * contribution + 0.15 * consistency + 0.10 * fitness_score
        
        if combined >= 66:
            category = 'Good'
        elif combined >= 40:
            category = 'Average'
        else:
            category = 'Poor'
        
        return {
            'relevance': relevance,
            'contribution': contribution,
            'consistency': consistency,
            'combined': combined,
            'fitness_score': fitness_score,
            'category': category
        }
    except Exception as e:
        return {'error': str(e)}
