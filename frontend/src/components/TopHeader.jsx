import React from 'react';
import { Bell, Search, User as UserIcon, Settings } from 'lucide-react';

const TopHeader = ({ user }) => {
  return (
    <header className="top-header">
      <div className="header-left">
        <div className="search-bar">
          <Search size={18} />
          <input type="text" placeholder="Search projects, files..." />
        </div>
      </div>

      <div className="header-right">
        <button className="icon-btn">
          <Bell size={20} />
          <span className="dot"></span>
        </button>
        <button className="icon-btn">
          <Settings size={20} />
        </button>
        <div className="header-divider"></div>
        <div className="header-user">
          <span className="welcome">Hello, <b>{user.fullName?.split(' ')[0]}</b></span>
          <div className="avatar-small">
            <UserIcon size={16} />
          </div>
        </div>
      </div>

      <style jsx>{`
        .header-left { flex: 1; }
        .search-bar {
          display: flex;
          align-items: center;
          gap: 0.8rem;
          background: #f3f4f6;
          padding: 0.5rem 1rem;
          border-radius: 10px;
          width: 350px;
          color: var(--text-secondary);
        }
        .search-bar input {
          background: transparent;
          border: none;
          outline: none;
          width: 100%;
          font-size: 0.9rem;
          color: var(--text-primary);
        }
        .header-right {
          display: flex;
          align-items: center;
          gap: 1.2rem;
        }
        .icon-btn {
          background: transparent;
          border: none;
          color: var(--text-secondary);
          position: relative;
          display: flex;
          align-items: center;
          justify-content: center;
          padding: 0.4rem;
          border-radius: 8px;
        }
        .icon-btn:hover { background: #f3f4f6; color: var(--primary-color); }
        .dot {
          position: absolute;
          top: 4px;
          right: 4px;
          width: 8px;
          height: 8px;
          background: var(--danger-color);
          border-radius: 50%;
          border: 2px solid white;
        }
        .header-divider { width: 1px; height: 24px; background: var(--border-color); }
        .header-user { display: flex; align-items: center; gap: 0.8rem; }
        .welcome { font-size: 0.9rem; color: var(--text-secondary); }
        .welcome b { color: var(--text-primary); }
        .avatar-small {
          width: 32px;
          height: 32px;
          background: #eef2ff;
          color: var(--primary-color);
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
        }
      `}</style>
    </header>
  );
};

export default TopHeader;
