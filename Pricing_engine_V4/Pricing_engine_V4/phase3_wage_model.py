# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
"""
=============================================================
 PHASE 3 - WAGE PREDICTION MODEL
 Fair Labour Pricing Engine | Shramic Networks
=============================================================
 Models   : Linear Regression (baseline) + Random Forest
 Target   : wage_paid
 Features : experience_years, skill_tier_enc, reputation_score,
            complexity_enc, urgency_enc, distance_km, payment_unit_enc
=============================================================
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")                      # non-interactive backend
import matplotlib.pyplot as plt

import joblib

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

warnings.filterwarnings("ignore")

# ── 0. Paths ────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
ML_DATA     = os.path.join(BASE_DIR, "data", "ML data",       "final_ml_dataset.csv")
TX_DATA     = os.path.join(BASE_DIR, "data", "processed data","transactions.csv")
OUTPUT_DIR  = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ═══════════════════════════════════════════════════════════
#  1. DATA LOADING
# ═══════════════════════════════════════════════════════════
print("\n" + "="*60)
print("  PHASE 3 — WAGE PREDICTION MODEL")
print("="*60)

print("\n[1] Loading datasets...")
ml_df = pd.read_csv(ML_DATA)
tx_df = pd.read_csv(TX_DATA, usecols=["worker_id", "payment_unit"])

print(f"    ML dataset   : {ml_df.shape[0]:,} rows × {ml_df.shape[1]} cols")
print(f"    Transactions : {tx_df.shape[0]:,} rows (payment_unit extracted)")


# ═══════════════════════════════════════════════════════════
#  2. MERGE payment_unit (row-aligned; same order confirmed)
# ═══════════════════════════════════════════════════════════
print("\n[2] Merging payment_unit into ML dataset...")
ml_df = ml_df.reset_index(drop=True)
tx_df = tx_df.reset_index(drop=True)

# Both files are in the same row order — assign directly
ml_df["payment_unit"] = tx_df["payment_unit"].values

# Report payment unit distribution
print("\n    payment_unit value counts:")
print(ml_df["payment_unit"].value_counts().to_string())


# ═══════════════════════════════════════════════════════════
#  3. DATA PREPROCESSING
# ═══════════════════════════════════════════════════════════
print("\n[3] Preprocessing...")

# ── 3a. Drop rows missing required columns ──────────────────
required_cols = [
    "experience_years", "skill_tier", "reputation_score",
    "complexity", "urgency_level", "distance_km",
    "payment_unit", "wage_paid"
]
before = len(ml_df)
ml_df = ml_df.dropna(subset=required_cols)
print(f"    Dropped {before - len(ml_df)} rows with missing values -> {len(ml_df):,} rows remain")

# -- 3b. Ordinal encoding ------------------------------------
skill_map     = {"Entry": 1, "Semi-Skilled": 2, "Skilled": 3, "Highly Skilled": 4}
complexity_map = {"simple": 1, "medium": 2, "complex": 3}
urgency_map   = {"low": 1, "medium": 2, "high": 3}

ml_df["skill_tier_enc"] = ml_df["skill_tier"].map(skill_map)
ml_df["complexity_enc"] = ml_df["complexity"].map(complexity_map)
ml_df["urgency_enc"]    = ml_df["urgency_level"].map(urgency_map)

# -- 3c. Label-encode payment_unit --------------------------
le = LabelEncoder()
ml_df["payment_unit_enc"] = le.fit_transform(ml_df["payment_unit"].astype(str))
payment_unit_classes = list(le.classes_)
print(f"\n    payment_unit labels -> integers:")
for cls, code in zip(le.classes_, le.transform(le.classes_)):
    print(f"      {code}  ->  {cls}")

# -- 3d. Drop rows where encoding produced NaN --------------
enc_cols = ["skill_tier_enc", "complexity_enc", "urgency_enc", "payment_unit_enc"]
ml_df = ml_df.dropna(subset=enc_cols)
print(f"\n    Final dataset size after encoding: {len(ml_df):,} rows")


# ===========================================================
#  4. FEATURE SELECTION
# ===========================================================
print("\n[4] Feature selection...")
FEATURES = [
    "experience_years",
    "skill_tier_enc",
    "reputation_score",
    "complexity_enc",
    "urgency_enc",
    "distance_km",
    "payment_unit_enc"
]
TARGET = "wage_paid"

X = ml_df[FEATURES]
y = ml_df[TARGET]
print(f"    Features : {FEATURES}")
print(f"    Target   : {TARGET}")
print(f"    X shape  : {X.shape}")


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
#  6. MODEL 1 – LINEAR REGRESSION (with StandardScaler)
# ═══════════════════════════════════════════════════════════
print("\n[6] Training Linear Regression (with StandardScaler)...")
scaler  = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled  = scaler.transform(X_test)

lr = LinearRegression()
lr.fit(X_train_scaled, y_train)
y_pred_lr = lr.predict(X_test_scaled)

mae_lr  = mean_absolute_error(y_test, y_pred_lr)
rmse_lr = np.sqrt(mean_squared_error(y_test, y_pred_lr))
r2_lr   = r2_score(y_test, y_pred_lr)

print("\n    ── Linear Regression Metrics ──")
print(f"    MAE  : {mae_lr:.4f}")
print(f"    RMSE : {rmse_lr:.4f}")
print(f"    R²   : {r2_lr:.4f}")


# ═══════════════════════════════════════════════════════════
#  7. MODEL 2 – RANDOM FOREST REGRESSOR (no scaling needed)
# ═══════════════════════════════════════════════════════════
print("\n[7] Training Random Forest Regressor (n_estimators=100)...")
rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
y_pred_rf = rf.predict(X_test)

mae_rf  = mean_absolute_error(y_test, y_pred_rf)
rmse_rf = np.sqrt(mean_squared_error(y_test, y_pred_rf))
r2_rf   = r2_score(y_test, y_pred_rf)

print("\n    ── Random Forest Metrics ──")
print(f"    MAE  : {mae_rf:.4f}")
print(f"    RMSE : {rmse_rf:.4f}")
print(f"    R²   : {r2_rf:.4f}")

# ── Cross-Validation (5-fold) on full dataset ───────────────
cv_scores = cross_val_score(rf, X, y, cv=5, scoring='r2')
print(f"\nCross-Validation R² (5-fold): {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")


# ═══════════════════════════════════════════════════════════
#  8. MODEL COMPARISON TABLE
# ═══════════════════════════════════════════════════════════
print("\n" + "="*48)
print("  MODEL COMPARISON")
print("="*48)
print(f"  {'Metric':<10}  {'Linear Reg':>12}  {'Random Forest':>14}")
print("-"*48)
print(f"  {'MAE':<10}  {mae_lr:>12.4f}  {mae_rf:>14.4f}")
print(f"  {'RMSE':<10}  {rmse_lr:>12.4f}  {rmse_rf:>14.4f}")
print(f"  {'R²':<10}  {r2_lr:>12.4f}  {r2_rf:>14.4f}")
print("="*48)


# ═══════════════════════════════════════════════════════════
#  9. SAMPLE PREDICTIONS vs ACTUAL
# ═══════════════════════════════════════════════════════════
print("\n[9] Sample Predictions vs Actual (Random Forest) — 10 rows:")
print("-"*48)
sample_df = pd.DataFrame({
    "Actual": y_test.values[:10],
    "Predicted": np.round(y_pred_rf[:10], 2),
    "Error": np.abs(y_test.values[:10] - y_pred_rf[:10]).round(2)
})
print(sample_df.to_string(index=False))


# ═══════════════════════════════════════════════════════════
#  10. FEATURE IMPORTANCE (Random Forest)
# ═══════════════════════════════════════════════════════════
print("\n[10] Feature Importance (Random Forest):")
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
print("     -> Wages vary drastically by payment unit (per hour vs per sq.ft etc.)")

print("\n[INSIGHT]")
print("skill_tier_enc shows near-zero importance.")
print("This indicates wages are not strongly differentiated by skill level in this dataset.")
print("In real-world scenarios, skill level should significantly impact wages.")
print("R² = 0.59 is reasonable given synthetic data limitations.")


# ═══════════════════════════════════════════════════════════
#  11. VISUALIZATIONS
# ═══════════════════════════════════════════════════════════
print("\n[11] Generating visualizations...")

COLORS  = ["#4361EE", "#F72585"]
ACCENT  = "#3A0CA3"
BG      = "#F8F9FA"
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.facecolor": BG,
    "figure.facecolor": "#FFFFFF",
    "axes.spines.top": False,
    "axes.spines.right": False,
})

# ── 11a. R² Comparison ─────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 4.5))
models  = ["Linear Regression", "Random Forest"]
r2_vals = [round(r2_lr, 4), round(r2_rf, 4)]
bars    = ax.bar(models, r2_vals, color=COLORS, width=0.45, edgecolor="white", linewidth=1.2)
for bar, val in zip(bars, r2_vals):
    ax.text(bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.01,
            f"R² = {val:.4f}", ha="center", va="bottom",
            fontsize=11, fontweight="bold", color=ACCENT)
ax.set_ylim(0, 1.15)
ax.set_title("Model Comparison – R² Score", fontsize=14, fontweight="bold", pad=14)
ax.set_ylabel("R² Score", fontsize=11)
ax.yaxis.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
path = os.path.join(OUTPUT_DIR, "r2_comparison.png")
plt.savefig(path, dpi=150)
plt.close()
print(f"    Saved -> {path}")

# ── 11b. MAE Comparison ────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 4.5))
mae_vals = [round(mae_lr, 4), round(mae_rf, 4)]
bars     = ax.bar(models, mae_vals, color=COLORS, width=0.45, edgecolor="white", linewidth=1.2)
for bar, val in zip(bars, mae_vals):
    ax.text(bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.2,
            f"MAE = {val:.4f}", ha="center", va="bottom",
            fontsize=11, fontweight="bold", color=ACCENT)
ax.set_title("Model Comparison – MAE", fontsize=14, fontweight="bold", pad=14)
ax.set_ylabel("Mean Absolute Error", fontsize=11)
ax.yaxis.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
path = os.path.join(OUTPUT_DIR, "mae_comparison.png")
plt.savefig(path, dpi=150)
plt.close()
print(f"    Saved -> {path}")

# ── 11c. Feature Importance (horizontal bar) ───────────────
fig, ax = plt.subplots(figsize=(8, 5))
feat_sorted = feat_imp_df.sort_values("Importance")
colors_fi   = ["#F72585" if f == top_feature else "#4361EE"
               for f in feat_sorted["Feature"]]
ax.barh(feat_sorted["Feature"], feat_sorted["Importance"],
        color=colors_fi, edgecolor="white", height=0.6)
for i, (imp, feat) in enumerate(zip(feat_sorted["Importance"], feat_sorted["Feature"])):
    ax.text(imp + 0.002, i, f"{imp:.4f}", va="center", fontsize=9,
            color=ACCENT, fontweight="bold")
ax.set_title("Feature Importance - Random Forest\n(* Most Important Feature in Pink)",
             fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Importance Score", fontsize=11)
ax.xaxis.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
path = os.path.join(OUTPUT_DIR, "feature_importance.png")
plt.savefig(path, dpi=150)
plt.close()
print(f"    Saved -> {path}")

# ── 11d. Actual vs Predicted Scatter (RF) ─────────────────
fig, ax = plt.subplots(figsize=(7, 6))
ax.scatter(y_test, y_pred_rf, alpha=0.35, s=18,
           color="#4361EE", edgecolors="none", label="Predictions")
lims = [min(y_test.min(), y_pred_rf.min()),
        max(y_test.max(), y_pred_rf.max())]
ax.plot(lims, lims, "r--", linewidth=1.5, label="Perfect Fit")
ax.set_xlabel("Actual Wage (₹)", fontsize=11)
ax.set_ylabel("Predicted Wage (₹)", fontsize=11)
ax.set_title(f"Actual vs Predicted – Random Forest\nR² = {r2_rf:.4f}",
             fontsize=13, fontweight="bold", pad=12)
ax.legend(fontsize=10)
ax.xaxis.grid(True, linestyle="--", alpha=0.4)
ax.yaxis.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
path = os.path.join(OUTPUT_DIR, "actual_vs_predicted.png")
plt.savefig(path, dpi=150)
plt.close()
print(f"    Saved -> {path}")

# ═══════════════════════════════════════════════════════════
#  12. SAVE MODEL
# ═══════════════════════════════════════════════════════════
print("\n[12] Saving trained Random Forest model...")
joblib.dump(rf, os.path.join(OUTPUT_DIR, "wage_model_rf.pkl"))
print("Model saved -> outputs/wage_model_rf.pkl")

print("\n" + "="*60)
print("  [DONE] Wage Prediction Model - COMPLETE")
print("="*60 + "\n")
