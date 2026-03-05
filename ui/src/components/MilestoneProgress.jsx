import PropTypes from 'prop-types';
import './MilestoneProgress.css';

const MilestoneProgress = ({ milestoneProgress }) => {
  if (!milestoneProgress || !milestoneProgress.next_milestone) {
    return null;
  }

  const { next_milestone, points_to_next_milestone, progress_percentage } = milestoneProgress;

  return (
    <div className="milestone-progress-component">
      <div className="circular-progress">
        <svg viewBox="0 0 100 100">
          <circle
            className="progress-bg"
            cx="50"
            cy="50"
            r="45"
            fill="none"
            stroke="#e0e0e0"
            strokeWidth="8"
          />
          <circle
            className="progress-bar"
            cx="50"
            cy="50"
            r="45"
            fill="none"
            stroke="#4caf50"
            strokeWidth="8"
            strokeDasharray={`${progress_percentage * 2.827} 282.7`}
            strokeLinecap="round"
            transform="rotate(-90 50 50)"
          />
        </svg>
        <div className="progress-text">
          <div className="percentage">{progress_percentage.toFixed(0)}%</div>
        </div>
      </div>
      <div className="milestone-info">
        <div className="milestone-name">{next_milestone.name}</div>
        <div className="milestone-target">{next_milestone.points_required} points</div>
        <div className="points-needed">{points_to_next_milestone} points to go</div>
      </div>
    </div>
  );
};

MilestoneProgress.propTypes = {
  milestoneProgress: PropTypes.shape({
    next_milestone: PropTypes.shape({
      name: PropTypes.string.isRequired,
      points_required: PropTypes.number.isRequired
    }),
    points_to_next_milestone: PropTypes.number.isRequired,
    progress_percentage: PropTypes.number.isRequired
  })
};

export default MilestoneProgress;
