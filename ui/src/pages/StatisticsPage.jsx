import { useEffect } from 'react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import useStatisticsStore from '../stores/statisticsStore';
import usePointsStore from '../stores/pointsStore';
import api from '../services/api';
import './StatisticsPage.css';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

const StatisticsPage = () => {
  const { userStatistics, timelineData, loading, fetchUserStatistics } = useStatisticsStore();
  const { transactions, fetchTransactions } = usePointsStore();

  useEffect(() => {
    fetchUserStatistics(api);
    fetchTransactions(api, 1);
  }, []);

  const chartData = {
    labels: timelineData.map(d => d.month),
    datasets: [
      {
        label: 'Submissions',
        data: timelineData.map(d => d.submission_count),
        borderColor: '#4caf50',
        backgroundColor: 'rgba(76, 175, 80, 0.1)',
        tension: 0.4
      },
      {
        label: 'Weight (kg)',
        data: timelineData.map(d => d.total_weight_kg),
        borderColor: '#2196f3',
        backgroundColor: 'rgba(33, 150, 243, 0.1)',
        tension: 0.4
      }
    ]
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top'
      },
      title: {
        display: true,
        text: 'Submission Timeline (Last 12 Months)'
      }
    }
  };

  return (
    <div className="statistics-page">
      <h1>Statistics</h1>

      {loading ? (
        <div className="loading">Loading statistics...</div>
      ) : userStatistics ? (
        <>
          <div className="stats-summary">
            <div className="stat-card">
              <div className="stat-value">{userStatistics.total_waste_kg?.toFixed(2) || 0}</div>
              <div className="stat-label">Total Waste (kg)</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{userStatistics.total_points || 0}</div>
              <div className="stat-label">Total Points</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{userStatistics.total_submissions || 0}</div>
              <div className="stat-label">Total Submissions</div>
            </div>
          </div>

          <div className="timeline-chart">
            <div className="chart-container">
              <Line data={chartData} options={chartOptions} />
            </div>
          </div>

          <div className="points-history">
            <h2>Points History</h2>
            {transactions.length > 0 ? (
              <div className="history-table">
                <table>
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>Points</th>
                      <th>Submission</th>
                      <th>Balance After</th>
                    </tr>
                  </thead>
                  <tbody>
                    {transactions.map((transaction) => (
                      <tr key={transaction.id}>
                        <td>{new Date(transaction.created_at).toLocaleDateString()}</td>
                        <td className="points-value">+{transaction.points}</td>
                        <td>{transaction.submission_id}</td>
                        <td>{transaction.balance_after?.toFixed(2) || 0}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p>No transaction history</p>
            )}
          </div>
        </>
      ) : null}
    </div>
  );
};

export default StatisticsPage;
