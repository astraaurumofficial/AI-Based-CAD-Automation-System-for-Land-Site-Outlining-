import React, { useState, useEffect } from 'react';
import { sitesApi } from '../services/api';
import { Plus, Search, FileText, MapPin, Calendar, ArrowRight, Loader2 } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

const Dashboard = () => {
  const [sites, setSites] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [newSite, setNewSite] = useState({ 
    name: '', 
    district: '', 
    taluk: '', 
    description: '',
    land_usage_code: ''
  });
  const navigate = useNavigate();

  useEffect(() => {
    fetchSites();
  }, []);

  const fetchSites = async () => {
    try {
      const response = await sitesApi.list();
      setSites(response.data);
    } catch (err) {
      console.error('Failed to fetch sites', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateSite = async (e) => {
    e.preventDefault();
    try {
      const response = await sitesApi.create(newSite);
      setSites([response.data, ...sites]);
      setIsModalOpen(false);
      navigate(`/site/${response.data.id}`);
    } catch (err) {
      const errorMsg = err.response?.data?.detail || err.message;
      alert(`Error creating site: ${errorMsg}`);
    }
  };

  const getStatusBadge = (status) => {
    const classMap = {
      'pending': 'badge-pending',
      'processing': 'badge-processing',
      'completed': 'badge-completed',
      'failed': 'badge-failed',
      'needs_clarification': 'badge-clarification'
    };
    return <span className={`badge ${classMap[status] || ''}`}>{status.replace('_', ' ')}</span>;
  };

  return (
    <div className="dashboard container">
      <header className="page-header">
        <div className="header-text">
          <h1>Project Dashboard</h1>
          <p>Manage your land survey and CAD automation projects</p>
        </div>
        <button className="btn-primary add-btn" onClick={() => setIsModalOpen(true)}>
          <Plus size={18} /> New Site
        </button>
      </header>

      <div className="stats-grid">
        <div className="stat-card blue">
          <span className="stat-label">Total Projects</span>
          <span className="stat-value">{sites.length}</span>
        </div>
        <div className="stat-card green">
          <span className="stat-label">Completed</span>
          <span className="stat-value">{sites.filter(s => s.status === 'completed').length}</span>
        </div>
        <div className="stat-card orange">
          <span className="stat-label">In Progress</span>
          <span className="stat-value">{sites.filter(s => s.status === 'processing' || s.status === 'needs_clarification').length}</span>
        </div>
        <div className="stat-card red">
          <span className="stat-label">System Errors</span>
          <span className="stat-value">{sites.filter(s => s.status === 'failed').length}</span>
        </div>
      </div>

      <div className="sites-list-container glass">
        <div className="list-header">
          <h2>Recent Projects</h2>
          <div className="search-box">
            <Search size={16} />
            <input type="text" placeholder="Search projects..." />
          </div>
        </div>

        {loading ? (
          <div className="list-loading"><Loader2 className="spinner" /> Loading projects...</div>
        ) : sites.length === 0 ? (
          <div className="empty-state">
            <p>No projects found. Click "New Site" to begin.</p>
          </div>
        ) : (
          <div className="sites-grid">
            {sites.map(site => (
              <div key={site.id} className="site-card card" onClick={() => navigate(`/site/${site.id}`)}>
                <div className="site-card-header">
                  <h3>{site.name}</h3>
                  {getStatusBadge(site.status)}
                </div>
                <div className="site-info">
                  <div className="info-item">
                    <MapPin size={14} /> <span>{site.district}, {site.taluk}</span>
                  </div>
                  <div className="info-item">
                    <Calendar size={14} /> <span>{new Date(site.created_at).toLocaleDateString()}</span>
                  </div>
                </div>
                <div className="site-card-footer">
                  <span className="view-link">Open Project <ArrowRight size={14} /></span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {isModalOpen && (
        <div className="modal-overlay">
          <div className="modal card glass animate-fade-in">
            <h2>Create New Project</h2>
            <form onSubmit={handleCreateSite}>
              <div className="form-group">
                <label>Site Name</label>
                <input required value={newSite.name} onChange={e => setNewSite(prev => ({...prev, name: e.target.value}))} placeholder="e.g. Green Valley Plot A" />
              </div>
              <div className="form-row">
                <div className="form-group">
                  <label>District</label>
                  <input value={newSite.district} onChange={e => setNewSite(prev => ({...prev, district: e.target.value}))} placeholder="District" />
                </div>
                <div className="form-group">
                  <label>Taluk</label>
                  <input value={newSite.taluk} onChange={e => setNewSite(prev => ({...prev, taluk: e.target.value}))} placeholder="Taluk" />
                </div>
              </div>
              <div className="form-group">
                <label>Land Usage Type</label>
                <select 
                  value={newSite.land_usage_code} 
                  onChange={e => setNewSite(prev => ({...prev, land_usage_code: e.target.value}))}
                  className="form-input"
                >
                  <option value="">Select Type...</option>
                  <option value="RESIDENTIAL">Residential</option>
                  <option value="INDUSTRIAL">Industrial</option>
                  <option value="COMMERCIAL">Commercial</option>
                  <option value="CRZ">Coastal Regulation Zone</option>
                </select>
              </div>
              <div className="form-group">
                <label>Description</label>
                <textarea className="form-input" value={newSite.description} onChange={e => setNewSite(prev => ({...prev, description: e.target.value}))} placeholder="Project details..." />
              </div>
              <div className="modal-actions">
                <button type="button" className="btn-ghost" onClick={() => setIsModalOpen(false)}>Cancel</button>
                <button type="submit" className="btn-primary">Create Project</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
