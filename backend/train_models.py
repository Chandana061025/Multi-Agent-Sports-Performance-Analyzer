"""Train the PCA and contribution/normalization models for all three sports."""
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import MinMaxScaler, StandardScaler

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
MODELS = BASE / "models"
MODELS.mkdir(exist_ok=True)


def fit_models(sport, features, contribution_raw, prepared_df=None):
    df = prepared_df.copy() if prepared_df is not None else pd.read_csv(DATA / f"{sport}_matches.csv")
    for col in df.columns:
        if col not in ("player_name", "team"):
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.drop_duplicates().fillna(0)
    X = df[features].to_numpy(dtype=float)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    pca = PCA(n_components=1, random_state=42)
    X_pca = pca.fit_transform(X_scaled)

    contribution_values = contribution_raw(df)
    contribution_scaler = MinMaxScaler()
    contribution_scaler.fit(np.asarray(contribution_values).reshape(-1, 1))

    # The existing application uses this MinMaxScaler to map PCA's first component to 0-100.
    relevance_scaler = MinMaxScaler()
    relevance_scaler.fit(X_pca)

    joblib.dump(scaler, MODELS / f"{sport}_scaler.joblib")
    joblib.dump(pca, MODELS / f"{sport}_pca.joblib")
    joblib.dump(contribution_scaler, MODELS / f"{sport}_contribution_scaler.joblib")
    joblib.dump(relevance_scaler, MODELS / f"{sport}_consistency_scaler.joblib")
    (MODELS / f"{sport}_features.json").write_text(json.dumps(features))

    print(f"{sport.title():<12} rows={len(df):>3} PCA variance={pca.explained_variance_ratio_[0]:.4f}")


def train_football():
    df = pd.read_csv(DATA / "football_matches.csv")
    minutes = pd.to_numeric(df["minutes"], errors="coerce").fillna(90).replace(0, 90)
    tmp = df.copy()
    for c in ["goals", "assists", "shots_on_target", "key_passes", "tackles", "interceptions", "dribbles", "pass_accuracy", "xg", "vo2_max", "sprint_30m_sec", "strength_index"]:
        tmp[c] = pd.to_numeric(tmp[c], errors="coerce").fillna(0)
    tmp["goals_per90"] = tmp.goals / minutes * 90
    tmp["assists_per90"] = tmp.assists / minutes * 90
    tmp["sot_per90"] = tmp.shots_on_target / minutes * 90
    tmp["key_passes_per90"] = tmp.key_passes / minutes * 90
    tmp["tackles_per90"] = tmp.tackles / minutes * 90
    tmp["interceptions_per90"] = tmp.interceptions / minutes * 90
    tmp["dribbles_per90"] = tmp.dribbles / minutes * 90
    features = ["goals_per90", "assists_per90", "sot_per90", "key_passes_per90", "pass_accuracy", "tackles_per90", "interceptions_per90", "dribbles_per90", "xg", "vo2_max", "sprint_30m_sec", "strength_index"]
    def contrib(d):
        m = pd.to_numeric(d.minutes, errors="coerce").fillna(90).replace(0, 90)
        return 3*(pd.to_numeric(d.goals, errors="coerce").fillna(0)/m*90) + 2*(pd.to_numeric(d.assists, errors="coerce").fillna(0)/m*90) + 1.2*(pd.to_numeric(d.key_passes, errors="coerce").fillna(0)/m*90) + 0.6*(pd.to_numeric(d.shots_on_target, errors="coerce").fillna(0)/m*90)
    fit_models("football", features, contrib, tmp)


def train_basketball():
    df = pd.read_csv(DATA / "basketball_matches.csv")
    m = pd.to_numeric(df.minutes, errors="coerce").fillna(36).replace(0, 36)
    tmp = df.copy()
    for c in ["points","assists","rebounds","steals","blocks","turnovers","three_pointers","field_goals_attempted","free_throws_attempted","vo2_max","sprint_30m_sec","strength_index"]:
        tmp[c] = pd.to_numeric(tmp[c], errors="coerce").fillna(0)
    for src, out in [("points","pts_per36"),("assists","ast_per36"),("rebounds","reb_per36"),("steals","stl_per36"),("blocks","blk_per36"),("turnovers","tov_per36"),("three_pointers","three_per36")]:
        tmp[out] = tmp[src] / m * 36
    features = ["pts_per36","ast_per36","reb_per36","stl_per36","blk_per36","tov_per36","three_per36","field_goals_attempted","free_throws_attempted","vo2_max","sprint_30m_sec","strength_index"]
    def contrib(d):
        m = pd.to_numeric(d.minutes, errors="coerce").fillna(36).replace(0, 36)
        return 2.5*d.points/m*36 + 1.5*d.assists/m*36 + d.rebounds/m*36 + .8*d.steals/m*36 + .8*d.blocks/m*36 - .5*d.turnovers/m*36
    fit_models("basketball", features, contrib, tmp)


def train_cricket():
    df = pd.read_csv(DATA / "cricket_matches.csv")
    for c in ["runs","balls","fours","sixes","strike_rate","wickets","overs","runs_conceded","economy","maidens","catches","vo2_max","sprint_30m_sec","strength_index"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    df["balls"] = df.balls.replace(0, 1)
    df["runs_per_innings"] = df.runs
    df["boundary_rate"] = (df.fours + df.sixes) / df.balls
    df["economy_inv"] = 1 / (df.economy + 1)
    df["wickets_per_match"] = df.wickets
    features = ["runs_per_innings","strike_rate","boundary_rate","fours","sixes","catches","wickets_per_match","economy_inv","maidens","vo2_max","sprint_30m_sec","strength_index"]
    def contrib(d):
        economy = pd.to_numeric(d.economy, errors="coerce").fillna(0)
        return 2*d.runs/50 + 1.5*d.strike_rate/100 + 3*d.wickets + 20/(economy+1)
    fit_models("cricket", features, contrib, df)


if __name__ == "__main__":
    train_football()
    train_basketball()
    train_cricket()
    print("All sports models trained successfully.")
