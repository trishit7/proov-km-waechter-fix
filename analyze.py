# analyze.py
# Breakdown-risk analysis for Vossberg Mobility fleet.
#
# Key finding: km_since_service (how close to the next service the car already is) is by far
# the strongest predictor of breakdown (Cohen's d = 1.06, LARGE effect). avg_daily_km and
# load_factor are medium-strength predictors. Odometer (total mileage) and age_years are
# negligible — the "older/higher-mileage cars break more" assumption is NOT supported by this data.

import pandas as pd

# ---------------------------------------------------------------------------
# Step 1 — Load and inspect
# ---------------------------------------------------------------------------
df = pd.read_csv("fleet_history.csv")

print("=== fleet_history.csv ===")
print(f"Rows: {len(df)}  |  Broke down: {df['broke_down'].sum()}  |  Did not: {(df['broke_down']==0).sum()}")
print()

# ---------------------------------------------------------------------------
# Step 2 — Compare groups column by column with Cohen's d
#
# Cohen's d measures how well a column separates the two groups, in units of
# pooled standard deviation.  |d| > 0.8 = large, 0.5–0.8 = medium, < 0.2 = negligible.
# We follow the data, not the assumption: age and total mileage turn out to be noise.
# ---------------------------------------------------------------------------
import math

features = ["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]

print("=== Group separation (Cohen's d) ===")
print(f"{'column':<22}  {'mean broken':>12}  {'mean ok':>8}  {'diff':>7}  {'|d|':>6}  signal")
print("-" * 72)

cohens_d: dict[str, float] = {}
for col in features:
    g1 = df[df["broke_down"] == 1][col]
    g0 = df[df["broke_down"] == 0][col]
    pooled = math.sqrt(
        ((len(g1) - 1) * g1.std() ** 2 + (len(g0) - 1) * g0.std() ** 2)
        / (len(g1) + len(g0) - 2)
    )
    d = (g1.mean() - g0.mean()) / pooled
    cohens_d[col] = abs(d)
    label = "LARGE" if abs(d) > 0.8 else ("MEDIUM" if abs(d) > 0.5 else ("SMALL" if abs(d) > 0.2 else "negligible"))
    diff_pct = (g1.mean() - g0.mean()) / g0.mean() * 100
    print(f"{col:<22}  {g1.mean():>12.1f}  {g0.mean():>8.1f}  {diff_pct:>+6.1f}%  {abs(d):>6.3f}  {label}")

print()
print("Conclusion: km_since_service is a LARGE-effect predictor.")
print("avg_daily_km and load_factor are MEDIUM predictors.")
print("odometer_km and age_years are negligible — total mileage / age do NOT predict breakdown here.")
print()

# ---------------------------------------------------------------------------
# Step 3 — Build a simple risk score (0–100) from the three signal columns.
#
# Method:
#   a) Min-max scale each signal column to [0, 1] so units are comparable.
#   b) Weight each by its Cohen's d (normalised so they sum to 1.0).
#   c) Multiply by 100 → score in [0, 100].
#
# No machine learning; this is a transparent, auditable formula.
# ---------------------------------------------------------------------------
SIGNAL_COLS = ["km_since_service", "avg_daily_km", "load_factor"]

# Normalise Cohen's d weights so they sum to 1
raw_weights = {col: cohens_d[col] for col in SIGNAL_COLS}
total_w = sum(raw_weights.values())
weights = {col: w / total_w for col, w in raw_weights.items()}

print("=== Risk-score weights (proportional to Cohen's d) ===")
for col, w in weights.items():
    print(f"  {col:<22}  {w:.3f}  ({w*100:.1f}%)")
print()

# Min-max scale each column across the whole fleet
scored = df.copy()
for col in SIGNAL_COLS:
    col_min = scored[col].min()
    col_max = scored[col].max()
    scored[f"_{col}_scaled"] = (scored[col] - col_min) / (col_max - col_min)

# Weighted sum → score 0–100
scored["risk_score"] = sum(
    scored[f"_{col}_scaled"] * weights[col] for col in SIGNAL_COLS
) * 100

# ---------------------------------------------------------------------------
# Step 4 — Rank by risk and print the top 10
# ---------------------------------------------------------------------------
top10 = (
    scored[["car_id", "km_since_service", "avg_daily_km", "load_factor", "risk_score", "broke_down"]]
    .sort_values("risk_score", ascending=False)
    .head(10)
    .reset_index(drop=True)
)
top10.index += 1   # rank from 1

print("=== Top 10 cars by breakdown risk ===")
print(f"{'rank':<5}  {'car_id':<10}  {'km_since_svc':>13}  {'avg_daily_km':>13}  {'load':>6}  {'score':>6}  {'broke?':>7}")
print("-" * 70)
for rank, row in top10.iterrows():
    flag = "YES" if row["broke_down"] == 1 else "-"
    print(
        f"{rank:<5}  {row['car_id']:<10}  {row['km_since_service']:>13,.0f}  "
        f"{row['avg_daily_km']:>13,.0f}  {row['load_factor']:>6.2f}  "
        f"{row['risk_score']:>6.1f}  {flag:>7}"
    )
print()
print(f"Of the top 10 highest-risk cars, {top10['broke_down'].sum():.0f} actually broke down.")
print(f"Fleet baseline breakdown rate: {df['broke_down'].mean():.1%}  "
      f"(vs {top10['broke_down'].mean():.1%} in top-10 risk group)")
