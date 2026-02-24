import { useState } from 'react';
import { Zap } from 'lucide-react';

const SCENARIOS = [
    { id: 'normal', label: 'Normal', icon: '🟢' },
    { id: 'earthquake', label: 'Earthquake', icon: '🌍' },
    { id: 'flood', label: 'Flood', icon: '🌊' },
    { id: 'conflict', label: 'Conflict', icon: '⚔️' },
    { id: 'epidemic', label: 'Epidemic', icon: '🦠' },
    { id: 'heatwave', label: 'Heatwave', icon: '🔥' },
];

export default function ScenarioSwitcher({ activeScenario, onSimulate, loading }) {
    return (
        <div className="scenario-switcher">
            <label><Zap size={14} /> Simulate Crisis:</label>
            {SCENARIOS.map((s) => (
                <button
                    key={s.id}
                    className={`scenario-btn ${activeScenario === s.id ? `active ${s.id}` : ''}`}
                    onClick={() => onSimulate(s.id)}
                    disabled={loading}
                >
                    {s.icon} {s.label}
                </button>
            ))}
        </div>
    );
}
