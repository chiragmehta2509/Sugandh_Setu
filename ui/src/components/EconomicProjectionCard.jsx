function EconomicProjectionCard({ projection }) {
  const { estimatedValueInr, marketDemand, processingCostInr, netValueInr } = projection;

  const getDemandColor = (demand) => {
    switch (demand) {
      case 'high': return 'demand-high';
      case 'medium': return 'demand-medium';
      case 'low': return 'demand-low';
      default: return 'demand-unknown';
    }
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(value);
  };

  return (
    <div className="economic-projection-card">
      <h4 className="card-title">Economic Projection</h4>
      
      <div className="projection-grid">
        <div className="projection-item">
          <span className="projection-label">Estimated Value</span>
          <span className="projection-value primary">
            {formatCurrency(estimatedValueInr)}
          </span>
        </div>

        <div className="projection-item">
          <span className="projection-label">Processing Cost</span>
          <span className="projection-value">
            {formatCurrency(processingCostInr)}
          </span>
        </div>

        <div className="projection-item">
          <span className="projection-label">Net Value</span>
          <span className="projection-value success">
            {formatCurrency(netValueInr)}
          </span>
        </div>

        <div className="projection-item">
          <span className="projection-label">Market Demand</span>
          <span className={`projection-badge ${getDemandColor(marketDemand)}`}>
            {marketDemand.toUpperCase()}
          </span>
        </div>
      </div>

      <div className="projection-chart">
        <div className="chart-bar">
          <div 
            className="chart-segment revenue"
            style={{ width: `${(estimatedValueInr / (estimatedValueInr + processingCostInr)) * 100}%` }}
            title={`Revenue: ${formatCurrency(estimatedValueInr)}`}
          >
            <span className="chart-label">Revenue</span>
          </div>
          <div 
            className="chart-segment cost"
            style={{ width: `${(processingCostInr / (estimatedValueInr + processingCostInr)) * 100}%` }}
            title={`Cost: ${formatCurrency(processingCostInr)}`}
          >
            <span className="chart-label">Cost</span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default EconomicProjectionCard;
