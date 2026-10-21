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

def load_cricket_models():
    """Load cricket models and scalers"""
    try:
        scaler = joblib.load(MODELS_DIR / 'cricket_scaler.joblib')
        pca = joblib.load(MODELS_DIR / 'cricket_pca.joblib')
        contribution_scaler = joblib.load(MODELS_DIR / 'cricket_contribution_scaler.joblib')
        consistency_scaler = joblib.load(MODELS_DIR / 'cricket_consistency_scaler.joblib')
        
        with open(MODELS_DIR / 'cricket_features.json', 'r') as f:
            features = json.load(f)
        
        return scaler, pca, contribution_scaler, consistency_scaler, features
    except Exception as e:
        return None, None, None, None, None

def process_cricket_row(player_data):
    """Process a single cricket player row and compute KPIs"""
    try:
        # Load models
        scaler, pca, contribution_scaler, consistency_scaler, features = load_cricket_models()
        
        if scaler is None:
            return calculate_cricket_fallback(player_data)
        
        # Batting stats
        runs = float(player_data.get('runs', 0))
        balls = float(player_data.get('balls', 1))
        if balls == 0:
            balls = 1
        fours = float(player_data.get('fours', 0))
        sixes = float(player_data.get('sixes', 0))
        strike_rate = float(player_data.get('strike_rate', (runs/balls)*100 if balls > 0 else 0))
        
        # Bowling stats
        wickets = float(player_data.get('wickets', 0))
        overs = float(player_data.get('overs', 0))
        runs_conceded = float(player_data.get('runs_conceded', 0))
        economy = float(player_data.get('economy', runs_conceded/overs if overs > 0 else 0))
        maidens = float(player_data.get('maidens', 0))
        
        # Fielding
        catches = float(player_data.get('catches', 0))
        
        # Compute derived features
        runs_per_innings = runs
        boundary_rate = (fours + sixes) / balls if balls > 0 else 0
        economy_inv = 1 / (economy + 1)  # Lower economy is better
        wickets_per_match = wickets
        
        fitness_score = calculate_fitness_score(player_data)

        # Create feature vector (batting + bowling)
        feature_vector = np.array([[
            runs_per_innings,
            strike_rate,
            boundary_rate,
            fours,
            sixes,
            catches,
            wickets_per_match,
            economy_inv,
            maidens,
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
        
        # Compute Contribution (weighted for batting and bowling)
        contribution_raw = (
            2.0 * runs_per_innings / 50 +  # Normalize by typical good score
            1.5 * (strike_rate / 100) +
            3.0 * wickets_per_match +
            2.0 * economy_inv * 10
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

def calculate_cricket_fallback(player_data):
    """Fallback calculation when models are not available"""
    try:
        runs = float(player_data.get('runs', 0))
        balls = float(player_data.get('balls', 1))
        wickets = float(player_data.get('wickets', 0))
        strike_rate = float(player_data.get('strike_rate', (runs/balls)*100 if balls > 0 else 0))
        
        relevance = min(100, (runs / 50) * 50 + (wickets * 10))
        contribution = min(100, (runs / 30) * 40 + (wickets * 15) + (strike_rate / 10))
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
