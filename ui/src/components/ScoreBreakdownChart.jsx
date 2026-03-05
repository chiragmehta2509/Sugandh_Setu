function ScoreBreakdownChart({ scores }) {
  const maxScore = 10;
  
  return (
    <div className="score-breakdown-chart">
      {Object.entries(scores).map(([key, value]) => {
        const percentage = (value / maxScore) * 100;
        const label = key.charAt(0).toUpperCase() + key.slice(1);
        
        return (
          <div key={key} className="score-bar-item">
            <div className="score-bar-header">
              <span className="score-bar-label">{label}</span>
              <span className="score-bar-value">{value.toFixed(1)}</span>
            </div>
            <div className="score-bar-container">
              <div 
                className="score-bar-fill"
                style={{ width: `${percentage}%` }}
                role="progressbar"
                aria-valuenow={value}
                aria-valuemin="0"
                aria-valuemax={maxScore}
              />
            </div>
          </div>
        );
      })}
    </div>
  );
}

export default ScoreBreakdownChart;
