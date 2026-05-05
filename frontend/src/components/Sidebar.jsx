import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { 
  LayoutDashboard, FolderOpen, Scale, 
  Settings, HelpCircle, LogOut, User,
  PieChart, Layers
} from 'lucide-react';

const Sidebar = ({ user, onLogout }) => {
  const location = useLocation();

  const menuItems = [
    { icon: <LayoutDashboard size={20} />, label: 'Dashboard', path: '/' },
    { icon: <FolderOpen size={20} />, label: 'All Projects', path: '/projects' },
    { icon: <Layers size={20} />, label: 'CAD Models', path: '/cad-models' },
    { icon: <Scale size={20} />, label: 'Regulations', path: '/regulations' },
    { icon: <PieChart size={20} />, label: 'Analytics', path: '/analytics' },
  ];

  const secondaryItems = [
    { icon: <Settings size={20} />, label: 'Settings', path: '#' },
    { icon: <HelpCircle size={20} />, label: 'Support', path: '#' },
  ];

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <img src="/logo.jpeg" alt="Logo" className="sidebar-logo" />
        <span>CAD Automation</span>
      </div>

      <nav className="sidebar-nav">
        <div className="nav-group">
          {menuItems.map((item, i) => (
            <Link 
              key={i} 
              to={item.path} 
              className={`nav-link ${location.pathname === item.path ? 'active' : ''}`}
            >
              {item.icon}
              <span>{item.label}</span>
            </Link>
          ))}
        </div>

        <div className="nav-group secondary">
          <small className="nav-label">SYSTEM</small>
          {secondaryItems.map((item, i) => (
            <Link key={i} to={item.path} className="nav-link">
              {item.icon}
              <span>{item.label}</span>
            </Link>
          ))}
        </div>
      </nav>

      <div className="sidebar-footer">
        <div className="user-profile">
          <div className="avatar">{user.fullName?.[0]}</div>
          <div className="user-info">
            <span className="name">{user.fullName}</span>
            <span className="role">{user.role}</span>
          </div>
        </div>
        <button onClick={onLogout} className="logout-action">
          <LogOut size={18} />
        </button>
      </div>

      <style jsx>{`
        .sidebar-brand {
          padding: 2rem;
          display: flex;
          align-items: center;
          gap: 1rem;
          font-weight: 700;
          font-size: 1.1rem;
          letter-spacing: -0.5px;
          border-bottom: 1px solid rgba(255,255,255,0.05);
        }
        .sidebar-logo {
          height: 32px;
          width: 32px;
          border-radius: 8px;
          object-fit: cover;
        }
        .sidebar-nav {
          flex: 1;
          padding: 1.5rem 1rem;
          display: flex;
          flex-direction: column;
          gap: 2rem;
        }
        .nav-group {
          display: flex;
          flex-direction: column;
          gap: 0.25rem;
        }
        .nav-label {
          padding-left: 1rem;
          margin-bottom: 0.5rem;
          color: rgba(255,255,255,0.3);
          font-weight: 600;
          font-size: 0.7rem;
          letter-spacing: 1px;
        }
        .nav-link {
          display: flex;
          align-items: center;
          gap: 1rem;
          padding: 0.8rem 1rem;
          color: rgba(255,255,255,0.6);
          text-decoration: none;
          border-radius: 8px;
          transition: all 0.2s;
          font-size: 0.9rem;
          font-weight: 500;
        }
        .nav-link:hover {
          background: rgba(255,255,255,0.05);
          color: white;
        }
        .nav-link.active {
          background: var(--primary-color);
          color: white;
          box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
        }
        .sidebar-footer {
          padding: 1.5rem;
          border-top: 1px solid rgba(255,255,255,0.05);
          display: flex;
          align-items: center;
          justify-content: space-between;
        }
        .user-profile {
          display: flex;
          align-items: center;
          gap: 0.8rem;
        }
        .avatar {
          width: 32px;
          height: 32px;
          background: var(--primary-color);
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-weight: 700;
          font-size: 0.8rem;
        }
        .user-info {
          display: flex;
          flex-direction: column;
        }
        .user-info .name {
          font-size: 0.85rem;
          font-weight: 600;
        }
        .user-info .role {
          font-size: 0.7rem;
          color: rgba(255,255,255,0.4);
          text-transform: uppercase;
        }
        .logout-action {
          background: transparent;
          border: none;
          color: rgba(255,255,255,0.4);
          cursor: pointer;
        }
        .logout-action:hover { color: var(--danger-color); }
      `}</style>
    </aside>
  );
};

export default Sidebar;
