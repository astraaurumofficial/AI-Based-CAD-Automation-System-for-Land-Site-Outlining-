import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import SiteDetail from './pages/SiteDetail';
import AllProjects from './pages/AllProjects';
import CADModels from './pages/CADModels';
import Regulations from './pages/Regulations';
import Analytics from './pages/Analytics';
import Sidebar from './components/Sidebar';
import TopHeader from './components/TopHeader';

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    const role = localStorage.getItem('role');
    const fullName = localStorage.getItem('full_name');
    if (token) {
      setUser({ token, role, fullName });
    }
    setLoading(false);
  }, []);

  const handleLogin = (userData) => {
    localStorage.setItem('token', userData.access_token);
    localStorage.setItem('role', userData.role);
    localStorage.setItem('full_name', userData.full_name);
    setUser({ 
      token: userData.access_token, 
      role: userData.role, 
      fullName: userData.full_name 
    });
  };

  const handleLogout = () => {
    localStorage.clear();
    setUser(null);
  };

  if (loading) return <div className="loading">Loading...</div>;

  return (
    <Router>
      {user ? (
        <div className="app-layout">
          <Sidebar user={user} onLogout={handleLogout} />
          <div className="main-wrapper">
            <TopHeader user={user} />
            <main className="main-content">
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/projects" element={<AllProjects />} />
                <Route path="/cad-models" element={<CADModels />} />
                <Route path="/regulations" element={<Regulations />} />
                <Route path="/analytics" element={<Analytics />} />
                <Route path="/site/:id" element={<SiteDetail />} />
                <Route path="*" element={<Navigate to="/" />} />
              </Routes>
            </main>
          </div>
        </div>
      ) : (
        <Routes>
          <Route path="/login" element={<Login onLogin={handleLogin} />} />
          <Route path="*" element={<Navigate to="/login" />} />
        </Routes>
      )}
    </Router>
  );
}

export default App;
