import React, { useState, useEffect } from 'react';
import { Line, Bar } from 'react-chartjs-2';
import useAdminStore from '../../stores/adminStore';
import './EngagementMetricsPage.css';

const EngagementMetricsPage = () => {
  const { engagementMetrics, fetchEngagementMetrics, loading, error } = useAdminStore();
  const [dateRange, setDateRange] = useState('30');

  useEffect(() => {
    fetchEngagementMetrics(parseInt(dateRange));
  }, [dateRange, fetchEngagementMetrics]);

  const dauChartData = {
    labels: engagementMetrics?.dau_timeline?.map(d => d.date) || [],
    datasets: [{
      label: 'Daily Active Users',
      data: engagementMetrics?.dau_timeline?.map(d => d.count) || [],
      borderColor: '#4CAF50',
      backgroundColor: 'rgba(76, 175, 80, 0.1)',
      tension: 0.4,
      fill: true
    }]
  };

  const tierChartData = {
    labels: engagementMetrics?.users_by_tier?.map(t => t.tier) || [],
    datasets: [{
      label: 'Users',
      data: engagementMetrics?.users_by_tier?.map(t => t.count) || [],
      backgroundColor: ['#4CAF50', '#2196F3', '#FF9800', '#9C27B0', '#F44336']
    }]
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: true, position: 'top' }
    }
  };

  if (loading) {
    return <div className="engagement-loading">Loading engagement metrics...</div>;
  }

  if (error) {
    return <div className="engagement-error">Error: {error}</div>;
  }

  return (
    <div className="engagement-metrics-page">
      <div className="engagement-header">
        <h1>Engagement Metrics</h1>
        <select 
          value={dateRange} 
          onChange={(e) => setDateRange(e.target.value)}
          className="date-range-select"
        >
          <option value="7">Last 7 days</option>
          <option value="30">Last 30 days</option>
          <option value="90">Last 90 days</option>
        </select>
      </div>

      <div className="metrics-cards">
        <div className="metric-card">
          <h3>Avg Submissions/User</h3>
          <p className="metric-value">
            {engagementMetrics?.avg_submissions_per_user?.toFixed(2) || '0.00'}
          </p>
        </div>
        <div className="metric-card">
          <h3>Retention Rate</h3>
          <p className="metric-value">
            {engagementMetrics?.retention_rate?.toFixed(1) || '0.0'}%
          </p>
        </div>
        <div className="metric-card">
          <h3>Avg Time Between Submissions</h3>
          <p className="metric-value">
            {engagementMetrics?.avg_time_between_submissions?.toFixed(1) || '0.0'} days
          </p>
        </div>
        <div className="metric-card">
          <h3>Daily Active Users</h3>
          <p className="metric-value">
            {engagementMetrics?.daily_active_users || 0}
          </p>
        </div>
      </div>

      <div className="charts-container">
        <div className="chart-box">
          <h2>Daily Active Users (Past {dateRange} Days)</h2>
          <div className="chart-wrapper">
            <Line data={dauChartData} options={chartOptions} />
          </div>
        </div>

        <div className="chart-box">
          <h2>Users by Points Tier</h2>
          <div className="chart-wrapper">
            <Bar data={tierChartData} options={chartOptions} />
          </div>
        </div>
      </div>
    </div>
  );
};

export default EngagementMetricsPage;
