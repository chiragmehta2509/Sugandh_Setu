import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import useAdminStore from '../../stores/adminStore';
import api from '../../services/api';
import './AdminDashboardPage.css';

const AdminDashboardPage = () => {
  const navigate = useNavigate();
  const { platformStatistics, loading, error, fetchPlatformStatistics } = useAdminStore();
  const [autoRefresh, setAutoRefresh] = useState(true);

  useEffect(() => {
    loadStatistics();

    // Auto-refresh every 60 seconds
    let interval;
    if (autoRefresh) {
      interval = setInterval(() => {
        loadStatistics();
      }, 60000);
    }

    return () => {
      if (interval) clearInterval(interval);
    };
  }, [autoRefresh]);

  const loadStatistics = async () => {
    try {
      await fetchPlatformStatistics(api);
    } catch (err) {
      console.error('Error loading platform statistics:', err);
    }
  };

  if (loading && !platformStatistics) {
    return (
      <div className="admin-dashboard-page">
        <div className="loading">Loading admin dashboard...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="admin-dashboard-page">
        <div className="error">Error: {error}</div>
      </div>
    );
  }

  return (
    <div className="admin-dashboard-page">
      <div className="dashboard-header">
        <h1>Admin Dashboard</h1>
        <div className="header-actions">
          <label className="auto-refresh-toggle">
            <input
              type="checkbox"
              checked={autoRefresh}
              onChange={(e) => setAutoRefresh(e.target.checked)}
            />
            Auto-refresh (60s)
          </label>
          <button onClick={loadStatistics} className="refresh-btn">
            🔄 Refresh Now
          </button>
        </div>
      </div>

      <div className="admin-nav">
        <button onClick={() => navigate('/admin/dashboard')} className="nav-btn active">
          📊 Statistics
        </button>
        <button onClick={() => navigate('/admin/engagement')} className="nav-btn">
          📈 Engagement
        </button>
        <button onClick={() => navigate('/admin/collection-centers')} className="nav-btn">
          📍 Collection Centers
        </button>
        <button onClick={() => navigate('/admin/events')} className="nav-btn">
          📅 Events
        </button>
        <button onClick={() => navigate('/admin/gallery')} className="nav-btn">
          🖼️ Gallery
        </button>
        <button onClick={() => navigate('/admin/news')} className="nav-btn">
          📰 News
        </button>
        <button onClick={() => navigate('/admin/notifications')} className="nav-btn">
          🔔 Notifications
        </button>
      </div>

      {platformStatistics && (
        <>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-icon">👥</div>
              <div className="stat-content">
                <div className="stat-value">{platformStatistics.total_users || 0}</div>
                <div className="stat-label">Total Users</div>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon">♻️</div>
              <div className="stat-content">
                <div className="stat-value">
                  {platformStatistics.total_waste_kg?.toFixed(2) || 0} kg
                </div>
                <div className="stat-label">Total Waste Collected</div>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon">⭐</div>
              <div className="stat-content">
                <div className="stat-value">{platformStatistics.total_points || 0}</div>
                <div className="stat-label">Points Distributed</div>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon">📍</div>
              <div className="stat-content">
                <div className="stat-value">{platformStatistics.active_centers || 0}</div>
                <div className="stat-label">Active Collection Centers</div>
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-icon">📊</div>
              <div className="stat-content">
                <div className="stat-value">{platformStatistics.daily_active_users || 0}</div>
                <div className="stat-label">Daily Active Users</div>
              </div>
            </div>
          </div>

          <div className="recent-submissions-section">
            <h2>Recent Submissions (Last 10)</h2>
            {platformStatistics.recent_submissions?.length > 0 ? (
              <div className="submissions-table">
                <table>
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>User</th>
                      <th>Weight (kg)</th>
                      <th>Points</th>
                      <th>Classification</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {platformStatistics.recent_submissions.map((submission) => (
                      <tr key={submission.id}>
                        <td>{new Date(submission.created_at).toLocaleString()}</td>
                        <td>{submission.user_name || submission.user_id}</td>
                        <td>{submission.weight_kg}</td>
                        <td className="points-value">+{submission.points_earned}</td>
                        <td>
                          <span className={`classification-badge ${submission.waste_type}`}>
                            {submission.waste_type || 'Pending'}
                          </span>
                        </td>
                        <td>
                          <span className={`status-badge ${submission.status}`}>
                            {submission.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p>No recent submissions</p>
            )}
          </div>

          <div className="last-updated">
            Last updated: {new Date().toLocaleTimeString()}
          </div>
        </>
      )}
    </div>
  );
};

export default AdminDashboardPage;
