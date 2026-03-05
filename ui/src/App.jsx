import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useEffect, lazy, Suspense } from 'react';
import { useAuthStore } from './stores/authStore';
import { useAuth } from './hooks/useAuth';
import { LanguageProvider } from './contexts/LanguageContext';
import ErrorBoundary from './components/ErrorBoundary';
import Toast from './components/Toast';
import OfflineIndicator from './components/OfflineIndicator';
import SkipNavigation from './components/SkipNavigation';
import Loading from './components/Loading';
import './styles/high-contrast.css';
import './styles/accessibility.css';

// Lazy load pages for code splitting
const LoginPage = lazy(() => import('./pages/LoginPage'));
const DashboardPage = lazy(() => import('./pages/DashboardPage'));
const AnalysisPage = lazy(() => import('./pages/AnalysisPage'));
const ReportsPage = lazy(() => import('./pages/ReportsPage'));
const NotificationsPage = lazy(() => import('./pages/NotificationsPage'));
const AboutPage = lazy(() => import('./pages/AboutPage'));
const EventsPage = lazy(() => import('./pages/EventsPage'));
const NewsPage = lazy(() => import('./pages/NewsPage'));
const GalleryPage = lazy(() => import('./pages/GalleryPage'));
const StatisticsPage = lazy(() => import('./pages/StatisticsPage'));
const CollectionCentersPage = lazy(() => import('./pages/CollectionCentersPage'));

// Admin pages
const AdminDashboardPage = lazy(() => import('./pages/admin/AdminDashboardPage'));
const EngagementMetricsPage = lazy(() => import('./pages/admin/EngagementMetricsPage'));
const CollectionCenterManagementPage = lazy(() => import('./pages/admin/CollectionCenterManagementPage'));
const EventManagementPage = lazy(() => import('./pages/admin/EventManagementPage'));
const GalleryManagementPage = lazy(() => import('./pages/admin/GalleryManagementPage'));
const NewsManagementPage = lazy(() => import('./pages/admin/NewsManagementPage'));
const NotificationManagementPage = lazy(() => import('./pages/admin/NotificationManagementPage'));

function App() {
  const { isAuthenticated } = useAuthStore();
  const { validateSession } = useAuth();

  // Validate session on app load
  useEffect(() => {
    if (isAuthenticated) {
      validateSession();
    }
  }, []);

  return (
    <ErrorBoundary>
      <LanguageProvider>
        <Router>
          <SkipNavigation />
          <OfflineIndicator />
          <Toast />
          <Suspense fallback={<Loading />}>
            <Routes>
              <Route path="/login" element={<LoginPage />} />
              <Route
                path="/dashboard"
                element={isAuthenticated ? <DashboardPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/analysis"
                element={isAuthenticated ? <AnalysisPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/reports"
                element={isAuthenticated ? <ReportsPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/notifications"
                element={isAuthenticated ? <NotificationsPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/about"
                element={isAuthenticated ? <AboutPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/events"
                element={isAuthenticated ? <EventsPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/news"
                element={isAuthenticated ? <NewsPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/gallery"
                element={isAuthenticated ? <GalleryPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/statistics"
                element={isAuthenticated ? <StatisticsPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/collection-centers"
                element={isAuthenticated ? <CollectionCentersPage /> : <Navigate to="/login" />}
              />
              
              {/* Admin routes */}
              <Route
                path="/admin"
                element={isAuthenticated ? <AdminDashboardPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/admin/engagement"
                element={isAuthenticated ? <EngagementMetricsPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/admin/centers"
                element={isAuthenticated ? <CollectionCenterManagementPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/admin/events"
                element={isAuthenticated ? <EventManagementPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/admin/gallery"
                element={isAuthenticated ? <GalleryManagementPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/admin/news"
                element={isAuthenticated ? <NewsManagementPage /> : <Navigate to="/login" />}
              />
              <Route
                path="/admin/notifications"
                element={isAuthenticated ? <NotificationManagementPage /> : <Navigate to="/login" />}
              />
              
              <Route path="/" element={<Navigate to="/dashboard" />} />
            </Routes>
          </Suspense>
        </Router>
      </LanguageProvider>
    </ErrorBoundary>
  );
}

export default App;
