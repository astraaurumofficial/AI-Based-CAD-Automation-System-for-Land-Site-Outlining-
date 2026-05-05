import React, { useState, useEffect } from 'react';
import { sitesApi } from '../services/api';
import { Layers, Download, ExternalLink, Loader2, Map } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

const CADModels = () => {
  const [sites, setSites] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchSites();
  }, []);

  const fetchSites = async () => {
    try {
      const response = await sitesApi.list();
      // Filter only completed projects which have generated CAD models
      setSites(response.data.filter(s => s.status === 'completed'));
    } catch (err) {
      console.error('Failed to fetch sites', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="dashboard">
      <header className="page-header">
        <div className="header-text">
          <h1>CAD Models Gallery</h1>
          <p>Access generated DWG, PDF, and 3D models for completed projects</p>
        </div>
      </header>

      {loading ? (
        <div className="list-loading"><Loader2 className="spinner" /> Loading models...</div>
      ) : sites.length === 0 ? (
        <div className="empty-state card">
          <Layers size={48} strokeWidth={1} />
          <p>No completed CAD models available yet.</p>
        </div>
      ) : (
        <div className="models-grid">
          {sites.map(site => (
            <div key={site.id} className="model-card card">
              <div className="model-preview">
                <Map size={48} className="map-icon" />
                <div className="overlay">
                  <button className="btn-view" onClick={() => navigate(`/site/${site.id}`)}>
                    <ExternalLink size={18} /> Open Project
                  </button>
                </div>
              </div>
              <div className="model-details">
                <h3>{site.name}</h3>
                <div className="model-meta">
                  <span>{site.district}</span>
                  <span className="dot"></span>
                  <span>{new Date(site.created_at).toLocaleDateString()}</span>
                </div>
                <div className="model-actions">
                  <a href={`http://localhost:8000/outputs/${site.id}.dwg`} download className="action-link dwg">
                    <Download size={14} /> DWG
                  </a>
                  <a href={`http://localhost:8000/outputs/${site.id}.pdf`} download className="action-link pdf">
                    <Download size={14} /> PDF
                  </a>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      <style jsx>{`
        .models-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
          gap: 2rem;
        }
        .model-card {
          padding: 0 !important;
          overflow: hidden;
          display: flex;
          flex-direction: column;
        }
        .model-preview {
          height: 180px;
          background: #f0f4f8;
          display: flex;
          align-items: center;
          justify-content: center;
          position: relative;
          color: #cbd5e1;
        }
        .overlay {
          position: absolute;
          inset: 0;
          background: rgba(17, 24, 39, 0.6);
          display: flex;
          align-items: center;
          justify-content: center;
          opacity: 0;
          transition: opacity 0.2s;
        }
        .model-preview:hover .overlay { opacity: 1; }
        .btn-view {
          background: white;
          border: none;
          padding: 0.6rem 1.2rem;
          border-radius: 8px;
          display: flex;
          align-items: center;
          gap: 0.5rem;
          font-weight: 600;
          font-size: 0.85rem;
          color: var(--sidebar-bg);
        }
        .model-details { padding: 1.5rem; }
        .model-details h3 { font-size: 1.1rem; margin-bottom: 0.4rem; color: var(--text-primary); }
        .model-meta { display: flex; align-items: center; gap: 0.8rem; font-size: 0.8rem; color: var(--text-secondary); margin-bottom: 1.2rem; }
        .dot { width: 4px; height: 4px; background: #cbd5e1; border-radius: 50%; }
        .model-actions { display: flex; gap: 1rem; }
        .action-link {
          flex: 1;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 0.5rem;
          padding: 0.5rem;
          border-radius: 6px;
          text-decoration: none;
          font-size: 0.8rem;
          font-weight: 600;
          transition: all 0.2s;
        }
        .action-link.dwg { background: #eff6ff; color: #1d4ed8; border: 1px solid #dbeafe; }
        .action-link.pdf { background: #fef2f2; color: #dc2626; border: 1px solid #fee2e2; }
        .action-link:hover { transform: translateY(-1px); box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); }
      `}</style>
    </div>
  );
};

export default CADModels;
