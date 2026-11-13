import json
import joblib
import os
import pandas as pd

# TEAM_3 directory is parent of src/
TEAM3_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ARTIFACT_DIR = os.path.join(TEAM3_DIR, "artifacts")

_PIPE = None
_FEATURES = None
_CITIES = None
_STATE_ACF = None
_CITY_FEATURES = None

GA_ACF_NATIONAL = 0.9501  # Georgia on national scale (from CC database)
ATLANTA_ACF = 0.9501 # Atlanta on national scale (from our model)




def _load_assets():
    """Load artifacts once and cache in memory."""
    global _PIPE, _FEATURES, _CITIES, _STATE_ACF, _CITY_FEATURES

    if _PIPE is None:
        _PIPE = joblib.load(os.path.join(ARTIFACT_DIR, "acf_rf_pipeline.joblib"))

    if _FEATURES is None:
        with open(os.path.join(ARTIFACT_DIR, "acf_selected_features.json"), "r") as f:
            _FEATURES = json.load(f)

    if _CITIES is None:
        with open(os.path.join(ARTIFACT_DIR, "acf_training_cities.json"), "r") as f:
            _CITIES = set(json.load(f))

    if _STATE_ACF is None:
        with open(os.path.join(ARTIFACT_DIR, "state_acf_fallback.json"), "r") as f:
            raw = json.load(f)
            # Normalize to Atlanta = 1.0
            _STATE_ACF = {k: v / GA_ACF_NATIONAL for k, v in raw.items()}
    
    if _CITY_FEATURES is None:
        path = os.path.join(ARTIFACT_DIR, "acf_city_features.csv")
        if os.path.exists(path):
            df = pd.read_csv(path)
            _CITY_FEATURES = {
                row["city_upper"]: {k: row[k] for k in _FEATURES}
                for _, row in df.iterrows()
            }


def predict_acf(features_row: dict, city: str | None = None, state: str | None = None) -> dict:
    """
    Predict ACF using Team 3 Random Forest pipeline.
    Output is normalized so Atlanta = 1.0.

    Fallback tiers:
        0. Atlanta baseline (ACF = 1.0)
        1. Model prediction (auto-lookup city features if needed)
        2. State-level ACF (if no city feature data available)
        3. Default (ACF = 1.0)

    Parameters
    ----------
    features_row : dict
        Dict containing some/all of the selected feature keys.
        Missing values are handled by the pipeline's imputer.
    city : str | None
        Optional city name — used for feature auto-lookup and confidence.
    state : str | None
        Optional state abbreviation (e.g., "TX") for fallback.

    Returns
    -------
    dict
        {acf, confidence, covered_city, acf_source, model_version}
    """
    _load_assets()

    # Tier 0: Atlanta is the baseline - always 1.0
    if city and isinstance(city, str) and city.upper().strip() == "ATLANTA":
        return {
            "acf": 1.0,
            "confidence": "high",
            "covered_city": True,
            "acf_source": "baseline",
            "model_version": "team3_acf_rf_v1",
        }
    
    # Auto-lookup city features if not provided (only for training cities)
    if not any(features_row.get(k) is not None for k in _FEATURES):
        if city and isinstance(city, str) and _CITY_FEATURES:
            city_key = city.upper().strip()
            # Only use model for cities it was trained on
            city_is_trained = any(city_key == tc.upper() for tc in _CITIES)
            if city_key in _CITY_FEATURES and city_is_trained:
                features_row = _CITY_FEATURES[city_key]

    # Check if we have feature data
    has_features = any(features_row.get(k) is not None for k in _FEATURES)

    if has_features:
        # Tier 1: Model prediction
        X = pd.DataFrame([{k: features_row.get(k) for k in _FEATURES}])
        raw_acf = float(_PIPE.predict(X)[0])
        acf = raw_acf / ATLANTA_ACF
        covered = (city in _CITIES) if city else None
        confidence = "high" if covered else "medium"
        source = "model"
    elif state and state.upper() in _STATE_ACF:
        # Tier 2: State-level fallback
        acf = _STATE_ACF[state.upper()]
        covered = False
        confidence = "low"
        source = "state_fallback"
    else:
        # Tier 3: No data available
        acf = 1.0
        covered = False
        confidence = "none"
        source = "default"

    return {
        "acf": acf,
        "confidence": confidence,
        "covered_city": covered,
        "acf_source": source,
        "model_version": "team3_acf_rf_v1",
    }