"""
CrisisLoad AI — FastAPI Main Application
AI-powered hospital overload early warning system for Mediterranean emergency resilience.
"""

import os
import random
from typing import Optional, List
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from database import (
    init_db,
    get_all_hospitals,
    get_hospital,
    get_latest_metrics,
    get_all_latest_metrics,
    get_metrics_history,
    save_prediction,
    insert_crisis_metrics,
    save_simulation_log,
)
from ml_engine import predict_overload, predict_batch, load_model
from gemini_service import analyze_crisis
from data_generator import generate_crisis_metrics, HOSPITALS

# ──────────────────────────────── App Setup ────────────────────────────────

app = FastAPI(
    title="CrisisLoad AI",
    description="AI-powered hospital overload early warning system for Mediterranean emergency resilience",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000", "http://127.0.0.1:5173", "http://127.0.0.1:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    """Initialize DB and load ML model on startup."""
    init_db()
    try:
        load_model()
    except FileNotFoundError:
        print("⚠️ ML model not found. Run 'python train_model.py' first.")


# ──────────────────────────── Pydantic Models ──────────────────────────────

class HospitalMetricsInput(BaseModel):
    bed_occupancy_rate: float
    icu_usage_rate: float
    er_inflow_rate: float
    ambulance_rate: float
    supply_remaining_percent: float
    staff_availability_ratio: float
    infrastructure_risk_score: float


class SimulationRequest(BaseModel):
    crisis_type: str  # earthquake, flood, conflict, epidemic, heatwave
    country: Optional[str] = None  # optionally target specific country


class GeminiAnalysisRequest(BaseModel):
    hospital_id: str


# ──────────────────────────── Hospital Endpoints ──────────────────────────

@app.get("/api/hospitals")
async def list_hospitals(country: Optional[str] = None):
    """Get all hospitals with their latest metrics and predictions."""
    hospitals = get_all_hospitals()
    if country:
        hospitals = [h for h in hospitals if h["country"].lower() == country.lower()]
    all_metrics = get_all_latest_metrics()

    metrics_map = {m["hospital_id"]: m for m in all_metrics}

    results = []
    for h in hospitals:
        hospital_data = dict(h)
        metrics = metrics_map.get(h["id"])

        if metrics:
            # Run prediction
            try:
                prediction = predict_overload(metrics)
                hospital_data["metrics"] = {
                    "bed_occupancy_rate": metrics["bed_occupancy_rate"],
                    "icu_usage_rate": metrics["icu_usage_rate"],
                    "er_inflow_rate": metrics["er_inflow_rate"],
                    "ambulance_rate": metrics["ambulance_rate"],
                    "supply_remaining_percent": metrics["supply_remaining_percent"],
                    "staff_availability_ratio": metrics["staff_availability_ratio"],
                    "infrastructure_risk_score": metrics["infrastructure_risk_score"],
                }
                hospital_data["prediction"] = prediction
            except Exception:
                hospital_data["metrics"] = None
                hospital_data["prediction"] = {
                    "overload_probability": 0,
                    "risk_level": "Green",
                }
        else:
            hospital_data["metrics"] = None
            hospital_data["prediction"] = {
                "overload_probability": 0,
                "risk_level": "Green",
            }

        results.append(hospital_data)

    # Sort by overload probability (highest risk first)
    results.sort(key=lambda x: x["prediction"]["overload_probability"], reverse=True)

    return {
        "hospitals": results,
        "total": len(results),
        "timestamp": datetime.now().isoformat(),
        "summary": {
            "red": sum(1 for r in results if r["prediction"]["risk_level"] == "Red"),
            "amber": sum(1 for r in results if r["prediction"]["risk_level"] == "Amber"),
            "green": sum(1 for r in results if r["prediction"]["risk_level"] == "Green"),
        },
    }


@app.get("/api/hospitals/{hospital_id}")
async def get_hospital_detail(hospital_id: str):
    """Get detailed info for a single hospital."""
    hospital = get_hospital(hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail=f"Hospital {hospital_id} not found")

    metrics = get_latest_metrics(hospital_id)
    prediction = None
    if metrics:
        try:
            prediction = predict_overload(metrics)
            save_prediction(hospital_id, prediction["overload_probability"], prediction["risk_level"])
        except Exception:
            prediction = {"overload_probability": 0, "risk_level": "Green"}

    return {
        "hospital": dict(hospital),
        "metrics": dict(metrics) if metrics else None,
        "prediction": prediction,
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/api/hospitals/{hospital_id}/alternatives")
async def get_alternative_hospitals(hospital_id: str):
    """Get alternative hospitals when a hospital is overloaded.
    Returns nearby hospitals sorted by lowest overload risk."""
    hospital = get_hospital(hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail=f"Hospital {hospital_id} not found")

    all_hospitals = get_all_hospitals()
    all_metrics = get_all_latest_metrics()
    metrics_map = {m["hospital_id"]: m for m in all_metrics}

    alternatives = []
    for h in all_hospitals:
        if h["id"] == hospital_id:
            continue
        metrics = metrics_map.get(h["id"])
        if not metrics:
            continue
        try:
            pred = predict_overload(metrics)
        except Exception:
            pred = {"overload_probability": 0, "risk_level": "Green"}

        # Calculate rough distance (haversine approximation)
        import math
        lat1, lon1 = math.radians(hospital["lat"]), math.radians(hospital["lon"])
        lat2, lon2 = math.radians(h["lat"]), math.radians(h["lon"])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        distance_km = round(6371 * 2 * math.asin(math.sqrt(a)), 1)

        alternatives.append({
            "hospital_id": h["id"],
            "name": h["name"],
            "country": h["country"],
            "total_beds": h["total_beds"],
            "icu_beds": h["icu_beds"],
            "distance_km": distance_km,
            "prediction": pred,
            "available_capacity": round((1 - (metrics.get("bed_occupancy_rate", 0))) * h["total_beds"]),
            "available_icu": round((1 - (metrics.get("icu_usage_rate", 0))) * h["icu_beds"]),
        })

    # Sort by: same country first, then lowest overload risk, then closest distance
    same_country = [a for a in alternatives if a["country"] == hospital["country"]]
    other_country = [a for a in alternatives if a["country"] != hospital["country"]]

    same_country.sort(key=lambda x: (x["prediction"]["overload_probability"], x["distance_km"]))
    other_country.sort(key=lambda x: (x["prediction"]["overload_probability"], x["distance_km"]))

    sorted_alternatives = same_country + other_country

    return {
        "hospital_id": hospital_id,
        "hospital_name": hospital["name"],
        "alternatives": sorted_alternatives[:8],  # Top 8 alternatives
        "timestamp": datetime.now().isoformat(),
    }


# ──────────────────────────── Prediction Endpoints ──────────────────────────

@app.post("/api/predict")
async def predict_single(metrics: HospitalMetricsInput):
    """Run ML prediction on custom hospital metrics."""
    try:
        result = predict_overload(metrics.dict())
        return {
            "prediction": result,
            "timestamp": datetime.now().isoformat(),
        }
    except FileNotFoundError:
        raise HTTPException(status_code=503, detail="ML model not loaded. Run train_model.py first.")


@app.get("/api/predict/all")
async def predict_all_hospitals():
    """Run ML prediction for all hospitals using their latest metrics."""
    hospitals = get_all_hospitals()
    all_metrics = get_all_latest_metrics()
    metrics_map = {m["hospital_id"]: m for m in all_metrics}

    predictions = []
    for h in hospitals:
        metrics = metrics_map.get(h["id"])
        if metrics:
            try:
                pred = predict_overload(metrics)
                predictions.append({
                    "hospital_id": h["id"],
                    "hospital_name": h["name"],
                    "country": h["country"],
                    **pred,
                })
                save_prediction(h["id"], pred["overload_probability"], pred["risk_level"])
            except Exception:
                predictions.append({
                    "hospital_id": h["id"],
                    "hospital_name": h["name"],
                    "country": h["country"],
                    "overload_probability": 0,
                    "risk_level": "Green",
                    "error": "Prediction failed",
                })

    predictions.sort(key=lambda x: x.get("overload_probability", 0), reverse=True)
    return {
        "predictions": predictions,
        "timestamp": datetime.now().isoformat(),
    }


# ──────────────────────────── Simulation Endpoints ──────────────────────────

@app.post("/api/simulate")
async def simulate_crisis(request: SimulationRequest):
    """Simulate a crisis scenario and return affected hospital data."""
    valid_types = ["earthquake", "flood", "conflict", "epidemic", "heatwave"]
    if request.crisis_type.lower() not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid crisis type. Must be one of: {valid_types}",
        )

    crisis_type = request.crisis_type.lower()
    hospitals = get_all_hospitals()

    # Determine affected hospitals
    # Regional relevance mapping
    country_crisis_map = {
        "earthquake": ["Türkiye", "Italy"],
        "flood": ["Italy", "Spain"],
        "conflict": ["Palestine", "Lebanon"],
        "epidemic": ["Lebanon", "Palestine", "Türkiye", "Italy", "Spain"],
        "heatwave": ["Spain", "Italy", "Türkiye"],
    }

    relevant_countries = country_crisis_map.get(crisis_type, [])

    results = []
    affected_ids = []

    for h in hospitals:
        # Apply crisis to relevant countries, mild stress to others
        if h["country"] in relevant_countries:
            crisis_metrics = generate_crisis_metrics(crisis_type)
            intensity = "severe"
        else:
            # Apply mild secondary stress
            crisis_metrics = generate_crisis_metrics(crisis_type)
            # Dampen the crisis effect for non-primary countries
            for key in crisis_metrics:
                if key == "supply_remaining_percent" or key == "staff_availability_ratio":
                    crisis_metrics[key] = min(crisis_metrics[key] + 0.25, 1.0)
                else:
                    crisis_metrics[key] = max(crisis_metrics[key] - 0.15, 0.0)
            intensity = "mild"

        # Insert crisis metrics into DB
        insert_crisis_metrics(h["id"], crisis_metrics)
        affected_ids.append(h["id"])

        # Predict on crisis metrics
        try:
            prediction = predict_overload(crisis_metrics)
        except Exception:
            prediction = {"overload_probability": 0, "risk_level": "Green"}

        results.append({
            "hospital_id": h["id"],
            "hospital_name": h["name"],
            "country": h["country"],
            "intensity": intensity,
            "metrics": {k: round(v, 4) for k, v in crisis_metrics.items()},
            "prediction": prediction,
        })

    # Sort by risk
    results.sort(key=lambda x: x["prediction"]["overload_probability"], reverse=True)

    # Save simulation log
    save_simulation_log(crisis_type, affected_ids, results)

    return {
        "crisis_type": crisis_type,
        "affected_countries": relevant_countries,
        "results": results,
        "summary": {
            "total_affected": len(results),
            "red": sum(1 for r in results if r["prediction"]["risk_level"] == "Red"),
            "amber": sum(1 for r in results if r["prediction"]["risk_level"] == "Amber"),
            "green": sum(1 for r in results if r["prediction"]["risk_level"] == "Green"),
        },
        "timestamp": datetime.now().isoformat(),
    }


# ──────────────────────────── Metrics History ──────────────────────────

@app.get("/api/metrics/history/{hospital_id}")
async def metrics_history(hospital_id: str, hours: int = 72):
    """Get time-series metrics history for a hospital."""
    hospital = get_hospital(hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail=f"Hospital {hospital_id} not found")

    history = get_metrics_history(hospital_id, hours)

    return {
        "hospital_id": hospital_id,
        "hospital_name": hospital["name"],
        "hours": hours,
        "data_points": len(history),
        "history": history,
        "timestamp": datetime.now().isoformat(),
    }


# ──────────────────────────── Gemini AI Analysis ──────────────────────────

@app.post("/api/gemini/analyze")
async def gemini_analyze(request: GeminiAnalysisRequest):
    """Get AI-powered crisis analysis for a hospital using Gemini."""
    hospital = get_hospital(request.hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail=f"Hospital {request.hospital_id} not found")

    metrics = get_latest_metrics(request.hospital_id)
    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics available for this hospital")

    try:
        prediction = predict_overload(metrics)
    except Exception:
        prediction = {"overload_probability": 0, "risk_level": "Green"}

    analysis = await analyze_crisis(dict(hospital), dict(metrics), prediction)

    return {
        "hospital_id": request.hospital_id,
        "hospital_name": hospital["name"],
        "analysis": analysis,
        "prediction": prediction,
        "timestamp": datetime.now().isoformat(),
    }


# ──────────────────────────── System Info ──────────────────────────

@app.get("/api/system/info")
async def system_info():
    """Get system status and info."""
    hospitals = get_all_hospitals()
    return {
        "name": "CrisisLoad AI",
        "version": "1.0.0",
        "status": "operational",
        "hospitals_registered": len(hospitals),
        "countries": list(set(h["country"] for h in hospitals)),
        "ml_model": "Gradient Boosting Classifier",
        "prediction_window": "24-48 hours",
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "CrisisLoad AI",
        "tagline": "AI-powered hospital overload early warning system",
        "docs": "/docs",
        "endpoints": [
            "GET /api/hospitals",
            "GET /api/hospitals/{id}",
            "POST /api/predict",
            "GET /api/predict/all",
            "POST /api/simulate",
            "GET /api/metrics/history/{id}",
            "POST /api/gemini/analyze",
            "GET /api/system/info",
        ],
    }
