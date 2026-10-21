import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.decomposition import PCA
import joblib
import json
import os
from pathlib import Path

MODELS_DIR = Path(__file__).parent / 'models'
DATA_DIR = Path(__file__).parent / 'data'

# Create models directory if not exists
MODELS_DIR.mkdir(exist_ok=True)

def train_football_models():
    print("Training Football models...")
    
    # Load data
    df = pd.read_csv(DATA_DIR / 'football_matches.csv')
    
    # Convert to numeric
    numeric_cols = ['minutes', 'goals', 'assists', 'shots', 'shots_on_target', 
                    'pass_accuracy', 'key_passes', 'tackles', 'interceptions', 'dribbles', 'xg']
    
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    
    # Compute per-90 metrics
    df['minutes'] = df['minutes'].replace(0, 90)
    df['goals_per90'] = (df['goals'] / df['minutes']) * 90
    df['assists_per90'] = (df['assists'] / df['minutes']) * 90
    df['sot_per90'] = (df['shots_on_target'] / df['minutes']) * 90
    df['key_passes_per90'] = (df['key_passes'] / df['minutes']) * 90
    df['tackles_per90'] = (df['tackles'] / df['minutes']) * 90
    df['interceptions_per90'] = (df['interceptions'] / df['minutes']) * 90
    df['dribbles_per90'] = (df['dribbles'] / df['minutes']) * 90
    
    # Select features for PCA
    pca_features = ['goals_per90', 'assists_per90', 'sot_per90', 'key_passes_per90',
                    'pass_accuracy', 'tackles_per90', 'interceptions_per90', 'dribbles_per90', 'xg']
    
    X = df[pca_features].values
    
    # Standardize features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Apply PCA
    pca = PCA(n_components=1)
    X_pca = pca.fit_transform(X_scaled)
    
    print(f"PCA explained variance: {pca.explained_variance_ratio_[0]:.4f}")
    
    # Compute contribution scores
    df['contribution_raw'] = (
        3.0 * df['goals_per90'] +
        2.0 * df['assists_per90'] +
        1.2 * df['key_passes_per90'] +
        0.6 * df['sot_per90']
    )
    
    # Scale contribution to 0-100
    contribution_scaler = MinMaxScaler()
    df['contribution'] = contribution_scaler.fit_transform(df[['contribution_raw']])
    
    # Consistency scaler (for relevance normalization)
    consistency_scaler = MinMaxScaler()
    consistency_scaler.fit(X_pca)
    
    # Save models
    joblib.dump(scaler, MODELS_DIR / 'football_scaler.joblib')
    joblib.dump(pca, MODELS_DIR / 'football_pca.joblib')
    joblib.dump(contribution_scaler, MODELS_DIR / 'football_contribution_scaler.joblib')
    joblib.dump(consistency_scaler, MODELS_DIR / 'football_consistency_scaler.joblib')
    
    # Save feature list
    with open(MODELS_DIR / 'football_features.json', 'w') as f:
        json.dump(pca_features, f)
    
    print("Football models trained and saved successfully!")

if __name__ == '__main__':
    train_football_models()
