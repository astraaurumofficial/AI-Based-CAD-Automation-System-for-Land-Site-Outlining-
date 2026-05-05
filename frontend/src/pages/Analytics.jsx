import React, { useState, useEffect } from 'react';
import { sitesApi } from '../services/api';
import { 
  PieChart as PieChartIcon, BarChart as BarChartIcon, 
  TrendingUp, TrendingDown, Users, CheckCircle, 
  AlertTriangle, XCircle, Loader2
} from 'lucide-react';
import { 
  PieChart, Pie, Cell, ResponsiveContainer, 
  BarChart, Bar, XAxis, YAxis, Tooltip, Legend, CartesianGrid 
} from 'recharts';

const Analytics = () => {
  const [sites, setSites] = useState([]);
  const [loading, setLoading] = useState(true);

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

  const stats = {
    completed: sites.filter(s => s.status === 'completed').length,
    processing: sites.filter(s => s.status === 'processing').length,
    pending: sites.filter(s => s.status === 'pending' || s.status === 'needs_clarification').length,
    failed: sites.filter(s => s.status === 'failed').length,
  };

  const pieData = [
    { name: 'Completed', value: stats.completed, color: '#10b981' },
    { name: 'Processing', value: stats.processing, color: '#3b82f6' },
    { name: 'Pending', value: stats.pending, color: '#f59e0b' },
    { name: 'Failed', value: stats.failed, color: '#ef4444' },
  ].filter(d => d.value > 0);

  const barData = [
    { name: 'Residential', value: sites.filter(s => s.land_usage_code === 'RESIDENTIAL').length },
    { name: 'Industrial', value: sites.filter(s => s.land_usage_code === 'INDUSTRIAL').length },
    { name: 'Commercial', value: sites.filter(s => s.land_usage_code === 'COMMERCIAL').length },
    { name: 'CRZ', value: sites.filter(s => s.land_usage_code === 'CRZ').length },
  ];

  if (loading) return <div className="list-loading"><Loader2 className="spinner" /> Calculating metrics...</div>;

  return (
    <div className="dashboard">
      <header className="page-header">
        <div className="header-text">
          <h1>System Analytics</h1>
          <p>Real-time performance metrics and project distribution</p>
        </div>
      </header>

      <div className="analytics-summary">
        <div className="stat-summary-card card">
          <div className="icon-box green"><CheckCircle size={24} /></div>
          <div className="details">
            <span className="label">Success Rate</span>
            <span className="value">
              {sites.length > 0 ? Math.round((stats.completed / sites.length) * 100) : 0}%
            </span>
          </div>
        </div>
        <div className="stat-summary-card card">
          <div className="icon-box orange"><AlertTriangle size={24} /></div>
          <div className="details">
            <span className="label">Needs Attention</span>
            <span className="value">{stats.pending}</span>
          </div>
        </div>
        <div className="stat-summary-card card">
          <div className="icon-box blue"><TrendingUp size={24} /></div>
          <div className="details">
            <span className="label">Total Processed</span>
            <span className="value">{sites.length}</span>
          </div>
        </div>
        <div className="stat-summary-card card">
          <div className="icon-box red"><XCircle size={24} /></div>
          <div className="details">
            <span className="label">Failure Log</span>
            <span className="value">{stats.failed}</span>
          </div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-container card">
          <h3 className="chart-title"><PieChartIcon size={18} /> Project Status Distribution</h3>
          <div className="chart-wrapper">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="chart-container card">
          <h3 className="chart-title"><BarChartIcon size={18} /> Land Usage Breakdown</h3>
          <div className="chart-wrapper">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={barData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="name" axisLine={false} tickLine={false} />
                <YAxis axisLine={false} tickLine={false} />
                <Tooltip cursor={{fill: '#f3f4f6'}} />
                <Bar dataKey="value" fill="#3b82f6" radius={[4, 4, 0, 0]} barSize={40} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <style jsx>{`
        .analytics-summary {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: 1.5rem;
          margin-bottom: 2rem;
        }
        .stat-summary-card {
          display: flex;
          align-items: center;
          gap: 1.2rem;
          padding: 1.2rem !important;
        }
        .icon-box {
          width: 48px;
          height: 48px;
          border-radius: 12px;
          display: flex;
          align-items: center;
          justify-content: center;
        }
        .icon-box.green { background: #ecfdf5; color: #10b981; }
        .icon-box.orange { background: #fffbeb; color: #f59e0b; }
        .icon-box.blue { background: #eff6ff; color: #3b82f6; }
        .icon-box.red { background: #fef2f2; color: #ef4444; }
        
        .details .label { display: block; font-size: 0.8rem; color: var(--text-secondary); margin-bottom: 0.2rem; }
        .details .value { font-size: 1.5rem; font-weight: 700; color: var(--text-primary); }
        
        .charts-grid {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 2rem;
        }
        .chart-title {
          font-size: 1rem;
          margin-bottom: 2rem;
          display: flex;
          align-items: center;
          gap: 0.6rem;
          color: var(--text-primary);
        }
        .chart-wrapper {
          height: 300px;
        }
      `}</style>
    </div>
  );
};

export default Analytics;
