import PropTypes from 'prop-types';

function StatCard({ title, value, icon, trend, trendValue, color = 'primary' }) {
  const colorClasses = {
    primary: 'stat-card-primary',
    success: 'stat-card-success',
    warning: 'stat-card-warning',
    info: 'stat-card-info',
  };

  return (
    <div className={`stat-card ${colorClasses[color]}`}>
      <div className="stat-card-header">
        <div className="stat-card-icon">{icon}</div>
        <div className="stat-card-title">{title}</div>
      </div>
      <div className="stat-card-value">{value}</div>
      {trend && (
        <div className={`stat-card-trend ${trend === 'up' ? 'trend-up' : 'trend-down'}`}>
          <span className="trend-icon">{trend === 'up' ? '↑' : '↓'}</span>
          <span className="trend-value">{trendValue}</span>
        </div>
      )}
    </div>
  );
}

StatCard.propTypes = {
  title: PropTypes.string.isRequired,
  value: PropTypes.oneOfType([PropTypes.string, PropTypes.number]).isRequired,
  icon: PropTypes.string,
  trend: PropTypes.oneOf(['up', 'down']),
  trendValue: PropTypes.string,
  color: PropTypes.oneOf(['primary', 'success', 'warning', 'info']),
};

export default StatCard;
