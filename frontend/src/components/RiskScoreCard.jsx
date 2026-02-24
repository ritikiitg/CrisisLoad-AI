import { MapPin } from 'lucide-react';

function getBarClass(value, invert = false) {
    if (invert) {
        if (value < 0.3) return 'high';
        if (value < 0.5) return 'mid';
        return 'low';
    }
    if (value > 0.7) return 'high';
    if (value > 0.4) return 'mid';
    return 'low';
}

const COUNTRY_FLAGS = {
    'Lebanon': '🇱🇧',
    'Palestine': '🇵🇸',
    'Türkiye': '🇹🇷',
    'Italy': '🇮🇹',
    'Spain': '🇪🇸',
};

export default function RiskScoreCard({ hospital, onClick }) {
    const prob = hospital.prediction?.overload_probability || 0;
    const risk = hospital.prediction?.risk_level || 'Green';
    const metrics = hospital.metrics || {};
    const riskClass = risk.toLowerCase();

    return (
        <div
            className={`glass-card risk-card risk-${riskClass} fade-in`}
            onClick={() => onClick(hospital.id)}
        >
            <div className="risk-card-header">
                <h3>{hospital.name}</h3>
                <span className="country-badge">
                    {COUNTRY_FLAGS[hospital.country] || '🌍'} {hospital.country}
                </span>
            </div>

            <div className="risk-gauge">
                <div className={`risk-circle ${riskClass}`}>
                    {Math.round(prob * 100)}%
                    <small>risk</small>
                </div>
                <div className="risk-label">
                    <span className={`level ${riskClass}`}>{risk} Alert</span>
                    <span className="beds">
                        <MapPin size={12} /> {hospital.total_beds} beds · {hospital.icu_beds} ICU
                    </span>
                </div>
            </div>

            <div className="metric-bars">
                <div className="metric-bar">
                    <label>Bed Occupancy</label>
                    <div className="bar-track">
                        <div
                            className={`bar-fill ${getBarClass(metrics.bed_occupancy_rate || 0)}`}
                            style={{ width: `${(metrics.bed_occupancy_rate || 0) * 100}%` }}
                        />
                    </div>
                </div>
                <div className="metric-bar">
                    <label>ICU Usage</label>
                    <div className="bar-track">
                        <div
                            className={`bar-fill ${getBarClass(metrics.icu_usage_rate || 0)}`}
                            style={{ width: `${(metrics.icu_usage_rate || 0) * 100}%` }}
                        />
                    </div>
                </div>
                <div className="metric-bar">
                    <label>ER Inflow</label>
                    <div className="bar-track">
                        <div
                            className={`bar-fill ${getBarClass(metrics.er_inflow_rate || 0)}`}
                            style={{ width: `${(metrics.er_inflow_rate || 0) * 100}%` }}
                        />
                    </div>
                </div>
                <div className="metric-bar">
                    <label>Supply Left</label>
                    <div className="bar-track">
                        <div
                            className={`bar-fill ${getBarClass(metrics.supply_remaining_percent || 0, true)}`}
                            style={{ width: `${(metrics.supply_remaining_percent || 0) * 100}%` }}
                        />
                    </div>
                </div>
            </div>
        </div>
    );
}
