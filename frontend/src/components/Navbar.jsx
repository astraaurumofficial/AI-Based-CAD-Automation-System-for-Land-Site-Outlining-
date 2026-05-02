import React from 'react';
import { LogOut, User as UserIcon, LayoutDashboard, Map } from 'lucide-react';
import { Link, useLocation } from 'react-router-dom';

const Navbar = ({ user, onLogout }) => {
  const location = useLocation();

  return (
    <nav className="navbar glass">
      <div className="nav-brand">
        <Link to="/">
          <div className="logo-small">CAD</div>
          <span>AutoCAD AI</span>
        </Link>
      </div>

      <div className="nav-links">
        <Link to="/" className={location.pathname === '/' ? 'active' : ''}>
          <LayoutDashboard size={18} /> Dashboard
        </Link>
      </div>

      <div className="nav-user">
        <div className="user-info">
          <UserIcon size={18} />
          <div className="user-text">
            <span className="user-name">{user.fullName}</span>
            <span className="user-role">{user.role}</span>
          </div>
        </div>
        <button onClick={onLogout} className="logout-btn" title="Logout">
          <LogOut size={18} />
        </button>
      </div>

      <style jsx>{`
        .navbar {
          height: 64px;
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 0 2rem;
          position: sticky;
          top: 0;
          z-index: 100;
        }
        .nav-brand a {
          display: flex;
          align-items: center;
          gap: 0.8rem;
          text-decoration: none;
          color: white;
          font-weight: 700;
          font-size: 1.1rem;
        }
        .logo-small {
          background: var(--primary-color);
          padding: 4px 8px;
          border-radius: 6px;
          font-size: 0.8rem;
        }
        .nav-links { display: flex; gap: 1.5rem; }
        .nav-links a {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          text-decoration: none;
          color: var(--text-secondary);
          font-size: 0.9rem;
          font-weight: 500;
          transition: color 0.2s;
        }
        .nav-links a:hover, .nav-links a.active { color: var(--primary-color); }
        .nav-user { display: flex; align-items: center; gap: 1.5rem; }
        .user-info { display: flex; align-items: center; gap: 0.8rem; padding-right: 1.5rem; border-right: 1px solid var(--border-color); }
        .user-text { display: flex; flex-direction: column; }
        .user-name { font-size: 0.85rem; font-weight: 600; }
        .user-role { font-size: 0.7rem; color: var(--text-secondary); text-transform: uppercase; }
        .logout-btn { background: transparent; border: none; color: var(--text-secondary); cursor: pointer; transition: color 0.2s; }
        .logout-btn:hover { color: var(--danger-color); }
      `}</style>
    </nav>
  );
};

export default Navbar;
