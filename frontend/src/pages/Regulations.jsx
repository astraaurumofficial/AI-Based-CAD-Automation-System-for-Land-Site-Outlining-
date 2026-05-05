import React, { useState, useEffect } from 'react';
import { regulationsApi } from '../services/api';
import { Scale, ShieldCheck, AlertCircle, Search, Filter, Loader2, BookOpen } from 'lucide-react';

const Regulations = () => {
  const [regulations, setRegulations] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [activeCategory, setActiveCategory] = useState('all');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [regRes, catRes] = await Promise.all([
        regulationsApi.list(),
        regulationsApi.listCategories()
      ]);
      setRegulations(regRes.data);
      setCategories(catRes.data);
    } catch (err) {
      console.error('Failed to fetch regulations', err);
    } finally {
      setLoading(false);
    }
  };

  const filteredRegs = regulations.filter(r => {
    const matchesSearch = r.title.toLowerCase().includes(search.toLowerCase()) || 
                         r.code.toLowerCase().includes(search.toLowerCase());
    const matchesCategory = activeCategory === 'all' || r.category_id === activeCategory;
    return matchesSearch && matchesCategory;
  });

  return (
    <div className="dashboard">
      <header className="page-header">
        <div className="header-text">
          <h1>Regulatory Compliance</h1>
          <p>Government standards and building codes enforced by the AI engine</p>
        </div>
      </header>

      <div className="reg-layout">
        <div className="reg-sidebar card">
          <h3 className="section-title"><Filter size={16} /> Categories</h3>
          <div className="category-list">
            <button 
              className={`cat-item ${activeCategory === 'all' ? 'active' : ''}`}
              onClick={() => setActiveCategory('all')}
            >
              All Regulations
            </button>
            {categories.map(cat => (
              <button 
                key={cat.id} 
                className={`cat-item ${activeCategory === cat.id ? 'active' : ''}`}
                onClick={() => setActiveCategory(cat.id)}
              >
                {cat.name}
              </button>
            ))}
          </div>
        </div>

        <div className="reg-main">
          <div className="search-bar card">
            <Search size={18} />
            <input 
              type="text" 
              placeholder="Search by regulation code or title..." 
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          {loading ? (
            <div className="list-loading"><Loader2 className="spinner" /> Loading regulations...</div>
          ) : filteredRegs.length === 0 ? (
            <div className="empty-state card">No regulations found for this selection.</div>
          ) : (
            <div className="regs-list">
              {filteredRegs.map(reg => (
                <div key={reg.id} className="reg-card card">
                  <div className="reg-header">
                    <div className="reg-code-box">
                      <span className="reg-code">{reg.code}</span>
                      <span className="reg-scope badge">{reg.scope}</span>
                    </div>
                    <div className="reg-status">
                      <ShieldCheck size={18} className="success-icon" />
                      <span>Active</span>
                    </div>
                  </div>
                  <h3 className="reg-title">{reg.title}</h3>
                  <p className="reg-desc">{reg.description}</p>
                  
                  <div className="reg-params">
                    <small>Constraint Parameters:</small>
                    <div className="params-grid">
                      {Object.entries(reg.constraint_parameters || {}).map(([key, val]) => (
                        <div key={key} className="param-tag">
                          <b>{key.replace('_', ' ')}:</b> {String(val)}
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="reg-footer">
                    <div className="authority">
                      <BookOpen size={14} />
                      <span>Authority: {reg.authority || 'State Planning Dept'}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <style jsx>{`
        .reg-layout { display: grid; grid-template-columns: 240px 1fr; gap: 2rem; align-items: flex-start; }
        .section-title { font-size: 0.9rem; font-weight: 700; color: var(--text-secondary); margin-bottom: 1.5rem; display: flex; align-items: center; gap: 0.5rem; text-transform: uppercase; letter-spacing: 0.5px; }
        .category-list { display: flex; flex-direction: column; gap: 0.5rem; }
        .cat-item { 
          text-align: left; background: transparent; border: none; padding: 0.8rem 1rem; border-radius: 8px; 
          color: var(--text-secondary); font-size: 0.9rem; font-weight: 500; transition: all 0.2s;
        }
        .cat-item:hover { background: #f3f4f6; color: var(--text-primary); }
        .cat-item.active { background: var(--primary-color); color: white; }
        
        .search-bar { display: flex; align-items: center; gap: 1rem; padding: 1rem 1.5rem !important; margin-bottom: 1.5rem; }
        .search-bar input { border: none; outline: none; width: 100%; font-size: 1rem; }
        
        .regs-list { display: flex; flex-direction: column; gap: 1.5rem; }
        .reg-card { transition: transform 0.2s; }
        .reg-card:hover { transform: translateX(4px); }
        .reg-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
        .reg-code-box { display: flex; align-items: center; gap: 1rem; }
        .reg-code { font-family: monospace; font-weight: 700; color: var(--primary-color); background: #eff6ff; padding: 0.2rem 0.5rem; border-radius: 4px; }
        .reg-status { display: flex; align-items: center; gap: 0.5rem; font-size: 0.8rem; font-weight: 600; color: var(--success-color); }
        .reg-title { font-size: 1.2rem; margin-bottom: 0.8rem; }
        .reg-desc { color: var(--text-secondary); font-size: 0.95rem; line-height: 1.5; margin-bottom: 1.5rem; }
        
        .reg-params { background: #f8fafc; padding: 1rem; border-radius: 8px; margin-bottom: 1.5rem; }
        .reg-params small { display: block; margin-bottom: 0.8rem; color: var(--text-secondary); font-weight: 600; text-transform: uppercase; font-size: 0.7rem; }
        .params-grid { display: flex; flex-wrap: wrap; gap: 0.8rem; }
        .param-tag { font-size: 0.85rem; background: white; border: 1px solid var(--border-color); padding: 0.3rem 0.6rem; border-radius: 6px; }
        
        .reg-footer { display: flex; justify-content: space-between; padding-top: 1rem; border-top: 1px solid var(--border-color); }
        .authority { display: flex; align-items: center; gap: 0.5rem; font-size: 0.85rem; color: var(--text-secondary); }
      `}</style>
    </div>
  );
};

export default Regulations;
