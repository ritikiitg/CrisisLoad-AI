"""
CrisisLoad AI — Gemini AI Crisis Analysis Service
Uses Google Gemini API for intelligent crisis narrative and recommendations.
"""

import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

_model = None


def get_gemini_model():
    """Initialize and return the Gemini model."""
    global _model
    if _model is None:
        try:
            import google.generativeai as genai
            genai.configure(api_key=GEMINI_API_KEY)
            _model = genai.GenerativeModel("gemini-1.5-flash")
            print("✅ Gemini AI model initialized")
        except Exception as e:
            print(f"⚠️ Gemini initialization failed: {e}")
            return None
    return _model


async def analyze_crisis(hospital_data: dict, metrics: dict, prediction: dict) -> dict:
    """
    Generate an AI-powered crisis analysis using Gemini.

    Args:
        hospital_data: Hospital info (name, country, beds, etc.)
        metrics: Current hospital metrics
        prediction: ML prediction result (probability, risk_level)

    Returns:
        dict with analysis narrative, recommendations, and urgency assessment
    """
    model = get_gemini_model()

    if model is None:
        return {
            "analysis": "AI analysis unavailable — Gemini API not configured.",
            "recommendations": ["Check API key configuration"],
            "urgency": prediction.get("risk_level", "Unknown"),
            "ai_powered": False,
        }

    prompt = f"""You are an emergency health systems analyst for the MEDAIGENCY initiative.
Analyze this hospital's current situation and provide actionable crisis intelligence.

HOSPITAL: {hospital_data.get('name', 'Unknown')}
COUNTRY: {hospital_data.get('country', 'Unknown')}
TOTAL BEDS: {hospital_data.get('total_beds', 'N/A')}
ICU BEDS: {hospital_data.get('icu_beds', 'N/A')}

CURRENT METRICS:
- Bed Occupancy: {metrics.get('bed_occupancy_rate', 0):.1%}
- ICU Usage: {metrics.get('icu_usage_rate', 0):.1%}
- ER Inflow Rate: {metrics.get('er_inflow_rate', 0):.1%}
- Ambulance Arrivals Rate: {metrics.get('ambulance_rate', 0):.1%}
- Supply Remaining: {metrics.get('supply_remaining_percent', 0):.1%}
- Staff Availability: {metrics.get('staff_availability_ratio', 0):.1%}
- Infrastructure Risk: {metrics.get('infrastructure_risk_score', 0):.1%}

ML PREDICTION:
- Overload Probability: {prediction.get('overload_probability', 0):.1%}
- Risk Level: {prediction.get('risk_level', 'Unknown')}

Provide your response in this EXACT format (no markdown, just plain text):
SITUATION: [2-3 sentence assessment of the current situation]
CRITICAL_FACTORS: [comma-separated list of the top 3 concerning metrics]
RECOMMENDATION_1: [specific actionable step]
RECOMMENDATION_2: [specific actionable step]
RECOMMENDATION_3: [specific actionable step]
FORECAST: [1-2 sentence prediction for the next 24-48 hours]
COORDINATION: [cross-border or inter-facility coordination advice if applicable]"""

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()

        # Parse structured response
        parsed = parse_gemini_response(text)
        parsed["ai_powered"] = True
        parsed["raw_response"] = text
        return parsed

    except Exception as e:
        return {
            "analysis": f"AI analysis encountered an error: {str(e)}",
            "recommendations": [
                "Monitor metrics manually",
                "Follow standard emergency protocols",
                "Contact regional coordination center",
            ],
            "urgency": prediction.get("risk_level", "Unknown"),
            "ai_powered": False,
            "error": str(e),
        }


def parse_gemini_response(text: str) -> dict:
    """Parse structured Gemini response into a dict."""
    result = {
        "situation": "",
        "critical_factors": [],
        "recommendations": [],
        "forecast": "",
        "coordination": "",
        "urgency": "",
    }

    lines = text.split("\n")
    for line in lines:
        line = line.strip()
        if line.startswith("SITUATION:"):
            result["situation"] = line.replace("SITUATION:", "").strip()
        elif line.startswith("CRITICAL_FACTORS:"):
            factors = line.replace("CRITICAL_FACTORS:", "").strip()
            result["critical_factors"] = [f.strip() for f in factors.split(",")]
        elif line.startswith("RECOMMENDATION_1:"):
            result["recommendations"].append(line.replace("RECOMMENDATION_1:", "").strip())
        elif line.startswith("RECOMMENDATION_2:"):
            result["recommendations"].append(line.replace("RECOMMENDATION_2:", "").strip())
        elif line.startswith("RECOMMENDATION_3:"):
            result["recommendations"].append(line.replace("RECOMMENDATION_3:", "").strip())
        elif line.startswith("FORECAST:"):
            result["forecast"] = line.replace("FORECAST:", "").strip()
        elif line.startswith("COORDINATION:"):
            result["coordination"] = line.replace("COORDINATION:", "").strip()

    # Generate urgency from situation
    situation_lower = result["situation"].lower()
    if any(w in situation_lower for w in ["critical", "severe", "overload", "collapse"]):
        result["urgency"] = "Critical"
    elif any(w in situation_lower for w in ["concerning", "elevated", "strain", "pressure"]):
        result["urgency"] = "High"
    else:
        result["urgency"] = "Moderate"

    # Fallback analysis text
    result["analysis"] = result["situation"]

    return result
