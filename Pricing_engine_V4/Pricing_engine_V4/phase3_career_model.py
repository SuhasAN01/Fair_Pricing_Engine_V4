# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
"""
=============================================================
 PHASE 3 - CAREER PROGRESSION MODEL
 Fair Labour Pricing Engine | Shramic Networks
=============================================================
 Model  : Random Forest Regressor
 Task   : Predict future wage (wage_at_end) for a worker
 Features : wage_at_start, experience_years, skill_tier_enc,
            duration_days
=============================================================
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import joblib

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

warnings.filterwarnings("ignore")

# ── 0. Paths ────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
HISTORY_CSV = os.path.join(BASE_DIR, "data", "processed data", "worker_history_final.csv")
WORKERS_CSV = os.path.join(BASE_DIR, "data", "processed data", "workers_final.csv")
OUTPUT_DIR  = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ═══════════════════════════════════════════════════════════
#  1. DATA LOADING
# ═══════════════════════════════════════════════════════════
print("\n" + "="*60)
print("  PHASE 3 — CAREER PROGRESSION MODEL")
print("="*60)

print("\n[1] Loading datasets...")
history_df = pd.read_csv(HISTORY_CSV, parse_dates=["start_date", "end_date"])
workers_df = pd.read_csv(
    WORKERS_CSV,
    usecols=["id", "experience_years", "skill_tier"]
).rename(columns={"id": "worker_id"})

print(f"    worker_history : {history_df.shape[0]:,} rows × {history_df.shape[1]} cols")
print(f"    workers        : {workers_df.shape[0]:,} rows  (experience_years + skill_tier)")


# ═══════════════════════════════════════════════════════════
#  2. JOIN — add experience_years & skill_tier via worker_id
# ═══════════════════════════════════════════════════════════
print("\n[2] Joining worker attributes to history...")
df = history_df.merge(workers_df, on="worker_id", how="left")
print(f"    After join: {df.shape[0]:,} rows × {df.shape[1]} cols")


# ═══════════════════════════════════════════════════════════
#  3. FEATURE ENGINEERING
# ═══════════════════════════════════════════════════════════
print("\n[3] Feature engineering...")

# ── 3a. duration_days ───────────────────────────────────────
df["duration_days"] = (df["end_date"] - df["start_date"]).dt.days
print(f"    duration_days — min: {df['duration_days'].min()}  "
      f"max: {df['duration_days'].max()}  "
      f"mean: {df['duration_days'].mean():.1f}")

# ── 3b. Ordinal encode skill_tier ───────────────────────────
skill_map = {"Entry": 1, "Semi-Skilled": 2, "Skilled": 3, "Highly Skilled": 4}
df["skill_tier_enc"] = df["skill_tier"].map(skill_map)

# ── 3c. Drop rows with NaN in target or features ────────────
required_cols = [
    "wage_at_start", "experience_years",
    "skill_tier_enc", "duration_days", "wage_at_end"
]
before = len(df)
df = df.dropna(subset=required_cols)
print(f"    Dropped {before - len(df)} rows with missing values → {len(df):,} rows remain")


# ═══════════════════════════════════════════════════════════
#  4. FEATURE SELECTION
# ═══════════════════════════════════════════════════════════
print("\n[4] Feature selection...")

# NOTE: High R² is expected because wage_at_start has very high correlation
# with wage_at_end in synthetic data. This model may overfit and not represent
# true career progression.

# Secondary target: wage_growth (removes data-leak concern for the second model)
df["wage_growth"] = df["wage_at_end"] - df["wage_at_start"]

FEATURES = ["wage_at_start", "experience_years", "skill_tier_enc", "duration_days"]
TARGET   = "wage_at_end"

X = df[FEATURES]
y = df[TARGET]
print(f"    Features : {FEATURES}")
print(f"    Target   : {TARGET}")
print(f"    X shape  : {X.shape}")

# Target statistics
print(f"\n    wage_at_end  — min: {y.min():.2f}  "
      f"max: {y.max():.2f}  "
      f"mean: {y.mean():.2f}")


# ═══════════════════════════════════════════════════════════
#  5. TRAIN-TEST SPLIT
# ═══════════════════════════════════════════════════════════
print("\n[5] Splitting data 80/20 (random_state=42)...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
print(f"    Train : {X_train.shape[0]:,} rows")
print(f"    Test  : {X_test.shape[0]:,} rows")


# ═══════════════════════════════════════════════════════════
#  6. MODEL – RANDOM FOREST REGRESSOR
# ═══════════════════════════════════════════════════════════
print("\n[6] Training Random Forest Regressor (n_estimators=100)...")
rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
y_pred = rf.predict(X_test)


# ═══════════════════════════════════════════════════════════
#  7. EVALUATION
# ═══════════════════════════════════════════════════════════
mae  = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2   = r2_score(y_test, y_pred)

print("\n" + "="*48)
print("  CAREER PROGRESSION MODEL — EVALUATION")
print("="*48)
print("  [Model A] Target: wage_at_end")
print(f"  MAE  : {mae:.4f}")
print(f"  RMSE : {rmse:.4f}")
print(f"  R²   : {r2:.4f}")
print("="*48)

# ── Cross-Validation for Model A (wage_at_end) ────────────
cv_scores_a = cross_val_score(rf, X, y, cv=5, scoring='r2')
print(f"\nCross-Validation R² [wage_at_end] (5-fold): {cv_scores_a.mean():.4f} ± {cv_scores_a.std():.4f}")

# ═══════════════════════════════════════════════════════════
#  6b. MODEL B – RANDOM FOREST ON wage_growth (avoids data leak)
# ═══════════════════════════════════════════════════════════
print("\n[6b] Training Model B: Random Forest on wage_growth (realistic target)...")
y_growth = df["wage_growth"]
X_train_g, X_test_g, y_train_g, y_test_g = train_test_split(
    X, y_growth, test_size=0.2, random_state=42
)

rf2 = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
rf2.fit(X_train_g, y_train_g)
y_pred_g = rf2.predict(X_test_g)

mae_g  = mean_absolute_error(y_test_g, y_pred_g)
rmse_g = np.sqrt(mean_squared_error(y_test_g, y_pred_g))
r2_g   = r2_score(y_test_g, y_pred_g)

print("\n" + "="*48)
print("  [Model B] Target: wage_growth (wage_at_end - wage_at_start)")
print(f"  MAE  : {mae_g:.4f}")
print(f"  RMSE : {rmse_g:.4f}")
print(f"  R²   : {r2_g:.4f}")
print("="*48)

# ── Cross-Validation for Model B (wage_growth) ────────────
cv_scores_b = cross_val_score(rf2, X, y_growth, cv=5, scoring='r2')
print(f"\nCross-Validation R² [wage_growth] (5-fold): {cv_scores_b.mean():.4f} ± {cv_scores_b.std():.4f}")

# ── Sample predictions ──────────────────────────────────────
print("\n[7] Sample Predictions vs Actual (10 rows):")
print("-"*48)
sample_df = pd.DataFrame({
    "Actual": y_test.values[:10],
    "Predicted": np.round(y_pred[:10], 2),
    "Error": np.abs(y_test.values[:10] - y_pred[:10]).round(2)
})
print(sample_df.to_string(index=False))


# ═══════════════════════════════════════════════════════════
#  8. FEATURE IMPORTANCE
# ═══════════════════════════════════════════════════════════
print("\n[8] Feature Importance (Random Forest):")
print("-"*48)
importances = rf.feature_importances_
feat_imp_df = pd.DataFrame({
    "Feature":    FEATURES,
    "Importance": importances
}).sort_values("Importance", ascending=False)

for _, row in feat_imp_df.iterrows():
    bar = "|" * int(row["Importance"] * 50)
    print(f"  {row['Feature']:<22} {row['Importance']:.4f}  {bar}")

top_feature = feat_imp_df.iloc[0]["Feature"]
top_value   = feat_imp_df.iloc[0]["Importance"]
print(f"\n  [TOP] Most Important Feature: '{top_feature}' ({top_value:.4f})")


# ═══════════════════════════════════════════════════════════
#  9. VISUALIZATION – Feature Importance
# ═══════════════════════════════════════════════════════════
print("\n[9] Generating visualization...")

BG     = "#F8F9FA"
ACCENT = "#3A0CA3"
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.facecolor": BG,
    "figure.facecolor": "#FFFFFF",
    "axes.spines.top": False,
    "axes.spines.right": False,
})

feat_sorted = feat_imp_df.sort_values("Importance")
colors_fi   = ["#F72585" if f == top_feature else "#4361EE"
               for f in feat_sorted["Feature"]]

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.barh(feat_sorted["Feature"], feat_sorted["Importance"],
        color=colors_fi, edgecolor="white", height=0.55)
for i, imp in enumerate(feat_sorted["Importance"]):
    ax.text(imp + 0.002, i, f"{imp:.4f}", va="center",
            fontsize=10, color=ACCENT, fontweight="bold")

ax.set_title(
    f"Career Progression Model - Feature Importance\n"
    f"R2 = {r2:.4f}  |  Top Feature: {top_feature} (in Pink)",
    fontsize=12, fontweight="bold", pad=12
)
ax.set_xlabel("Importance Score", fontsize=11)
ax.xaxis.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()

path = os.path.join(OUTPUT_DIR, "career_feature_importance.png")
plt.savefig(path, dpi=150)
plt.close()
print(f"    Saved -> {path}")

# ═══════════════════════════════════════════════════════════
#  10. SAVE MODEL
# ═══════════════════════════════════════════════════════════
print("\n[10] Saving trained Random Forest model (wage_at_end)...")
joblib.dump(rf, os.path.join(OUTPUT_DIR, "career_model_rf.pkl"))
print("Model saved -> outputs/career_model_rf.pkl")

print("\n" + "="*60)
print("  [DONE] Career Progression Model - COMPLETE")
print("="*60 + "\n")
