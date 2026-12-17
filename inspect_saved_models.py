"""Inspect saved scikit-learn model artifacts without retraining them."""
from pathlib import Path
import json
import joblib

ROOT = Path(__file__).resolve().parent
MODELS = ROOT / "models"

metadata_path = MODELS / "model_metadata.json"
if metadata_path.exists():
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    print("FEATURES:")
    for feature in metadata.get("features", []):
        print(" -", feature)
    print("\nTARGET:", metadata.get("target"))
    print("WARNING:", metadata.get("warning"))

for path in sorted(MODELS.glob("*.joblib")):
    print("\n" + "=" * 70)
    print("MODEL FILE:", path.name)
    try:
        pipeline = joblib.load(path)
        print("Loaded object:", type(pipeline).__name__)
        if hasattr(pipeline, "steps"):
            print("Pipeline steps:")
            for step_name, step_obj in pipeline.steps:
                print(f"  {step_name}: {type(step_obj).__name__}")
            estimator = pipeline.steps[-1][1]
        else:
            estimator = pipeline
        print("Estimator:", type(estimator).__name__)
        if hasattr(estimator, "classes_"):
            print("Classes:", estimator.classes_)
        if hasattr(estimator, "coef_"):
            print("Coefficients:", estimator.coef_)
        if hasattr(estimator, "feature_importances_"):
            print("Feature importances:", estimator.feature_importances_)
        if hasattr(pipeline, "n_features_in_"):
            print("Number of input features:", pipeline.n_features_in_)
    except Exception as exc:
        print("Could not load this artifact in the installed environment:")
        print(type(exc).__name__ + ":", exc)
        print("Check the scikit-learn and joblib versions used to create the artifact.")
