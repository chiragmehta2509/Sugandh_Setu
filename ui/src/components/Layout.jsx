import { Link, useLocation } from 'react-router-dom';
import { useState } from 'react';
import { useAuthStore } from '../stores/authStore';
import { useAuth } from '../hooks/useAuth';
import { useTranslation } from '../hooks/useTranslation';
import HighContrastToggle from './HighContrastToggle';
import LanguageSelector from './LanguageSelector';

function Layout({ children }) {
  const { hasPermission, user, roles } = useAuthStore();
  const { logout } = useAuth();
  const { t } = useTranslation();
  const location = useLocation();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  const handleLogout = async () => {
    if (window.confirm('Are you sure you want to logout?')) {
      await logout();
    }
  };

  const toggleMobileMenu = () => {
    setIsMobileMenuOpen(!isMobileMenuOpen);
  };

  const closeMobileMenu = () => {
    setIsMobileMenuOpen(false);
  };

  const isActive = (path) => {
    return location.pathname === path;
  };

  const getBreadcrumbs = () => {
    const pathMap = {
      '/dashboard': t('dashboard'),
      '/analysis': t('analysis'),
      '/reports': t('reports'),
      '/events': t('events'),
      '/news': 'Government News',
      '/gallery': t('gallery'),
      '/notifications': t('notifications'),
      '/statistics': t('statistics'),
      '/collection-centers': t('centers'),
      '/admin': t('admin')
    };
    return pathMap[location.pathname] || t('dashboard');
  };

  return (
    <div className="layout">
      {/* Mobile Header */}
      <header className="mobile-header" role="banner">
        <button
          className="hamburger-menu"
          onClick={toggleMobileMenu}
          aria-label={isMobileMenuOpen ? 'Close menu' : 'Open menu'}
          aria-expanded={isMobileMenuOpen}
          aria-controls="main-navigation"
        >
          <span className={`hamburger-line ${isMobileMenuOpen ? 'open' : ''}`}></span>
          <span className={`hamburger-line ${isMobileMenuOpen ? 'open' : ''}`}></span>
          <span className={`hamburger-line ${isMobileMenuOpen ? 'open' : ''}`}></span>
        </button>
        <div className="mobile-logo">SugandhSetu</div>
        <div className="mobile-actions">
          <HighContrastToggle />
          <div className="mobile-user" aria-label={`User: ${user?.username}`}>
            {user?.username?.charAt(0).toUpperCase()}
          </div>
        </div>
      </header>

      {/* Sidebar */}
      <nav 
        id="main-navigation"
        className={`sidebar ${isMobileMenuOpen ? 'mobile-open' : ''}`}
        role="navigation"
        aria-label="Main navigation"
      >
        <div className="logo" role="img" aria-label="SugandhSetu Logo">SugandhSetu</div>
        <ul className="nav-menu" role="list">
          <li role="listitem">
            <Link
              to="/dashboard"
              className={isActive('/dashboard') ? 'active' : ''}
              onClick={closeMobileMenu}
              aria-current={isActive('/dashboard') ? 'page' : undefined}
            >
              <span className="nav-icon" aria-hidden="true">🏠</span>
              <span>{t('dashboard')}</span>
            </Link>
          </li>
          {hasPermission('upload_image') && (
            <li role="listitem">
              <Link
                to="/analysis"
                className={isActive('/analysis') ? 'active' : ''}
                onClick={closeMobileMenu}
                aria-current={isActive('/analysis') ? 'page' : undefined}
              >
                <span className="nav-icon" aria-hidden="true">🔬</span>
                <span>{t('analysis')}</span>
              </Link>
            </li>
          )}
          <li role="listitem">
            <Link
              to="/events"
              className={isActive('/events') ? 'active' : ''}
              onClick={closeMobileMenu}
              aria-current={isActive('/events') ? 'page' : undefined}
            >
              <span className="nav-icon" aria-hidden="true">📅</span>
              <span>{t('events')}</span>
            </Link>
          </li>
          <li role="listitem">
            <Link
              to="/news"
              className={isActive('/news') ? 'active' : ''}
              onClick={closeMobileMenu}
              aria-current={isActive('/news') ? 'page' : undefined}
            >
              <span className="nav-icon" aria-hidden="true">📰</span>
              <span>Government News</span>
            </Link>
          </li>
          <li role="listitem">
            <Link
              to="/gallery"
              className={isActive('/gallery') ? 'active' : ''}
              onClick={closeMobileMenu}
              aria-current={isActive('/gallery') ? 'page' : undefined}
            >
              <span className="nav-icon" aria-hidden="true">🖼️</span>
              <span>{t('gallery')}</span>
            </Link>
          </li>
          <li role="listitem">
            <Link
              to="/notifications"
              className={isActive('/notifications') ? 'active' : ''}
              onClick={closeMobileMenu}
              aria-current={isActive('/notifications') ? 'page' : undefined}
            >
              <span className="nav-icon" aria-hidden="true">🔔</span>
              <span>{t('notifications')}</span>
            </Link>
          </li>
          <li role="listitem">
            <Link
              to="/statistics"
              className={isActive('/statistics') ? 'active' : ''}
              onClick={closeMobileMenu}
              aria-current={isActive('/statistics') ? 'page' : undefined}
            >
              <span className="nav-icon" aria-hidden="true">📈</span>
              <span>{t('statistics')}</span>
            </Link>
          </li>
          <li role="listitem">
            <Link
              to="/collection-centers"
              className={isActive('/collection-centers') ? 'active' : ''}
              onClick={closeMobileMenu}
              aria-current={isActive('/collection-centers') ? 'page' : undefined}
            >
              <span className="nav-icon" aria-hidden="true">🏢</span>
              <span>{t('centers')}</span>
            </Link>
          </li>
          {(hasPermission('view_activity_reports') || hasPermission('view_environmental_reports')) && (
            <li role="listitem">
              <Link
                to="/reports"
                className={isActive('/reports') ? 'active' : ''}
                onClick={closeMobileMenu}
                aria-current={isActive('/reports') ? 'page' : undefined}
              >
                <span className="nav-icon" aria-hidden="true">📊</span>
                <span>{t('reports')}</span>
              </Link>
            </li>
          )}
          {hasPermission('manage_users') && (
            <li role="listitem">
              <Link
                to="/admin"
                className={location.pathname.startsWith('/admin') ? 'active' : ''}
                onClick={closeMobileMenu}
                aria-current={location.pathname.startsWith('/admin') ? 'page' : undefined}
              >
                <span className="nav-icon" aria-hidden="true">⚙️</span>
                <span>{t('admin')}</span>
              </Link>
            </li>
          )}
        </ul>
        <div className="sidebar-footer">
          <div className="accessibility-controls">
            <HighContrastToggle />
            <LanguageSelector />
          </div>
          <div className="user-profile" role="contentinfo">
            <div className="user-name" aria-label="Username">{user?.username}</div>
            <div className="user-roles" aria-label="User roles">{roles.join(', ')}</div>
          </div>
          <button 
            onClick={handleLogout} 
            className="logout-button"
            aria-label="Logout from application"
          >
            Logout
          </button>
        </div>
      </nav>

      {/* Mobile Menu Overlay */}
      {isMobileMenuOpen && (
        <div 
          className="mobile-overlay" 
          onClick={closeMobileMenu} 
          aria-hidden="true"
          role="presentation"
        ></div>
      )}

      {/* Main Content */}
      <main id="main-content" className="main-content" role="main">
        {/* Breadcrumb Navigation */}
        <nav className="breadcrumb" aria-label="Breadcrumb">
          <ol role="list">
            <li role="listitem">
              <Link to="/dashboard">Home</Link>
            </li>
            {location.pathname !== '/dashboard' && (
              <li role="listitem" aria-current="page">{getBreadcrumbs()}</li>
            )}
          </ol>
        </nav>
        {children}
      </main>
    </div>
  );
}

export default Layout;
