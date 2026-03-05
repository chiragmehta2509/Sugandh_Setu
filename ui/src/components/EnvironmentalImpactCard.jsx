function EnvironmentalImpactCard({ impact }) {
  const { co2ReductionKg, wasteDivertedKg, resourceConservationScore } = impact;

  const getScoreColor = (score) => {
    if (score >= 8) return 'score-excellent';
    if (score >= 6) return 'score-good';
    if (score >= 4) return 'score-fair';
    return 'score-poor';
  };

  return (
    <div className="environmental-impact-card">
      <h4 className="card-title">Environmental Impact</h4>
      
      <div className="impact-grid">
        <div className="impact-item">
          <div className="impact-icon co2">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M3 3v18h18" />
              <path d="M18 17V9" />
              <path d="M13 17V5" />
              <path d="M8 17v-3" />
            </svg>
          </div>
          <div className="impact-content">
            <span className="impact-label">CO₂ Reduction</span>
            <span className="impact-value">{co2ReductionKg.toFixed(2)} kg</span>
          </div>
        </div>

        <div className="impact-item">
          <div className="impact-icon waste">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M3 6h18" />
              <path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2" />
              <path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6" />
              <path d="M10 11v6" />
              <path d="M14 11v6" />
            </svg>
          </div>
          <div className="impact-content">
            <span className="impact-label">Waste Diverted</span>
            <span className="impact-value">{wasteDivertedKg.toFixed(2)} kg</span>
          </div>
        </div>

        <div className="impact-item">
          <div className="impact-icon conservation">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10" />
              <path d="M12 6v6l4 2" />
            </svg>
          </div>
          <div className="impact-content">
            <span className="impact-label">Conservation Score</span>
            <span className={`impact-score ${getScoreColor(resourceConservationScore)}`}>
              {resourceConservationScore.toFixed(1)}/10
            </span>
          </div>
        </div>
      </div>

      <div className="impact-summary">
        <p className="impact-message">
          ♻️ This analysis helps divert waste from landfills and reduce environmental impact
        </p>
      </div>
    </div>
  );
}

export default EnvironmentalImpactCard;
