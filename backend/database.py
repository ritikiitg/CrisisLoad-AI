"""
CrisisLoad AI — SQLite Database Layer
Manages hospitals, metrics, and predictions.
"""

import sqlite3
import os
import json
import random
from datetime import datetime, timedelta
from data_generator import HOSPITALS, generate_normal_metrics, generate_crisis_metrics

DB_PATH = os.path.join(os.path.dirname(__file__), "crisisload.db")


def get_connection():
    """Get a SQLite connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database schema and seed data."""
    conn = get_connection()
    cursor = conn.cursor()

    # Create tables
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS hospitals (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            country TEXT NOT NULL,
            total_beds INTEGER NOT NULL,
            icu_beds INTEGER NOT NULL,
            lat REAL NOT NULL,
            lon REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS hospital_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hospital_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            bed_occupancy_rate REAL NOT NULL,
            icu_usage_rate REAL NOT NULL,
            er_inflow_rate REAL NOT NULL,
            ambulance_rate REAL NOT NULL,
            supply_remaining_percent REAL NOT NULL,
            staff_availability_ratio REAL NOT NULL,
            infrastructure_risk_score REAL NOT NULL,
            FOREIGN KEY (hospital_id) REFERENCES hospitals(id)
        );

        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hospital_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            overload_probability REAL NOT NULL,
            risk_level TEXT NOT NULL,
            FOREIGN KEY (hospital_id) REFERENCES hospitals(id)
        );

        CREATE TABLE IF NOT EXISTS simulation_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crisis_type TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            affected_hospitals TEXT NOT NULL,
            results TEXT NOT NULL
        );
    """)

    # Seed hospitals if empty
    cursor.execute("SELECT COUNT(*) FROM hospitals")
    if cursor.fetchone()[0] == 0:
        for h in HOSPITALS:
            cursor.execute(
                "INSERT INTO hospitals (id, name, country, total_beds, icu_beds, lat, lon) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (h["id"], h["name"], h["country"], h["total_beds"], h["icu_beds"], h["lat"], h["lon"]),
            )

        # Seed 72 hours of historical metrics for each hospital
        now = datetime.now()
        for h in HOSPITALS:
            for hour_offset in range(72, 0, -1):
                ts = (now - timedelta(hours=hour_offset)).isoformat()
                metrics = generate_normal_metrics()
                # Add some random variation — occasionally spike for realism
                if random.random() < 0.15:
                    crisis = random.choice(["earthquake", "flood", "conflict", "epidemic", "heatwave"])
                    metrics = generate_crisis_metrics(crisis)

                cursor.execute(
                    """INSERT INTO hospital_metrics
                    (hospital_id, timestamp, bed_occupancy_rate, icu_usage_rate, er_inflow_rate,
                     ambulance_rate, supply_remaining_percent, staff_availability_ratio, infrastructure_risk_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        h["id"], ts,
                        round(metrics["bed_occupancy_rate"], 4),
                        round(metrics["icu_usage_rate"], 4),
                        round(metrics["er_inflow_rate"], 4),
                        round(metrics["ambulance_rate"], 4),
                        round(metrics["supply_remaining_percent"], 4),
                        round(metrics["staff_availability_ratio"], 4),
                        round(metrics["infrastructure_risk_score"], 4),
                    ),
                )

    conn.commit()
    conn.close()
    print(f"✅ Database initialized at: {DB_PATH}")


def get_all_hospitals():
    """Get all hospitals."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM hospitals").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_hospital(hospital_id):
    """Get a single hospital."""
    conn = get_connection()
    row = conn.execute("SELECT * FROM hospitals WHERE id = ?", (hospital_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_latest_metrics(hospital_id):
    """Get the most recent metrics for a hospital."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM hospital_metrics WHERE hospital_id = ? ORDER BY timestamp DESC LIMIT 1",
        (hospital_id,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_latest_metrics():
    """Get latest metrics for all hospitals."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT hm.* FROM hospital_metrics hm
        INNER JOIN (
            SELECT hospital_id, MAX(timestamp) as max_ts
            FROM hospital_metrics
            GROUP BY hospital_id
        ) latest ON hm.hospital_id = latest.hospital_id AND hm.timestamp = latest.max_ts
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_metrics_history(hospital_id, hours=72):
    """Get time-series metrics for a hospital."""
    conn = get_connection()
    cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
    rows = conn.execute(
        "SELECT * FROM hospital_metrics WHERE hospital_id = ? AND timestamp > ? ORDER BY timestamp ASC",
        (hospital_id, cutoff),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def save_prediction(hospital_id, probability, risk_level):
    """Save a prediction result."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO predictions (hospital_id, timestamp, overload_probability, risk_level) VALUES (?, ?, ?, ?)",
        (hospital_id, datetime.now().isoformat(), probability, risk_level),
    )
    conn.commit()
    conn.close()


def insert_crisis_metrics(hospital_id, metrics):
    """Insert new metrics for a hospital (used during simulation)."""
    conn = get_connection()
    conn.execute(
        """INSERT INTO hospital_metrics
        (hospital_id, timestamp, bed_occupancy_rate, icu_usage_rate, er_inflow_rate,
         ambulance_rate, supply_remaining_percent, staff_availability_ratio, infrastructure_risk_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            hospital_id, datetime.now().isoformat(),
            round(metrics["bed_occupancy_rate"], 4),
            round(metrics["icu_usage_rate"], 4),
            round(metrics["er_inflow_rate"], 4),
            round(metrics["ambulance_rate"], 4),
            round(metrics["supply_remaining_percent"], 4),
            round(metrics["staff_availability_ratio"], 4),
            round(metrics["infrastructure_risk_score"], 4),
        ),
    )
    conn.commit()
    conn.close()


def save_simulation_log(crisis_type, affected_hospitals, results):
    """Save a simulation log entry."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO simulation_logs (crisis_type, timestamp, affected_hospitals, results) VALUES (?, ?, ?, ?)",
        (crisis_type, datetime.now().isoformat(), json.dumps(affected_hospitals), json.dumps(results)),
    )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    hospitals = get_all_hospitals()
    print(f"\nSeeded {len(hospitals)} hospitals:")
    for h in hospitals:
        print(f"  {h['id']} — {h['name']} ({h['country']})")
