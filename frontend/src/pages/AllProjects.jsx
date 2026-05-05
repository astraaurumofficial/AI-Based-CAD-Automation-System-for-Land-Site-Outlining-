import React, { useState, useEffect } from 'react';
import { sitesApi } from '../services/api';
import { Search, MapPin, Calendar, ArrowRight, Loader2 } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

const AllProjects = () => {
  const [sites, setSites] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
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

  const filteredSites = sites.filter(s => 
    s.name.toLowerCase().includes(search.toLowerCase()) ||
    s.district?.toLowerCase().includes(search.toLowerCase()) ||
    s.taluk?.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="dashboard">
      <header className="page-header">
        <div className="header-text">
          <h1>All Projects</h1>
          <p>Browse and manage all land automation records</p>
        </div>
      </header>

      <div className="sites-list-container card">
        <div className="list-header">
          <div className="search-box">
            <Search size={16} />
            <input 
              type="text" 
              placeholder="Filter by name, district or taluk..." 
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <span className="results-count">{filteredSites.length} Projects found</span>
        </div>

        {loading ? (
          <div className="list-loading"><Loader2 className="spinner" /> Loading database...</div>
        ) : filteredSites.length === 0 ? (
          <div className="empty-state">No matching projects found.</div>
        ) : (
          <div className="sites-grid">
            {filteredSites.map(site => (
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
                  <span className="view-link">View Details <ArrowRight size={14} /></span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
      
      <style jsx>{`
        .results-count { font-size: 0.85rem; color: var(--text-secondary); font-weight: 500; }
      `}</style>
    </div>
  );
};

export default AllProjects;
