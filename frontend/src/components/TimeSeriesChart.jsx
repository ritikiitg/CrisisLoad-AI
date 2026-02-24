import { useState } from 'react';
import {
    AreaChart,
    Area,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    Legend,
} from 'recharts';

const METRICS = [
    { key: 'bed_occupancy_rate', label: 'Bed Occupancy', color: '#3b82f6' },
    { key: 'icu_usage_rate', label: 'ICU Usage', color: '#ef4444' },
    { key: 'er_inflow_rate', label: 'ER Inflow', color: '#f59e0b' },
    { key: 'ambulance_rate', label: 'Ambulance Rate', color: '#8b5cf6' },
    { key: 'supply_remaining_percent', label: 'Supply Left', color: '#22c55e' },
    { key: 'staff_availability_ratio', label: 'Staff Avail.', color: '#06b6d4' },
    { key: 'infrastructure_risk_score', label: 'Infra Risk', color: '#f97316' },
];

function formatTime(ts) {
    try {
        const d = new Date(ts);
        return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch {
        return '';
    }
}

const CustomTooltip = ({ active, payload, label }) => {
    if (!active || !payload?.length) return null;
    return (
        <div
            style={{
                background: 'rgba(17,24,39,0.95)',
                border: '1px solid rgba(255,255,255,0.1)',
                borderRadius: '8px',
                padding: '12px',
                fontSize: '0.75rem',
            }}
        >
            <p style={{ color: '#94a3b8', marginBottom: 6 }}>{label}</p>
            {payload.map((p) => (
                <p key={p.dataKey} style={{ color: p.color }}>
                    {p.name}: {(p.value * 100).toFixed(1)}%
                </p>
            ))}
        </div>
    );
};

export default function TimeSeriesChart({ history, title }) {
    const [activeMetrics, setActiveMetrics] = useState(['bed_occupancy_rate', 'icu_usage_rate']);

    const toggleMetric = (key) => {
        setActiveMetrics((prev) =>
            prev.includes(key) ? prev.filter((k) => k !== key) : [...prev, key]
        );
    };

    const chartData = (history || []).map((point) => ({
        ...point,
        time: formatTime(point.timestamp),
    }));

    return (
        <div className="chart-container glass-card">
            <h3>{title || 'Metrics Timeline'}</h3>
            <div className="chart-toggles">
                {METRICS.map((m) => (
                    <button
                        key={m.key}
                        className={`chart-toggle ${activeMetrics.includes(m.key) ? 'active' : ''}`}
                        onClick={() => toggleMetric(m.key)}
                        style={activeMetrics.includes(m.key) ? { background: m.color, borderColor: m.color } : {}}
                    >
                        {m.label}
                    </button>
                ))}
            </div>
            <ResponsiveContainer width="100%" height={280}>
                <AreaChart data={chartData}>
                    <defs>
                        {METRICS.map((m) => (
                            <linearGradient key={m.key} id={`grad-${m.key}`} x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor={m.color} stopOpacity={0.3} />
                                <stop offset="95%" stopColor={m.color} stopOpacity={0} />
                            </linearGradient>
                        ))}
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
                    <XAxis
                        dataKey="time"
                        stroke="#64748b"
                        fontSize={10}
                        tickLine={false}
                        interval="preserveStartEnd"
                    />
                    <YAxis
                        stroke="#64748b"
                        fontSize={10}
                        tickLine={false}
                        tickFormatter={(v) => `${(v * 100).toFixed(0)}%`}
                        domain={[0, 1]}
                    />
                    <Tooltip content={<CustomTooltip />} />
                    {METRICS.filter((m) => activeMetrics.includes(m.key)).map((m) => (
                        <Area
                            key={m.key}
                            type="monotone"
                            dataKey={m.key}
                            stroke={m.color}
                            fill={`url(#grad-${m.key})`}
                            strokeWidth={2}
                            dot={false}
                            name={m.label}
                        />
                    ))}
                </AreaChart>
            </ResponsiveContainer>
        </div>
    );
}
