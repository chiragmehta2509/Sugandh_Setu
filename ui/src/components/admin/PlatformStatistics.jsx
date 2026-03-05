import { useEffect } from 'react';
import PropTypes from 'prop-types';
import useAdminStore from '../../stores/adminStore';
import api from '../../services/api';
import './PlatformStatistics.css';

const PlatformStatistics = ({ autoRefresh = false }) => {
  const { platformStatistics, loading, error, fetchPlatformStatistics } = useAdminStore();

  useEffect(() => {
    fetchPlatformStatistics(api);

    if (autoRefresh) {
      const interval = setInterval(() => {
        fetchPlatformStatistics(api);
      }, 60000); // 60 seconds

      return () => clearInterval(interval);
    }
  }, [autoRefresh]);

  if (loading && !platformStatistics) {
    return <div className="platform-statistics loading">Loading statistics...</div>;
  }

  if (error) {
    return <div className="platform-statistics error">Error: {error}</div>;
  }

  if (!platformStatistics) {
    return null;
  }

  return (
    <div className="platform-statistics">
      <div className="stats-summary">
        <div className="summary-card">
          <h3>Total Users</h3>
          <div className="summary-value">{platformStatistics.total_users || 0}</div>
        </div>

        <div className="summary-card">
          <h3>Total Waste Collected</h3>
          <div className="summary-value">
            {platformStatistics.total_waste_kg?.toFixed(2) || 0} kg
          </div>
        </div>

        <div className="summary-card">
          <h3>Points Distributed</h3>
          <div className="summary-value">{platformStatistics.total_points || 0}</div>
        </div>

        <div className="summary-card">
          <h3>Active Centers</h3>
          <div className="summary-value">{platformStatistics.active_centers || 0}</div>
        </div>

        <div className="summary-card">
          <h3>Daily Active Users</h3>
          <div className="summary-value">{platformStatistics.daily_active_users || 0}</div>
        </div>
      </div>

      <div className="recent-activity">
        <h3>Recent Submissions</h3>
        {platformStatistics.recent_submissions?.length > 0 ? (
          <div className="activity-list">
            {platformStatistics.recent_submissions.slice(0, 10).map((submission) => (
              <div key={submission.id} className="activity-item">
                <div className="activity-time">
                  {new Date(submission.created_at).toLocaleString()}
                </div>
                <div className="activity-details">
                  <span className="user-name">{submission.user_name || `User ${submission.user_id}`}</span>
                  {' submitted '}
                  <span className="weight">{submission.weight_kg} kg</span>
                  {' and earned '}
                  <span className="points">+{submission.points_earned} points</span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="no-data">No recent submissions</p>
        )}
      </div>
    </div>
  );
};

PlatformStatistics.propTypes = {
  autoRefresh: PropTypes.bool
};

export default PlatformStatistics;
