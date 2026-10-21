import numpy as np
import joblib
import os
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

def load_football_models():
    """Load football models and scalers"""
    try:
        scaler = joblib.load(MODELS_DIR / 'football_scaler.joblib')
        pca = joblib.load(MODELS_DIR / 'football_pca.joblib')
        contribution_scaler = joblib.load(MODELS_DIR / 'football_contribution_scaler.joblib')
        consistency_scaler = joblib.load(MODELS_DIR / 'football_consistency_scaler.joblib')
        
        with open(MODELS_DIR / 'football_features.json', 'r') as f:
            features = json.load(f)
        
        return scaler, pca, contribution_scaler, consistency_scaler, features
    except Exception as e:
        return None, None, None, None, None

def process_football_row(player_data):
    """Process a single football player row and compute KPIs"""
    try:
        # Load models
        scaler, pca, contribution_scaler, consistency_scaler, features = load_football_models()
        
        if scaler is None:
            # Fallback to simple calculation if models not trained
            return calculate_football_fallback(player_data)
        
        # Extract and normalize fields
        minutes = float(player_data.get('minutes', 90))
        if minutes == 0:
            minutes = 90
        
        goals = float(player_data.get('goals', 0))
        assists = float(player_data.get('assists', 0))
        shots = float(player_data.get('shots', 0))
        shots_on_target = float(player_data.get('shots_on_target', 0))
        pass_accuracy = float(player_data.get('pass_accuracy', 0))
        key_passes = float(player_data.get('key_passes', 0))
        tackles = float(player_data.get('tackles', 0))
        interceptions = float(player_data.get('interceptions', 0))
        dribbles = float(player_data.get('dribbles', 0))
        xg = float(player_data.get('xg', 0))
        
        # Compute per-90 metrics
        goals_per90 = (goals / minutes) * 90
        assists_per90 = (assists / minutes) * 90
        sot_per90 = (shots_on_target / minutes) * 90
        key_passes_per90 = (key_passes / minutes) * 90
        tackles_per90 = (tackles / minutes) * 90
        interceptions_per90 = (interceptions / minutes) * 90
        dribbles_per90 = (dribbles / minutes) * 90
        
        fitness_score = calculate_fitness_score(player_data)

        # Create feature vector
        feature_vector = np.array([[
            goals_per90,
            assists_per90,
            sot_per90,
            key_passes_per90,
            pass_accuracy,
            tackles_per90,
            interceptions_per90,
            dribbles_per90,
            xg,
            float(player_data.get('vo2_max', 0)),
            float(player_data.get('sprint_30m_sec', 6)),
            float(player_data.get('strength_index', 0))
        ]])
        
        # Compute Relevance (PCA-based)
        scaled_features = scaler.transform(feature_vector)
        pca_result = pca.transform(scaled_features)
        relevance_raw = pca_result[0][0]
        
        # Scale to 0-100 using prefit scaler
        relevance = float(consistency_scaler.transform([[relevance_raw]])[0][0]) * 100
        relevance = max(0, min(100, relevance))
        
        # Compute Contribution (weighted sum)
        contribution_raw = (
            3.0 * goals_per90 +
            2.0 * assists_per90 +
            1.2 * key_passes_per90 +
            0.6 * sot_per90
        )
        
        contribution = float(contribution_scaler.transform([[contribution_raw]])[0][0]) * 100
        contribution = max(0, min(100, contribution))
        
        # Compute Consistency (simplified - use 50 as default for single entry)
        consistency = 50.0
        
        # Compute Combined Score
        combined = 0.45 * relevance + 0.30 * contribution + 0.15 * consistency + 0.10 * fitness_score
        
        # Determine Category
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

def calculate_football_fallback(player_data):
    """Fallback calculation when models are not available"""
    try:
        minutes = float(player_data.get('minutes', 90))
        if minutes == 0:
            minutes = 90
        
        goals = float(player_data.get('goals', 0))
        assists = float(player_data.get('assists', 0))
        shots = float(player_data.get('shots', 0))
        pass_accuracy = float(player_data.get('pass_accuracy', 0))
        key_passes = float(player_data.get('key_passes', 0))
        tackles = float(player_data.get('tackles', 0))
        
        # Simple relevance calculation
        relevance = min(100, (goals * 10 + assists * 7 + key_passes * 3) * (90/minutes))
        
        # Simple contribution calculation
        contribution = min(100, (goals * 15 + assists * 10 + shots * 2) * (90/minutes))
        
        # Simple consistency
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
