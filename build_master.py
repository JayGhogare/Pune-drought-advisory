import pandas as pd

# 1. Load existing taluka dataset and new GEE village export
taluka_df = pd.read_csv("Pune_Taluka_Labeled_Drought_2001_2026.csv")
tal_base = (
    taluka_df.groupby("SUB_DIST")[["rainfall_baseline_mean", "soil_baseline_mean", "ndvi_baseline_mean"]]
    .first()
    .reset_index()
)

vil_df = pd.read_csv("Pune_Villages_Climate_Export.csv")
vil_df["SUB_DIST"] = vil_df["SUB_DIST"].astype(str).str.upper().str.strip()

# Map new LGD name RAJGAD -> VELHE to match existing model & app.py
vil_df["SUB_DIST"] = vil_df["SUB_DIST"].replace({"RAJGAD": "VELHE"})

# 2. Merge and compute local micro-climate adjustment factors
merged = vil_df.merge(tal_base, on="SUB_DIST", how="inner")
merged["rain_ratio"] = (merged["village_rain_mean"] / merged["rainfall_baseline_mean"]).fillna(1.0).clip(0.55, 1.65).round(3)
merged["soil_diff"] = (merged["village_soil_mean"] - merged["soil_baseline_mean"]).fillna(0.0).clip(-0.10, 0.10).round(4)
merged["ndvi_diff"] = (merged["village_ndvi_mean"] - merged["ndvi_baseline_mean"]).fillna(0.0).clip(-0.20, 0.20).round(4)

# 3. Clean Marathi fallback if blank and save master lookup CSV
merged["village_mr"] = merged["village_mr"].fillna(merged["village_en"])
final = (
    merged[["SUB_DIST", "Village LGD Code", "village_en", "village_mr", "lat", "lon", "rain_ratio", "soil_diff", "ndvi_diff"]]
    .drop_duplicates(subset=["SUB_DIST", "village_en"])
    .sort_values(["SUB_DIST", "village_en"])
)

final.to_csv("pune_villages_master.csv", index=False)
print(f"Success! Saved pune_villages_master.csv with {len(final)} villages across {final['SUB_DIST'].nunique()} talukas.")
