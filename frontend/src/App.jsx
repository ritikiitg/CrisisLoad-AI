import { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import Dashboard from './components/Dashboard';
import HospitalDetail from './components/HospitalDetail';

export default function App() {
  const [selectedHospital, setSelectedHospital] = useState(null);
  const [theme, setTheme] = useState(() => {
    return localStorage.getItem('crisisload-theme') || 'dark';
  });

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('crisisload-theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'));
  };

  return (
    <div>
      <Navbar theme={theme} onToggleTheme={toggleTheme} />
      {selectedHospital ? (
        <HospitalDetail
          hospitalId={selectedHospital}
          onBack={() => setSelectedHospital(null)}
        />
      ) : (
        <Dashboard onSelectHospital={setSelectedHospital} />
      )}
    </div>
  );
}
