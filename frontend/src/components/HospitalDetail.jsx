import { useState, useEffect } from 'react';
import { ArrowLeft, Bed, HeartPulse, Truck, Package, Users, AlertTriangle, Navigation, Building2 } from 'lucide-react';
import { api } from '../api/client';
import TimeSeriesChart from './TimeSeriesChart';
import GeminiInsight from './GeminiInsight';

const COUNTRY_FLAGS = {
    'Lebanon': '🇱🇧',
    'Palestine': '🇵🇸',
    'Türkiye': '🇹🇷',
    'Italy': '🇮🇹',
    'Spain': '🇪🇸',
};

function getMetricColor(value, invert = false) {
    if (invert) {
        if (value < 0.3) return 'var(--risk-red)';
        if (value < 0.5) return 'var(--risk-amber)';
        return 'var(--risk-green)';
    }
    if (value > 0.7) return 'var(--risk-red)';
    if (value > 0.4) return 'var(--risk-amber)';
    return 'var(--risk-green)';
}

function getRiskColorClass(prob) {
    if (prob >= 0.7) return 'red';
    if (prob >= 0.4) return 'amber';
    return 'green';
}

export default function HospitalDetail({ hospitalId, onBack }) {
    const [hospital, setHospital] = useState(null);
    const [history, setHistory] = useState([]);
    const [alternatives, setAlternatives] = useState([]);
    const [loading, setLoading] = useState(true);
    const [altLoading, setAltLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            setLoading(true);
            setAltLoading(true);
            try {
                const [detailRes, historyRes] = await Promise.all([
                    api.getHospital(hospitalId),
                    api.getMetricsHistory(hospitalId, 72),
                ]);
                setHospital(detailRes);
                setHistory(historyRes.history || []);
            } catch (err) {
                console.error('Error fetching hospital detail:', err);
            } finally {
                setLoading(false);
            }

            // Fetch alternatives separately (non-blocking)
            try {
                const altRes = await api.getAlternatives(hospitalId);
                setAlternatives(altRes.alternatives || []);
            } catch (err) {
                console.error('Error fetching alternatives:', err);
            } finally {
                setAltLoading(false);
            }
        };
        fetchData();
    }, [hospitalId]);

    if (loading) {
        return (
            <div className="detail-page">
                <div className="loading">
                    <div className="spinner" />
                    <span>Loading hospital data...</span>
                </div>
            </div>
        );
    }

    if (!hospital) {
        return (
            <div className="detail-page">
                <button className="back-btn" onClick={onBack}>← Back</button>
                <p style={{ color: 'var(--risk-red)', marginTop: 24 }}>Hospital not found.</p>
            </div>
        );
    }

    const h = hospital.hospital;
    const metrics = hospital.metrics || {};
    const prediction = hospital.prediction || {};
    const risk = prediction.risk_level?.toLowerCase() || 'green';
    const isOverloaded = (prediction.overload_probability || 0) >= 0.4;

    const metricsList = [
        { icon: <Bed size={16} />, label: 'Bed Occupancy', value: metrics.bed_occupancy_rate, key: 'bed' },
        { icon: <HeartPulse size={16} />, label: 'ICU Usage', value: metrics.icu_usage_rate, key: 'icu' },
        { icon: <AlertTriangle size={16} />, label: 'ER Inflow Rate', value: metrics.er_inflow_rate, key: 'er' },
        { icon: <Truck size={16} />, label: 'Ambulance Rate', value: metrics.ambulance_rate, key: 'amb' },
        { icon: <Package size={16} />, label: 'Supply Remaining', value: metrics.supply_remaining_percent, invert: true, key: 'supply' },
        { icon: <Users size={16} />, label: 'Staff Availability', value: metrics.staff_availability_ratio, invert: true, key: 'staff' },
        { icon: <AlertTriangle size={16} />, label: 'Infrastructure Risk', value: metrics.infrastructure_risk_score, key: 'infra' },
    ];

    return (
        <div className="detail-page fade-in">
            <div className="detail-header">
                <button className="back-btn" onClick={onBack}>
                    <ArrowLeft size={18} />
                </button>
                <div>
                    <h2 style={{ fontSize: '1.4rem', fontWeight: 700 }}>
                        {COUNTRY_FLAGS[h.country]} {h.name}
                    </h2>
                    <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                        {h.country} · {h.total_beds} beds · {h.icu_beds} ICU beds
                    </span>
                </div>
                <div style={{ marginLeft: 'auto' }}>
                    <div
                        className={`risk-circle ${risk}`}
                        style={{ width: 80, height: 80, fontSize: '1.5rem' }}
                    >
                        {Math.round((prediction.overload_probability || 0) * 100)}%
                        <small>overload</small>
                    </div>
                </div>
            </div>

            {/* Metrics Grid */}
            <div className="detail-grid">
                <div className="detail-section glass-card">
                    <h3>📊 Current Metrics</h3>
                    {metricsList.map((m) => (
                        <div className="metric-row" key={m.key}>
                            <span className="label" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                                {m.icon} {m.label}
                            </span>
                            <span
                                className="value"
                                style={{ color: getMetricColor(m.value || 0, m.invert) }}
                            >
                                {((m.value || 0) * 100).toFixed(1)}%
                            </span>
                        </div>
                    ))}
                </div>

                <div className="detail-section glass-card">
                    <h3>🎯 Prediction Summary</h3>
                    <div className="metric-row">
                        <span className="label">Overload Probability</span>
                        <span className="value" style={{ color: `var(--risk-${risk})` }}>
                            {((prediction.overload_probability || 0) * 100).toFixed(1)}%
                        </span>
                    </div>
                    <div className="metric-row">
                        <span className="label">Risk Level</span>
                        <span className={`value level ${risk}`} style={{ textTransform: 'uppercase' }}>
                            {prediction.risk_level || 'Unknown'}
                        </span>
                    </div>
                    <div className="metric-row">
                        <span className="label">Model Confidence</span>
                        <span className="value">
                            {((prediction.confidence || 0) * 100).toFixed(1)}%
                        </span>
                    </div>
                    <div className="metric-row">
                        <span className="label">Prediction Window</span>
                        <span className="value">24–48 hours</span>
                    </div>
                    <div className="metric-row">
                        <span className="label">Location</span>
                        <span className="value" style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                            {h.lat?.toFixed(4)}°N, {h.lon?.toFixed(4)}°E
                        </span>
                    </div>
                </div>
            </div>

            {/* Alternative Hospitals — shown when hospital is stressed or always for reference */}
            <div style={{ marginTop: 24 }}>
                <div className="alternatives-card glass-card">
                    <h3>
                        <Navigation size={16} />
                        {isOverloaded
                            ? '⚠️ Recommended Alternative Hospitals'
                            : 'Alternative Hospitals Nearby'}
                    </h3>

                    {isOverloaded && (
                        <p style={{
                            color: 'var(--risk-amber)',
                            fontSize: '0.85rem',
                            marginBottom: 16,
                            padding: '10px 14px',
                            background: 'rgba(245, 158, 11, 0.08)',
                            borderRadius: 'var(--radius-sm)',
                            borderLeft: '3px solid var(--risk-amber)',
                        }}>
                            ⚠️ This hospital is at elevated risk. Consider redirecting patients to these alternatives:
                        </p>
                    )}

                    {altLoading ? (
                        <div className="loading" style={{ padding: 24 }}>
                            <div className="spinner" />
                            <span>Finding alternatives...</span>
                        </div>
                    ) : alternatives.length > 0 ? (
                        alternatives.map((alt) => {
                            const altRisk = getRiskColorClass(alt.prediction?.overload_probability || 0);
                            return (
                                <div className="alt-hospital" key={alt.hospital_id}>
                                    <div className="alt-info">
                                        <span className="alt-name">
                                            {COUNTRY_FLAGS[alt.country]} {alt.name}
                                        </span>
                                        <span className="alt-meta">
                                            {alt.country} · {alt.distance_km} km away · {alt.total_beds} beds
                                        </span>
                                    </div>
                                    <div className="alt-stats">
                                        <div className="alt-stat">
                                            <span className={`stat-value ${altRisk}`}>
                                                {Math.round((alt.prediction?.overload_probability || 0) * 100)}%
                                            </span>
                                            <span style={{ color: 'var(--text-muted)' }}>Risk</span>
                                        </div>
                                        <div className="alt-stat">
                                            <span className="stat-value green">
                                                {alt.available_capacity}
                                            </span>
                                            <span style={{ color: 'var(--text-muted)' }}>Beds Free</span>
                                        </div>
                                        <div className="alt-stat">
                                            <span className="stat-value green">
                                                {alt.available_icu}
                                            </span>
                                            <span style={{ color: 'var(--text-muted)' }}>ICU Free</span>
                                        </div>
                                    </div>
                                </div>
                            );
                        })
                    ) : (
                        <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                            No alternative data available.
                        </p>
                    )}
                </div>
            </div>

            {/* Time-Series chart */}
            <div style={{ marginTop: 24 }}>
                <TimeSeriesChart
                    history={history}
                    title={`📈 ${h.name} — 72h Metrics Timeline`}
                />
            </div>

            {/* Gemini AI Analysis */}
            <div style={{ marginTop: 24 }}>
                <GeminiInsight hospitalId={hospitalId} />
            </div>
        </div>
    );
}
