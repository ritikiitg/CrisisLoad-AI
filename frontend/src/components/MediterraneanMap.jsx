import { Globe } from 'lucide-react';

/**
 * Mediterranean Map — Simplified SVG with hospital markers.
 * Maps real lat/lon to approximate pixel positions.
 */

// Bounding box for our Mediterranean region of interest
const MAP_BOUNDS = {
    minLat: 29.0,
    maxLat: 47.0,
    minLon: -5.0,
    maxLon: 40.0,
};

function latLonToPosition(lat, lon, width, height) {
    const x = ((lon - MAP_BOUNDS.minLon) / (MAP_BOUNDS.maxLon - MAP_BOUNDS.minLon)) * width;
    const y = ((MAP_BOUNDS.maxLat - lat) / (MAP_BOUNDS.maxLat - MAP_BOUNDS.minLat)) * height;
    return { x, y };
}

export default function MediterraneanMap({ hospitals, onHospitalClick }) {
    const width = 100; // percentage
    const height = 350;

    return (
        <div className="map-container glass-card">
            <h3><Globe size={16} /> Mediterranean Region Overview</h3>
            <div className="map-wrapper">
                {/* Background SVG map outline */}
                <svg
                    viewBox="0 0 900 350"
                    style={{
                        position: 'absolute',
                        top: 0,
                        left: 0,
                        width: '100%',
                        height: '100%',
                        opacity: 0.15,
                    }}
                >
                    {/* Simplified Mediterranean coastline */}
                    <path
                        d="M0,120 Q100,100 180,130 T350,110 Q400,100 450,120 T550,105 Q600,95 650,110 T780,100 Q830,95 900,105"
                        fill="none"
                        stroke="var(--accent-cyan)"
                        strokeWidth="2"
                    />
                    <path
                        d="M0,180 Q80,200 160,170 T320,190 Q380,200 440,180 T600,200 Q700,210 800,190 L900,195"
                        fill="none"
                        stroke="var(--accent-cyan)"
                        strokeWidth="1.5"
                    />
                    {/* Country outlines (simplified) */}
                    {/* Spain */}
                    <ellipse cx="120" cy="140" rx="60" ry="40" fill="rgba(6,182,212,0.03)" stroke="rgba(6,182,212,0.1)" />
                    {/* Italy */}
                    <ellipse cx="380" cy="120" rx="40" ry="60" fill="rgba(6,182,212,0.03)" stroke="rgba(6,182,212,0.1)" />
                    {/* Türkiye */}
                    <ellipse cx="620" cy="140" rx="80" ry="40" fill="rgba(6,182,212,0.03)" stroke="rgba(6,182,212,0.1)" />
                    {/* Lebanon/Palestine */}
                    <ellipse cx="700" cy="210" rx="30" ry="45" fill="rgba(6,182,212,0.03)" stroke="rgba(6,182,212,0.1)" />

                    {/* Country labels */}
                    <text x="100" y="145" fill="rgba(148,163,184,0.4)" fontSize="12" fontFamily="Inter">Spain</text>
                    <text x="360" y="115" fill="rgba(148,163,184,0.4)" fontSize="12" fontFamily="Inter">Italy</text>
                    <text x="580" y="135" fill="rgba(148,163,184,0.4)" fontSize="12" fontFamily="Inter">Türkiye</text>
                    <text x="680" y="195" fill="rgba(148,163,184,0.4)" fontSize="10" fontFamily="Inter">Lebanon</text>
                    <text x="680" y="240" fill="rgba(148,163,184,0.4)" fontSize="10" fontFamily="Inter">Palestine</text>

                    {/* Mediterranean Sea label */}
                    <text x="350" y="220" fill="rgba(6,182,212,0.15)" fontSize="18" fontFamily="Inter" fontStyle="italic">
                        Mediterranean Sea
                    </text>
                </svg>

                {/* Hospital markers */}
                {hospitals.map((h) => {
                    const risk = h.prediction?.risk_level?.toLowerCase() || 'green';
                    const pos = latLonToPosition(h.lat, h.lon, 900, 350);
                    const prob = h.prediction?.overload_probability || 0;

                    return (
                        <div
                            key={h.id}
                            className="map-marker"
                            style={{
                                left: `${(pos.x / 900) * 100}%`,
                                top: `${(pos.y / 350) * 100}%`,
                            }}
                            onClick={() => onHospitalClick(h.id)}
                        >
                            <div className={`dot ${risk}`} />
                            {risk === 'red' && <div className={`pulse-ring ${risk}`} />}
                            <div className="tooltip">
                                <strong>{h.name}</strong>
                                <br />
                                Risk: {Math.round(prob * 100)}% ({h.prediction?.risk_level})
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
