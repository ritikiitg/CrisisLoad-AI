import { useState } from 'react';
import { Sparkles } from 'lucide-react';
import { api } from '../api/client';

export default function GeminiInsight({ hospitalId }) {
    const [analysis, setAnalysis] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const analyze = async () => {
        setLoading(true);
        setError(null);
        try {
            const data = await api.analyzeWithGemini(hospitalId);
            setAnalysis(data.analysis);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="gemini-card glass-card">
            <h3><Sparkles size={16} /> Gemini AI Crisis Analysis</h3>

            {!analysis && !loading && (
                <div style={{ textAlign: 'center', padding: '20px 0' }}>
                    <p style={{ color: 'var(--text-muted)', marginBottom: 16, fontSize: '0.85rem' }}>
                        Get AI-powered crisis intelligence and recommendations
                    </p>
                    <button className="gemini-btn" onClick={analyze}>
                        <Sparkles size={14} style={{ marginRight: 6, verticalAlign: 'middle' }} />
                        Analyze with Gemini AI
                    </button>
                </div>
            )}

            {loading && (
                <div className="loading">
                    <div className="spinner" />
                    <span>Gemini is analyzing crisis data...</span>
                </div>
            )}

            {error && (
                <div style={{ color: 'var(--risk-red)', padding: 16, fontSize: '0.85rem' }}>
                    ⚠️ {error}
                    <br />
                    <button className="gemini-btn" onClick={analyze} style={{ marginTop: 12 }}>
                        Retry
                    </button>
                </div>
            )}

            {analysis && !loading && (
                <div className="fade-in">
                    {analysis.situation && (
                        <div style={{ marginBottom: 16 }}>
                            <div style={{
                                fontSize: '0.75rem',
                                color: 'var(--text-muted)',
                                textTransform: 'uppercase',
                                letterSpacing: '1px',
                                marginBottom: 6
                            }}>
                                Situation Assessment
                            </div>
                            <p className="insight-text">{analysis.situation}</p>
                        </div>
                    )}

                    {analysis.critical_factors?.length > 0 && (
                        <div style={{ marginBottom: 16 }}>
                            <div style={{
                                fontSize: '0.75rem',
                                color: 'var(--text-muted)',
                                textTransform: 'uppercase',
                                letterSpacing: '1px',
                                marginBottom: 6
                            }}>
                                Critical Factors
                            </div>
                            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                                {analysis.critical_factors.map((f, i) => (
                                    <span
                                        key={i}
                                        style={{
                                            padding: '4px 10px',
                                            background: 'rgba(239,68,68,0.1)',
                                            border: '1px solid rgba(239,68,68,0.2)',
                                            borderRadius: '6px',
                                            fontSize: '0.75rem',
                                            color: 'var(--risk-red)',
                                        }}
                                    >
                                        {f}
                                    </span>
                                ))}
                            </div>
                        </div>
                    )}

                    {analysis.recommendations?.length > 0 && (
                        <div style={{ marginBottom: 16 }}>
                            <div style={{
                                fontSize: '0.75rem',
                                color: 'var(--text-muted)',
                                textTransform: 'uppercase',
                                letterSpacing: '1px',
                                marginBottom: 6
                            }}>
                                Recommendations
                            </div>
                            {analysis.recommendations.map((r, i) => (
                                <div className="recommendation" key={i}>
                                    <strong>#{i + 1}</strong> — {r}
                                </div>
                            ))}
                        </div>
                    )}

                    {analysis.forecast && (
                        <div style={{ marginBottom: 16 }}>
                            <div style={{
                                fontSize: '0.75rem',
                                color: 'var(--text-muted)',
                                textTransform: 'uppercase',
                                letterSpacing: '1px',
                                marginBottom: 6
                            }}>
                                48h Forecast
                            </div>
                            <p className="insight-text">📊 {analysis.forecast}</p>
                        </div>
                    )}

                    {analysis.coordination && (
                        <div>
                            <div style={{
                                fontSize: '0.75rem',
                                color: 'var(--text-muted)',
                                textTransform: 'uppercase',
                                letterSpacing: '1px',
                                marginBottom: 6
                            }}>
                                Coordination Advisory
                            </div>
                            <p className="insight-text">🤝 {analysis.coordination}</p>
                        </div>
                    )}

                    <div style={{ marginTop: 16, textAlign: 'right' }}>
                        <button className="gemini-btn" onClick={analyze}>
                            Re-analyze
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}
