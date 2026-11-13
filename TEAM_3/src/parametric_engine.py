"""
Parametric Cost Estimation Engine (v1)
Predicts baseline construction cost with low/mid/high ranges
using individual Random Forest tree percentiles.
"""

import json
import joblib
import os
import numpy as np
import pandas as pd

# Paths
# This file lives in TEAM_3/src/, so parent = TEAM_3/
TEAM3_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ARTIFACT_DIR = os.path.join(TEAM3_DIR, "artifacts")

# Cached globals
_PIPE = None
_FEATURES = None
_GLOBAL_DRIVERS = None

MODEL_VERSION = "team3_parametric_rf_v1"

def _load_assets():
    """Load saved pipeline and feature list once, cache in memory."""
    global _PIPE, _FEATURES, _GLOBAL_DRIVERS

    if _PIPE is None:
        _PIPE = joblib.load(
            os.path.join(ARTIFACT_DIR, "parametric_rf_pipeline.joblib")
        )

    if _FEATURES is None:
        with open(os.path.join(ARTIFACT_DIR, "parametric_features.json"), "r") as f:
            _FEATURES = json.load(f)

    if _GLOBAL_DRIVERS is None:
        with open(os.path.join(ARTIFACT_DIR, "parametric_feature_importances.json"), "r") as f:
            _GLOBAL_DRIVERS = json.load(f)

def predict_cost(project_inputs: dict, sq_ft: float = None, n_drivers: int = 5) -> dict:
    """
    Predict baseline construction cost with low/mid/high ranges.

    How it works:
        - The Random Forest has 200 trees
        - Each tree makes its own prediction
        - Low = 10th percentile across all trees
        - Mid = 50th percentile (median)
        - High = 90th percentile

    Parameters
    ----------
    project_inputs: dict
        Project attributes (type, project_category, cost_bin, etc.)
    sq_ft: float, optional
        User-provided square footage. If given, cost_per_sf = mid / sq_ft.
    n_drivers: int
        Number of top cost drivers to return (default 5).

    Returns
    -------
    dict
        {low, mid, high, cost_per_sf, model_version, estimate_class, confidence, top_drivers}
    """
    _load_assets()

    # Build input row — fill missing fields with defaults
    row = {}
    for feat in _FEATURES:
        if feat in project_inputs and project_inputs[feat] is not None:
            row[feat] = project_inputs[feat]
        elif feat == "project_description":
            row[feat] = ""
        else:
            row[feat] = 0

    X = pd.DataFrame([row])

    # Run through preprocessor (same for all trees)
    X_transformed = _PIPE.named_steps["preprocessor"].transform(X)

    # Get each tree's individual prediction
    tree_preds_log = np.array([
        tree.predict(X_transformed)[0]
        for tree in _PIPE.named_steps["model"].estimators_
    ])

    # Percentiles → low / mid / high
    low  = float(np.exp(np.percentile(tree_preds_log, 10)))
    mid  = float(np.exp(np.percentile(tree_preds_log, 50)))
    high = float(np.exp(np.percentile(tree_preds_log, 90)))

    # Cost per SF (user provides sqft, we just divide)
    cost_per_sf = round(mid / sq_ft, 2) if sq_ft else None

    # Confidence based on how much the trees agree
    spread = (high - low) / mid if mid > 0 else 999
    if spread < 0.40:
        confidence = "high"
    elif spread < 0.80:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        "low": round(low, 2),
        "mid": round(mid, 2),
        "high": round(high, 2),
        "cost_per_sf": cost_per_sf,
        "model_version": MODEL_VERSION,
        "estimate_class": "Class 5",
        "confidence": confidence,
        "top_drivers": _GLOBAL_DRIVERS[:n_drivers],
    }


def estimate_project(
    project_inputs: dict,
    city: str = None,
    state: str = None,
    sq_ft: float = None,
    acf_features: dict = None,
) -> dict:
    """
    Full pipeline: Parametric x ACF.
    This is what the Foundry tool / LLM agent calls.

    Parameters
    ----------
    project_inputs : dict
        Same as predict_cost.
    city : str, optional
        City for ACF lookup.
    state : str, optional
        State abbreviation for ACF fallback.
    sq_ft : float, optional
        Square footage for cost/SF.
    acf_features : dict, optional
        ACF feature data for model-based prediction.

    Returns
    -------
    dict
        {low, mid, high, cost_per_sf, acf, acf_source, model_version, estimate_class,
         confidence, top_drivers}
    """
    from src.acf_engine import predict_acf

    # Get baseline ranges
    baseline = predict_cost(project_inputs, sq_ft=sq_ft)

    # Get ACF
    acf_result = predict_acf(
        features_row=acf_features or {},
        city=city,
        state=state,
    )
    acf = acf_result["acf"]

    # Multiply everything by ACF
    return {
        "low": round(baseline["low"] * acf, 2),
        "mid": round(baseline["mid"] * acf, 2),
        "high": round(baseline["high"] * acf, 2),
        "cost_per_sf": round(baseline["cost_per_sf"] * acf, 2) if baseline["cost_per_sf"] else None,
        "acf": round(acf, 4),
        "acf_source": acf_result["acf_source"],
        "model_version": baseline["model_version"],
        "estimate_class": "Class 5",
        "confidence": baseline["confidence"],
        "top_drivers": baseline["top_drivers"],
    }