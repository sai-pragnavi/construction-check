# train.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_percentage_error, r2_score
import joblib


def load_data(path):
    return pd.read_csv(path)


def main():
    # 🔹 Load dataset (placeholder for updated path)
    df = load_data("../../data/base_data_for_model.csv")

    # 🔹 Select features (update after consolidation)
    features = [
        "inflation_factor",
        "acf",
        "project_type",
        "project_category",
        "ciqs_complexity_category",
        "official_budget_range",
        "project_state",
        "county_name",
        "area_type",
        "region",
        "cnt_division",
        "cnt_item_code",
    ]

    target = "total_project_cost"  # we need to update correct target column

    X = df[features]
    y = df[target]

    # 🔹 Basic train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # 🔹 Train model
    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    # 🔹 Evaluate
    preds = model.predict(X_test)

    mape = mean_absolute_percentage_error(y_test, preds) * 100
    r2 = r2_score(y_test, preds)

    print(f"Test MAPE: {mape:.2f}%")
    print(f"R² Score: {r2:.4f}")

    # 🔹 Save model
    joblib.dump(model, "construction_model.pkl")


if __name__ == "__main__":
    main()
