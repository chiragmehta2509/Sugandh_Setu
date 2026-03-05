import { useEffect } from 'react';
import PropTypes from 'prop-types';
import usePointsStore from '../stores/pointsStore';
import api from '../services/api';
import './PointsCounter.css';

const PointsCounter = () => {
  const { balance, milestoneProgress, loading, error, fetchBalance, fetchMilestoneProgress } = usePointsStore();

  useEffect(() => {
    fetchBalance(api);
    fetchMilestoneProgress(api);
  }, []);

  if (loading && balance === 0) {
    return <div className="points-counter loading">Loading points...</div>;
  }

  if (error) {
    return <div className="points-counter error">Error: {error}</div>;
  }

  const nextMilestone = milestoneProgress?.next_milestone;
  const pointsToNext = milestoneProgress?.points_to_next_milestone || 0;
  const progress = milestoneProgress?.progress_percentage || 0;
  const achievedMilestones = milestoneProgress?.achieved_milestones || [];

  return (
    <div className="points-counter">
      <div className="points-balance">
        <h2>Your Points</h2>
        <div className="balance-value">{balance.toFixed(2)}</div>
      </div>

      {nextMilestone && (
        <div className="milestone-progress">
          <div className="progress-header">
            <span>Next Milestone: {nextMilestone.points_required} points</span>
            <span>{pointsToNext} points to go</span>
          </div>
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${progress}%` }}></div>
          </div>
          <div className="progress-percentage">{progress.toFixed(1)}%</div>
        </div>
      )}

      {achievedMilestones.length > 0 && (
        <div className="achieved-milestones">
          <h3>Achievements</h3>
          <div className="milestone-badges">
            {achievedMilestones.map((milestone) => (
              <div key={milestone.id} className="milestone-badge">
                <span className="badge-icon">
                  {milestone.reward_type === 'certificate' ? '🏆' : '🎁'}
                </span>
                <span className="badge-label">{milestone.name}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default PointsCounter;
