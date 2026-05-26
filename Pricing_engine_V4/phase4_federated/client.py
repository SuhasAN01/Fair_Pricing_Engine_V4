import os
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

# ==============================
# CONFIG
# ==============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "client_data")

FEATURES = [
    "experience_years",
    "skill_tier_enc",
    "reputation_score",
    "complexity_enc",
    "urgency_enc",
    "distance_km"   
]

TARGET = "wage_paid"


# ==============================
# CLIENT TRAIN FUNCTION
# ==============================
def train_client(client_id):
    print(f"\n[CLIENT {client_id}] Loading data...")

    path = os.path.join(DATA_DIR, f"client_{client_id}_wage.csv")
    df = pd.read_csv(path)

    print(f"Data shape: {df.shape}")

    # ==============================
    # 🔥 PREPROCESSING (FIX)
    # ==============================

    # Encode skill_tier
    skill_map = {"Entry": 1, "Semi-Skilled": 2, "Skilled": 3, "Highly Skilled": 4}
    df["skill_tier_enc"] = df["skill_tier"].map(skill_map)

    # Encode complexity
    complexity_map = {"simple": 1, "medium": 2, "complex": 3}
    df["complexity_enc"] = df["complexity"].map(complexity_map)

    # Encode urgency
    urgency_map = {"low": 1, "medium": 2, "high": 3}
    df["urgency_enc"] = df["urgency_level"].map(urgency_map)

   
   

    # ==============================
    # CLEAN DATA
    # ==============================
    df = df.dropna()

    X = df[FEATURES]
    y = df[TARGET]

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Train model
    model = RandomForestRegressor(n_estimators=50, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)

    print(f"[CLIENT {client_id}] Done training")

    return preds, y_test.values

# ==============================
# RUN ALL CLIENTS
# ==============================
def run_all_clients():
    all_preds = []
    all_actuals = []

    for client_id in [1, 2, 3]:
        preds, actuals = train_client(client_id)
        all_preds.append(preds)
        all_actuals.append(actuals)

    return all_preds, all_actuals


if __name__ == "__main__":
    preds, actuals = run_all_clients()
    print("\nAll clients executed successfully")