/**
 * CrisisLoad AI — API Client
 * Fetch wrapper for communicating with FastAPI backend.
 */

const API_BASE = 'http://localhost:8000/api';

async function apiFetch(endpoint, options = {}) {
  const url = `${API_BASE}${endpoint}`;
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    throw new Error(`API Error ${res.status}: ${res.statusText}`);
  }
  return res.json();
}

export const api = {
  // Hospitals
  getHospitals: (country = null) => {
    const params = country ? `?country=${encodeURIComponent(country)}` : '';
    return apiFetch(`/hospitals${params}`);
  },
  getHospital: (id) => apiFetch(`/hospitals/${id}`),
  getAlternatives: (id) => apiFetch(`/hospitals/${id}/alternatives`),

  // Predictions
  predictAll: () => apiFetch('/predict/all'),
  predict: (metrics) =>
    apiFetch('/predict', {
      method: 'POST',
      body: JSON.stringify(metrics),
    }),

  // Simulation
  simulate: (crisisType, country = null) =>
    apiFetch('/simulate', {
      method: 'POST',
      body: JSON.stringify({ crisis_type: crisisType, country }),
    }),

  // Metrics history
  getMetricsHistory: (hospitalId, hours = 72) =>
    apiFetch(`/metrics/history/${hospitalId}?hours=${hours}`),

  // Gemini AI
  analyzeWithGemini: (hospitalId) =>
    apiFetch('/gemini/analyze', {
      method: 'POST',
      body: JSON.stringify({ hospital_id: hospitalId }),
    }),

  // System
  getSystemInfo: () => apiFetch('/system/info'),
};
