import { useState, useEffect, useCallback } from 'react';
import { AlertTriangle, Shield, Activity, Globe } from 'lucide-react';
import { api } from '../api/client';
import RiskScoreCard from './RiskScoreCard';
import MediterraneanMap from './MediterraneanMap';
import ScenarioSwitcher from './ScenarioSwitcher';

const COUNTRIES = [
    { id: null, label: 'All Countries', flag: '🌍' },
    { id: 'Lebanon', label: 'Lebanon', flag: '🇱🇧' },
    { id: 'Palestine', label: 'Palestine', flag: '🇵🇸' },
    { id: 'Türkiye', label: 'Türkiye', flag: '🇹🇷' },
    { id: 'Italy', label: 'Italy', flag: '🇮🇹' },
    { id: 'Spain', label: 'Spain', flag: '🇪🇸' },
];

export default function Dashboard({ onSelectHospital }) {
    const [hospitals, setHospitals] = useState([]);
    const [allHospitals, setAllHospitals] = useState([]);
    const [summary, setSummary] = useState({ red: 0, amber: 0, green: 0 });
    const [activeScenario, setActiveScenario] = useState('normal');
    const [selectedCountry, setSelectedCountry] = useState(null);
    const [loading, setLoading] = useState(true);
    const [simulating, setSimulating] = useState(false);
    const [error, setError] = useState(null);

    const fetchHospitals = useCallback(async () => {
        try {
            const data = await api.getHospitals();
            setAllHospitals(data.hospitals || []);
            // Apply country filter client-side for speed
            const filtered = selectedCountry
                ? (data.hospitals || []).filter((h) => h.country === selectedCountry)
                : data.hospitals || [];
            setHospitals(filtered);
            // Summary counts from filtered view
            setSummary({
                red: filtered.filter((r) => r.prediction?.risk_level === 'Red').length,
                amber: filtered.filter((r) => r.prediction?.risk_level === 'Amber').length,
                green: filtered.filter((r) => r.prediction?.risk_level === 'Green').length,
            });
            setError(null);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }, [selectedCountry]);

    useEffect(() => {
        fetchHospitals();
        const interval = setInterval(fetchHospitals, 30000);
        return () => clearInterval(interval);
    }, [fetchHospitals]);

    // Re-filter when country changes (using cached allHospitals)
    useEffect(() => {
        if (allHospitals.length === 0) return;
        const filtered = selectedCountry
            ? allHospitals.filter((h) => h.country === selectedCountry)
            : allHospitals;
        setHospitals(filtered);
        setSummary({
            red: filtered.filter((r) => r.prediction?.risk_level === 'Red').length,
            amber: filtered.filter((r) => r.prediction?.risk_level === 'Amber').length,
            green: filtered.filter((r) => r.prediction?.risk_level === 'Green').length,
        });
    }, [selectedCountry, allHospitals]);

    const handleSimulate = async (scenarioId) => {
        if (scenarioId === 'normal') {
            setActiveScenario('normal');
            setLoading(true);
            await fetchHospitals();
            return;
        }

        setSimulating(true);
        setActiveScenario(scenarioId);
        try {
            const data = await api.simulate(scenarioId);
            const simHospitals = data.results.map((r) => ({
                id: r.hospital_id,
                name: r.hospital_name,
                country: r.country,
                total_beds: allHospitals.find((h) => h.id === r.hospital_id)?.total_beds || 0,
                icu_beds: allHospitals.find((h) => h.id === r.hospital_id)?.icu_beds || 0,
                lat: allHospitals.find((h) => h.id === r.hospital_id)?.lat || 0,
                lon: allHospitals.find((h) => h.id === r.hospital_id)?.lon || 0,
                metrics: r.metrics,
                prediction: r.prediction,
            }));

            // Apply country filter to simulation results too
            const filtered = selectedCountry
                ? simHospitals.filter((h) => h.country === selectedCountry)
                : simHospitals;
            setAllHospitals(simHospitals);
            setHospitals(filtered);
            setSummary({
                red: filtered.filter((r) => r.prediction?.risk_level === 'Red').length,
                amber: filtered.filter((r) => r.prediction?.risk_level === 'Amber').length,
                green: filtered.filter((r) => r.prediction?.risk_level === 'Green').length,
            });
        } catch (err) {
            setError(err.message);
        } finally {
            setSimulating(false);
        }
    };

    if (loading && hospitals.length === 0) {
        return (
            <div className="dashboard">
                <div className="loading">
                    <div className="spinner" />
                    <span>Connecting to CrisisLoad AI engine...</span>
                </div>
            </div>
        );
    }

    if (error && hospitals.length === 0) {
        return (
            <div className="dashboard">
                <div className="loading">
                    <AlertTriangle size={40} color="var(--risk-red)" />
                    <p style={{ color: 'var(--risk-red)' }}>Failed to connect to backend</p>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>{error}</p>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>
                        Make sure the backend is running: <code>python -m uvicorn main:app --reload</code>
                    </p>
                    <button className="scenario-btn" onClick={fetchHospitals} style={{ marginTop: 12 }}>
                        Retry Connection
                    </button>
                </div>
            </div>
        );
    }

    const total = hospitals.length;

    return (
        <div className="dashboard fade-in">
            {/* Header */}
            <div className="dashboard-header">
                <div>
                    <h2 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: 4 }}>
                        Hospital Risk Dashboard
                    </h2>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>
                        Monitoring {total} hospital{total !== 1 ? 's' : ''}
                        {selectedCountry ? ` in ${selectedCountry}` : ' across 5 Mediterranean countries'}
                        {activeScenario !== 'normal' && (
                            <span style={{ color: 'var(--risk-amber)', marginLeft: 8 }}>
                                ⚡ Simulating: {activeScenario.toUpperCase()}
                            </span>
                        )}
                    </p>
                </div>

                <div className="summary-bar">
                    <div className="summary-item red">
                        <AlertTriangle size={16} color="var(--risk-red)" />
                        <span className="count">{summary.red}</span>
                        <span>Critical</span>
                    </div>
                    <div className="summary-item amber">
                        <Activity size={16} color="var(--risk-amber)" />
                        <span className="count">{summary.amber}</span>
                        <span>Warning</span>
                    </div>
                    <div className="summary-item green">
                        <Shield size={16} color="var(--risk-green)" />
                        <span className="count">{summary.green}</span>
                        <span>Stable</span>
                    </div>
                </div>
            </div>

            {/* Scenario Switcher */}
            <ScenarioSwitcher
                activeScenario={activeScenario}
                onSimulate={handleSimulate}
                loading={simulating}
            />

            {/* Country Filter */}
            <div className="country-filter">
                <label><Globe size={14} /> Filter by Country:</label>
                {COUNTRIES.map((c) => (
                    <button
                        key={c.id || 'all'}
                        className={`country-btn ${selectedCountry === c.id ? 'active' : ''}`}
                        onClick={() => setSelectedCountry(c.id)}
                    >
                        {c.flag} {c.label}
                    </button>
                ))}
            </div>

            {/* Mediterranean Map */}
            <div style={{ marginTop: 24 }}>
                <MediterraneanMap
                    hospitals={hospitals}
                    onHospitalClick={onSelectHospital}
                />
            </div>

            {/* Hospital Grid */}
            <div className="hospital-grid">
                {hospitals.map((hospital) => (
                    <RiskScoreCard
                        key={hospital.id}
                        hospital={hospital}
                        onClick={onSelectHospital}
                    />
                ))}
            </div>

            {hospitals.length === 0 && (
                <div className="loading" style={{ padding: 32 }}>
                    <p style={{ color: 'var(--text-muted)' }}>
                        No hospitals found{selectedCountry ? ` in ${selectedCountry}` : ''}.
                    </p>
                </div>
            )}
        </div>
    );
}
