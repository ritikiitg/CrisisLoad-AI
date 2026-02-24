import { Activity, Sun, Moon } from 'lucide-react';

export default function Navbar({ theme, onToggleTheme }) {
    return (
        <nav className="navbar">
            <div className="navbar-brand">
                <div className="logo-icon">
                    <Activity size={20} color="#fff" />
                </div>
                <div>
                    <h1>CrisisLoad AI</h1>
                    <div className="tagline">Mediterranean Emergency Resilience</div>
                </div>
            </div>
            <div className="navbar-status">
                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>System Active</span>
                <div className="status-dot" />
                <button
                    className="theme-toggle"
                    onClick={onToggleTheme}
                    title={theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
                >
                    {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
                </button>
            </div>
        </nav>
    );
}
