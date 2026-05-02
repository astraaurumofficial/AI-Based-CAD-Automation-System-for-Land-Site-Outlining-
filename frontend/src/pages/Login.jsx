import React, { useState } from 'react';
import { authApi } from '../services/api';
import { Lock, Mail, Loader2 } from 'lucide-react';

const Login = ({ onLogin }) => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const response = await authApi.login(email, password);
      onLogin(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-card glass animate-fade-in">
        <div className="login-header">
          <div className="logo-icon">CAD</div>
          <h1>System Login</h1>
          <p>AI-Based CAD Automation Platform</p>
        </div>

        <form onSubmit={handleSubmit} className="login-form">
          {error && <div className="error-message">{error}</div>}
          
          <div className="input-group">
            <label><Mail size={16} /> Email Address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="admin@cad.com"
              required
            />
          </div>

          <div className="input-group">
            <label><Lock size={16} /> Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
            />
          </div>

          <button type="submit" className="btn-primary login-btn" disabled={loading}>
            {loading ? <Loader2 className="spinner" size={20} /> : 'Sign In'}
          </button>
        </form>
        
        <div className="login-footer">
          <p>Default credentials: <b>admin@cad.com / admin</b></p>
        </div>
      </div>

      <style jsx>{`
        .login-page {
          height: 100vh;
          display: flex;
          align-items: center;
          justify-content: center;
          background: radial-gradient(circle at top right, #1e293b, #0b0f19);
        }
        .login-card {
          width: 100%;
          max-width: 400px;
          padding: 2.5rem;
          border-radius: 20px;
          box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
        }
        .login-header {
          text-align: center;
          margin-bottom: 2rem;
        }
        .logo-icon {
          width: 60px;
          height: 60px;
          background: var(--primary-color);
          color: white;
          border-radius: 12px;
          display: flex;
          align-items: center;
          justify-content: center;
          font-weight: 800;
          font-size: 1.2rem;
          margin: 0 auto 1rem;
        }
        h1 { font-size: 1.5rem; margin-bottom: 0.5rem; }
        p { color: var(--text-secondary); font-size: 0.9rem; }
        .login-form { display: flex; direction: column; gap: 1.2rem; }
        .input-group { display: flex; flex-direction: column; gap: 0.5rem; }
        .input-group label { font-size: 0.85rem; display: flex; align-items: center; gap: 0.5rem; color: var(--text-secondary); }
        input {
          background: rgba(255, 255, 255, 0.05);
          border: 1px solid var(--border-color);
          padding: 0.8rem 1rem;
          border-radius: 8px;
          color: white;
          outline: none;
          transition: border-color 0.2s;
        }
        input:focus { border-color: var(--primary-color); }
        .login-btn { width: 100%; padding: 0.8rem; margin-top: 1rem; display: flex; align-items: center; justify-content: center; }
        .error-message {
          background: rgba(239, 68, 68, 0.1);
          color: var(--danger-color);
          padding: 0.8rem;
          border-radius: 8px;
          font-size: 0.85rem;
          border: 1px solid rgba(239, 68, 68, 0.2);
        }
        .login-footer { margin-top: 2rem; text-align: center; font-size: 0.8rem; color: var(--text-secondary); }
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
        .spinner { animation: spin 1s linear infinite; }
      `}</style>
    </div>
  );
};

export default Login;
