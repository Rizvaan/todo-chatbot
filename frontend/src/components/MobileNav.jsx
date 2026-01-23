import React from 'react';
import Link from 'next/link';

const MobileNav = ({ user, onLogout }) => {
  return (
    <nav className="mobile-nav">
      <div className="nav-user">
        <span>Welcome, {user?.email || 'User'}!</span>
      </div>
      <div className="nav-actions">
        <button onClick={onLogout} className="btn btn-secondary">
          Logout
        </button>
      </div>
      <style jsx>{`
        .mobile-nav {
          display: none;
          flex-direction: column;
          align-items: center;
          padding: 10px;
          background-color: #f8f9fa;
          border-bottom: 1px solid #dee2e6;
        }

        .nav-user {
          margin-bottom: 10px;
          font-weight: bold;
        }

        .nav-actions {
          width: 100%;
          display: flex;
          justify-content: center;
        }

        @media (max-width: 768px) {
          .mobile-nav {
            display: flex;
          }
        }
      `}</style>
    </nav>
  );
};

export default MobileNav;