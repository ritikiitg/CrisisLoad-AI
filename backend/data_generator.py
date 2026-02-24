"""
CrisisLoad AI — Synthetic Hospital Data Generator
Generates realistic hospital metric records for ML training.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random

# Mediterranean hospitals seed data
HOSPITALS = [
    {"id": "LB001", "name": "Rafik Hariri University Hospital", "country": "Lebanon", "total_beds": 450, "icu_beds": 50, "lat": 33.8547, "lon": 35.5022},
    {"id": "LB002", "name": "American University of Beirut Medical Center", "country": "Lebanon", "total_beds": 350, "icu_beds": 40, "lat": 33.9006, "lon": 35.4784},
    {"id": "LB003", "name": "Hotel-Dieu de France Hospital", "country": "Lebanon", "total_beds": 300, "icu_beds": 35, "lat": 33.8938, "lon": 35.5118},
    {"id": "PS001", "name": "Al-Shifa Medical Complex", "country": "Palestine", "total_beds": 500, "icu_beds": 55, "lat": 31.5204, "lon": 34.4500},
    {"id": "PS002", "name": "Al-Makassed Hospital", "country": "Palestine", "total_beds": 250, "icu_beds": 30, "lat": 31.7764, "lon": 35.2269},
    {"id": "PS003", "name": "Augusta Victoria Hospital", "country": "Palestine", "total_beds": 200, "icu_beds": 25, "lat": 31.7700, "lon": 35.2468},
    {"id": "TR001", "name": "Istanbul University Hospital", "country": "Türkiye", "total_beds": 800, "icu_beds": 100, "lat": 41.0082, "lon": 28.9784},
    {"id": "TR002", "name": "Ankara City Hospital", "country": "Türkiye", "total_beds": 700, "icu_beds": 90, "lat": 39.9334, "lon": 32.8597},
    {"id": "TR003", "name": "Izmir Katip Celebi University Hospital", "country": "Türkiye", "total_beds": 500, "icu_beds": 60, "lat": 38.4192, "lon": 27.1287},
    {"id": "IT001", "name": "Policlinico Gemelli", "country": "Italy", "total_beds": 600, "icu_beds": 70, "lat": 41.9320, "lon": 12.4299},
    {"id": "IT002", "name": "Ospedale San Raffaele", "country": "Italy", "total_beds": 550, "icu_beds": 65, "lat": 45.5047, "lon": 9.2654},
    {"id": "IT003", "name": "Ospedale Maggiore Policlinico", "country": "Italy", "total_beds": 500, "icu_beds": 55, "lat": 45.4596, "lon": 9.1924},
    {"id": "ES001", "name": "Hospital Clínic de Barcelona", "country": "Spain", "total_beds": 700, "icu_beds": 80, "lat": 41.3879, "lon": 2.1500},
    {"id": "ES002", "name": "Hospital Universitario La Paz", "country": "Spain", "total_beds": 650, "icu_beds": 75, "lat": 40.4812, "lon": -3.6868},
    {"id": "ES003", "name": "Hospital Universitari Vall d'Hebron", "country": "Spain", "total_beds": 600, "icu_beds": 70, "lat": 41.4280, "lon": 2.1430},
]


def generate_normal_metrics():
    """Generate metrics for a hospital under normal conditions."""
    return {
        "bed_occupancy_rate": np.clip(np.random.normal(0.55, 0.15), 0.1, 1.0),
        "icu_usage_rate": np.clip(np.random.normal(0.50, 0.18), 0.05, 1.0),
        "er_inflow_rate": np.clip(np.random.normal(0.40, 0.15), 0.05, 1.0),
        "ambulance_rate": np.clip(np.random.normal(0.35, 0.15), 0.05, 1.0),
        "supply_remaining_percent": np.clip(np.random.normal(0.70, 0.15), 0.1, 1.0),
        "staff_availability_ratio": np.clip(np.random.normal(0.75, 0.12), 0.2, 1.0),
        "infrastructure_risk_score": np.clip(np.random.normal(0.25, 0.12), 0.0, 1.0),
    }


def generate_crisis_metrics(crisis_type="earthquake"):
    """Generate metrics for a hospital under crisis conditions."""
    base = generate_normal_metrics()

    if crisis_type == "earthquake":
        base["bed_occupancy_rate"] = np.clip(np.random.normal(0.88, 0.08), 0.6, 1.0)
        base["icu_usage_rate"] = np.clip(np.random.normal(0.85, 0.10), 0.5, 1.0)
        base["er_inflow_rate"] = np.clip(np.random.normal(0.90, 0.07), 0.6, 1.0)
        base["ambulance_rate"] = np.clip(np.random.normal(0.85, 0.10), 0.5, 1.0)
        base["supply_remaining_percent"] = np.clip(np.random.normal(0.25, 0.10), 0.05, 0.5)
        base["staff_availability_ratio"] = np.clip(np.random.normal(0.40, 0.15), 0.1, 0.7)
        base["infrastructure_risk_score"] = np.clip(np.random.normal(0.85, 0.10), 0.5, 1.0)
    elif crisis_type == "flood":
        base["bed_occupancy_rate"] = np.clip(np.random.normal(0.80, 0.10), 0.5, 1.0)
        base["er_inflow_rate"] = np.clip(np.random.normal(0.75, 0.12), 0.4, 1.0)
        base["supply_remaining_percent"] = np.clip(np.random.normal(0.35, 0.12), 0.1, 0.6)
        base["infrastructure_risk_score"] = np.clip(np.random.normal(0.70, 0.15), 0.3, 1.0)
    elif crisis_type == "conflict":
        base["bed_occupancy_rate"] = np.clip(np.random.normal(0.92, 0.06), 0.7, 1.0)
        base["icu_usage_rate"] = np.clip(np.random.normal(0.90, 0.08), 0.6, 1.0)
        base["er_inflow_rate"] = np.clip(np.random.normal(0.88, 0.08), 0.6, 1.0)
        base["ambulance_rate"] = np.clip(np.random.normal(0.82, 0.12), 0.5, 1.0)
        base["supply_remaining_percent"] = np.clip(np.random.normal(0.20, 0.08), 0.05, 0.4)
        base["staff_availability_ratio"] = np.clip(np.random.normal(0.35, 0.12), 0.1, 0.6)
        base["infrastructure_risk_score"] = np.clip(np.random.normal(0.80, 0.12), 0.4, 1.0)
    elif crisis_type == "epidemic":
        base["bed_occupancy_rate"] = np.clip(np.random.normal(0.85, 0.08), 0.6, 1.0)
        base["icu_usage_rate"] = np.clip(np.random.normal(0.88, 0.08), 0.6, 1.0)
        base["er_inflow_rate"] = np.clip(np.random.normal(0.80, 0.10), 0.5, 1.0)
        base["staff_availability_ratio"] = np.clip(np.random.normal(0.45, 0.15), 0.15, 0.7)
        base["supply_remaining_percent"] = np.clip(np.random.normal(0.30, 0.10), 0.1, 0.5)
    elif crisis_type == "heatwave":
        base["bed_occupancy_rate"] = np.clip(np.random.normal(0.75, 0.10), 0.5, 0.95)
        base["er_inflow_rate"] = np.clip(np.random.normal(0.70, 0.12), 0.4, 0.95)
        base["supply_remaining_percent"] = np.clip(np.random.normal(0.45, 0.12), 0.15, 0.7)
        base["infrastructure_risk_score"] = np.clip(np.random.normal(0.55, 0.15), 0.2, 0.85)

    return base


def label_overload(row):
    """Label a record as overload based on threshold rules."""
    score = 0
    if row["bed_occupancy_rate"] > 0.80:
        score += 2
    if row["icu_usage_rate"] > 0.80:
        score += 2
    if row["er_inflow_rate"] > 0.70:
        score += 1.5
    if row["ambulance_rate"] > 0.65:
        score += 1
    if row["supply_remaining_percent"] < 0.30:
        score += 1.5
    if row["staff_availability_ratio"] < 0.45:
        score += 1
    if row["infrastructure_risk_score"] > 0.65:
        score += 1

    return 1 if score >= 5 else 0


def generate_training_data(n_samples=6000):
    """Generate a full training dataset with balanced classes."""
    records = []

    crisis_types = ["earthquake", "flood", "conflict", "epidemic", "heatwave"]

    # 40% normal, 60% crisis (to get a good mix of overload labels)
    n_normal = int(n_samples * 0.4)
    n_crisis = n_samples - n_normal

    for _ in range(n_normal):
        hospital = random.choice(HOSPITALS)
        metrics = generate_normal_metrics()
        metrics["hospital_id"] = hospital["id"]
        metrics["country"] = hospital["country"]
        records.append(metrics)

    for _ in range(n_crisis):
        hospital = random.choice(HOSPITALS)
        crisis = random.choice(crisis_types)
        metrics = generate_crisis_metrics(crisis)
        metrics["hospital_id"] = hospital["id"]
        metrics["country"] = hospital["country"]
        records.append(metrics)

    df = pd.DataFrame(records)
    df["overload"] = df.apply(label_overload, axis=1)

    return df


def generate_hospital_timeseries(hospital_id, hours=72, crisis_type=None):
    """Generate time-series data for a single hospital."""
    records = []
    base_time = datetime.now() - timedelta(hours=hours)

    for h in range(hours):
        timestamp = base_time + timedelta(hours=h)

        # In last 24h, optionally apply crisis
        if crisis_type and h > (hours - 24):
            # Gradually intensify
            intensity = (h - (hours - 24)) / 24
            normal = generate_normal_metrics()
            crisis = generate_crisis_metrics(crisis_type)
            metrics = {}
            for key in normal:
                metrics[key] = normal[key] * (1 - intensity) + crisis[key] * intensity
        else:
            metrics = generate_normal_metrics()

        metrics["hospital_id"] = hospital_id
        metrics["timestamp"] = timestamp.isoformat()
        records.append(metrics)

    return records


if __name__ == "__main__":
    df = generate_training_data(6000)
    print(f"Generated {len(df)} records")
    print(f"Overload distribution:\n{df['overload'].value_counts()}")
    print(f"\nSample record:\n{df.iloc[0]}")
