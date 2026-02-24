"""
CrisisLoad AI — ML Model Training
Trains a Gradient Boosting Classifier on synthetic hospital data.
"""

import os
import joblib
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)
from data_generator import generate_training_data

FEATURE_COLUMNS = [
    "bed_occupancy_rate",
    "icu_usage_rate",
    "er_inflow_rate",
    "ambulance_rate",
    "supply_remaining_percent",
    "staff_availability_ratio",
    "infrastructure_risk_score",
]

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "overload_model.joblib")


def train():
    """Train the overload prediction model."""
    print("=" * 60)
    print("  CrisisLoad AI — Model Training")
    print("=" * 60)

    # Generate data
    print("\n[1/4] Generating synthetic training data...")
    df = generate_training_data(6000)
    print(f"  → {len(df)} records generated")
    print(f"  → Overload: {df['overload'].sum()} | Normal: {(df['overload'] == 0).sum()}")

    # Prepare features
    X = df[FEATURE_COLUMNS].values
    y = df["overload"].values

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"\n[2/4] Train/Test split: {len(X_train)} train, {len(X_test)} test")

    # Train
    print("\n[3/4] Training Gradient Boosting Classifier...")
    model = GradientBoostingClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.1,
        subsample=0.8,
        random_state=42,
    )
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    roc_auc = roc_auc_score(y_test, y_prob)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)

    print("\n[4/4] Evaluation Results:")
    print(f"  ┌──────────────────────────────┐")
    print(f"  │  ROC-AUC   : {roc_auc:.4f}         │")
    print(f"  │  Precision : {precision:.4f}         │")
    print(f"  │  Recall    : {recall:.4f}         │")
    print(f"  │  F1 Score  : {f1:.4f}         │")
    print(f"  └──────────────────────────────┘")

    print(f"\nClassification Report:\n{classification_report(y_test, y_pred)}")
    print(f"Confusion Matrix:\n{confusion_matrix(y_test, y_pred)}")

    # Feature importance
    print("\nFeature Importance:")
    importances = model.feature_importances_
    for feat, imp in sorted(zip(FEATURE_COLUMNS, importances), key=lambda x: -x[1]):
        bar = "█" * int(imp * 40)
        print(f"  {feat:<32} {imp:.4f} {bar}")

    # Save model
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"\n✅ Model saved to: {MODEL_PATH}")
    print("=" * 60)

    return model


if __name__ == "__main__":
    train()
