import pandas as pd
import numpy as np
import joblib
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score, mean_squared_error

# 1. Load labeled dataset
df = pd.read_csv("Pune_Taluka_Labeled_Drought_2001_2024.csv")
df["year"] = df["year"].astype(int)
df = df.sort_values(["SUB_DIST", "year"]).reset_index(drop=True)

# 2. Engineer Rolling 3-Year Climate Memory Features per Taluka
df["roll3_rain_z"] = df.groupby("SUB_DIST")["rainfall_zscore"].transform(lambda s: s.rolling(3, min_periods=1).mean())
df["roll3_soil_z"] = df.groupby("SUB_DIST")["soil_zscore"].transform(lambda s: s.rolling(3, min_periods=1).mean())
df["roll3_ndvi_z"] = df.groupby("SUB_DIST")["ndvi_zscore"].transform(lambda s: s.rolling(3, min_periods=1).mean())

# Features for Current / Scenario Drought Severity Classification
class_features = [
    "annual_rainfall_mm",
    "monsoon_rainfall_mm",
    "rainfall_percent_anomaly",
    "rainfall_zscore",
    "mean_ndvi",
    "ndvi_zscore",
    "soil_moisture_top28cm",
    "soil_zscore"
]

# Features for Next-Year Trend Forecasting (includes 3-year rolling memory + baseline)
forecast_features = class_features + [
    "rainfall_baseline_mean",
    "roll3_rain_z",
    "roll3_soil_z",
    "roll3_ndvi_z"
]

# Verify Out-of-Sample Severity Classification Accuracy (Train <=2010, Test 2011-2024)
train_cls = df[df["year"] <= 2010]
test_cls = df[df["year"] > 2010]

clf = RandomForestClassifier(n_estimators=150, random_state=42)
clf.fit(train_cls[class_features], train_cls["drought_level"])
test_acc = accuracy_score(test_cls["drought_level"], clf.predict(test_cls[class_features]))
print(f"Out-of-Sample Drought Severity Classifier Accuracy (2011-2024): {test_acc*100:.1f}%")

# Retrain Final Classifier on Full 2001-2024 Dataset (all 336 rows)
clf.fit(df[class_features], df["drought_level"])

# Train Next-Year Trend Forecasters on Full Dataset (2001-2023 -> predicts next year)
df["target_next_zscore"] = df.groupby("SUB_DIST")["rainfall_zscore"].shift(-1)
df_fc = df.dropna(subset=["target_next_zscore"]).reset_index(drop=True)

ridge = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
rf = RandomForestRegressor(n_estimators=150, max_depth=5, random_state=42)

ridge.fit(df_fc[forecast_features], df_fc["target_next_zscore"])
rf.fit(df_fc[forecast_features], df_fc["target_next_zscore"])

label_map = {0: "Low / No Drought", 1: "Moderate Drought", 2: "High Drought"}

joblib.dump({
    "classifier": clf,
    "ridge_forecaster": ridge,
    "rf_forecaster": rf,
    "class_features": class_features,
    "forecast_features": forecast_features,
    "label_map": label_map,
    "talukas": sorted(df["SUB_DIST"].unique().tolist())
}, "drought_model.joblib")

print("Upgraded 'drought_model.joblib' saved successfully!")
