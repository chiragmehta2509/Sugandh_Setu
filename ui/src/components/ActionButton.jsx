import PropTypes from 'prop-types';
import { Link } from 'react-router-dom';

function ActionButton({ to, icon, title, description, variant = 'primary' }) {
  const variantClasses = {
    primary: 'action-button-primary',
    secondary: 'action-button-secondary',
    success: 'action-button-success',
  };

  return (
    <Link to={to} className={`action-button ${variantClasses[variant]}`}>
      <div className="action-button-icon">{icon}</div>
      <div className="action-button-content">
        <div className="action-button-title">{title}</div>
        <div className="action-button-description">{description}</div>
      </div>
      <div className="action-button-arrow">→</div>
    </Link>
  );
}

ActionButton.propTypes = {
  to: PropTypes.string.isRequired,
  icon: PropTypes.string.isRequired,
  title: PropTypes.string.isRequired,
  description: PropTypes.string.isRequired,
  variant: PropTypes.oneOf(['primary', 'secondary', 'success']),
};

export default ActionButton;
