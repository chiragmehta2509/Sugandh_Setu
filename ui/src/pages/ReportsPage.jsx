import { useState, useEffect } from 'react';
import { reportService } from '../services/reportService';
import { formatters } from '../utils/formatters';
import { REPORT_FORMATS, TIME_PERIODS } from '../utils/constants';
import Loading from '../components/Loading';
import { useAuthStore } from '../stores/authStore';

function ReportsPage() {
  const { user } = useAuthStore();
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedReport, setSelectedReport] = useState(null);
  const [showPreview, setShowPreview] = useState(false);
  const [selectedReports, setSelectedReports] = useState(new Set());
  const [downloading, setDownloading] = useState(new Set());

  // Pagination state
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalReports, setTotalReports] = useState(0);
  const [pageSize] = useState(20);

  // Filter state
  const [filters, setFilters] = useState({
    type: '',
    format: '',
    status: '',
    dateFrom: '',
    dateTo: '',
  });

  // Sort state
  const [sortBy, setSortBy] = useState('date');
  const [sortOrder, setSortOrder] = useState('desc');

  // Polling for pending reports
  const [pollingInterval, setPollingInterval] = useState(null);

  useEffect(() => {
    fetchReports();
  }, [currentPage, filters, sortBy, sortOrder]);

  useEffect(() => {
    // Start polling if there are pending reports
    const hasPending = reports.some((r) => r.status === 'pending');
    if (hasPending && !pollingInterval) {
      const interval = setInterval(() => {
        fetchReports(true);
      }, 5000);
      setPollingInterval(interval);
    } else if (!hasPending && pollingInterval) {
      clearInterval(pollingInterval);
      setPollingInterval(null);
    }

    return () => {
      if (pollingInterval) {
        clearInterval(pollingInterval);
      }
    };
  }, [reports]);

  const fetchReports = async (silent = false) => {
    try {
      if (!silent) setLoading(true);
      setError(null);

      const filterParams = {};
      if (filters.type) filterParams.type = filters.type;
      if (filters.format) filterParams.format = filters.format;
      if (filters.status) filterParams.status = filters.status;
      if (filters.dateFrom) filterParams.date_from = filters.dateFrom;
      if (filters.dateTo) filterParams.date_to = filters.dateTo;
      if (sortBy) filterParams.sort_by = sortBy;
      if (sortOrder) filterParams.sort_order = sortOrder;

      const response = await reportService.listReports(filterParams, currentPage, pageSize);
      setReports(response.reports || []);
      setTotalPages(response.total_pages || 1);
      setTotalReports(response.total_records || 0);
    } catch (err) {
      setError(err.message || 'Failed to fetch reports');
    } finally {
      if (!silent) setLoading(false);
    }
  };

  const handleFilterChange = (field, value) => {
    setFilters((prev) => ({ ...prev, [field]: value }));
    setCurrentPage(1);
  };

  const handleSortChange = (field) => {
    if (sortBy === field) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(field);
      setSortOrder('desc');
    }
    setCurrentPage(1);
  };

  const handlePreview = async (report) => {
    setSelectedReport(report);
    setShowPreview(true);
  };

  const handleDownload = async (reportId, format) => {
    try {
      setDownloading((prev) => new Set(prev).add(reportId));
      const blob = await reportService.downloadReport(reportId);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `report_${reportId}.${format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      alert(`Failed to download report: ${err.message}`);
    } finally {
      setDownloading((prev) => {
        const next = new Set(prev);
        next.delete(reportId);
        return next;
      });
    }
  };

  const handleBatchDownload = async () => {
    for (const reportId of selectedReports) {
      const report = reports.find((r) => r.report_id === reportId);
      if (report && report.status === 'completed') {
        await handleDownload(reportId, report.format);
      }
    }
    setSelectedReports(new Set());
  };

  const toggleReportSelection = (reportId) => {
    setSelectedReports((prev) => {
      const next = new Set(prev);
      if (next.has(reportId)) {
        next.delete(reportId);
      } else {
        next.add(reportId);
      }
      return next;
    });
  };

  const toggleSelectAll = () => {
    if (selectedReports.size === reports.filter((r) => r.status === 'completed').length) {
      setSelectedReports(new Set());
    } else {
      setSelectedReports(
        new Set(reports.filter((r) => r.status === 'completed').map((r) => r.report_id))
      );
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'pending':
        return <span className="status-icon status-pending">⏳</span>;
      case 'completed':
        return <span className="status-icon status-completed">✓</span>;
      case 'failed':
        return <span className="status-icon status-failed">✗</span>;
      default:
        return null;
    }
  };

  const getReportTypeLabel = (type) => {
    const labels = {
      analysis: 'Analysis',
      activity: 'Activity',
      environmental: 'Environmental',
    };
    return labels[type] || type;
  };

  if (loading && reports.length === 0) {
    return <Loading message="Loading reports..." />;
  }

  return (
    <div className="reports-page">
      <div className="page-header">
        <h1>Reports</h1>
        <p className="page-description">View and download your generated reports</p>
      </div>

      {/* Filters Section */}
      <div className="reports-filters">
        <div className="filter-group">
          <label htmlFor="filter-type">Type</label>
          <select
            id="filter-type"
            value={filters.type}
            onChange={(e) => handleFilterChange('type', e.target.value)}
          >
            <option value="">All Types</option>
            <option value="analysis">Analysis</option>
            <option value="activity">Activity</option>
            <option value="environmental">Environmental</option>
          </select>
        </div>

        <div className="filter-group">
          <label htmlFor="filter-format">Format</label>
          <select
            id="filter-format"
            value={filters.format}
            onChange={(e) => handleFilterChange('format', e.target.value)}
          >
            <option value="">All Formats</option>
            <option value="pdf">PDF</option>
            <option value="json">JSON</option>
            <option value="csv">CSV</option>
          </select>
        </div>

        <div className="filter-group">
          <label htmlFor="filter-status">Status</label>
          <select
            id="filter-status"
            value={filters.status}
            onChange={(e) => handleFilterChange('status', e.target.value)}
          >
            <option value="">All Status</option>
            <option value="pending">Pending</option>
            <option value="completed">Completed</option>
            <option value="failed">Failed</option>
          </select>
        </div>

        <div className="filter-group">
          <label htmlFor="filter-date-from">From Date</label>
          <input
            type="date"
            id="filter-date-from"
            value={filters.dateFrom}
            onChange={(e) => handleFilterChange('dateFrom', e.target.value)}
          />
        </div>

        <div className="filter-group">
          <label htmlFor="filter-date-to">To Date</label>
          <input
            type="date"
            id="filter-date-to"
            value={filters.dateTo}
            onChange={(e) => handleFilterChange('dateTo', e.target.value)}
          />
        </div>

        <button
          className="btn-secondary"
          onClick={() => {
            setFilters({ type: '', format: '', status: '', dateFrom: '', dateTo: '' });
            setCurrentPage(1);
          }}
        >
          Clear Filters
        </button>
      </div>

      {/* Batch Actions */}
      {selectedReports.size > 0 && (
        <div className="batch-actions">
          <span>{selectedReports.size} report(s) selected</span>
          <button className="btn-primary" onClick={handleBatchDownload}>
            Download Selected
          </button>
          <button className="btn-secondary" onClick={() => setSelectedReports(new Set())}>
            Clear Selection
          </button>
        </div>
      )}

      {/* Error Message */}
      {error && (
        <div className="error-message">
          <p>{error}</p>
          <button onClick={() => fetchReports()}>Retry</button>
        </div>
      )}

      {/* Reports List */}
      {reports.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon">📊</div>
          <h2>No Reports Yet</h2>
          <p>Generate reports from the Analysis page to see them here.</p>
        </div>
      ) : (
        <>
          <div className="reports-table-container">
            <table className="reports-table">
              <thead>
                <tr>
                  <th>
                    <input
                      type="checkbox"
                      checked={
                        selectedReports.size ===
                        reports.filter((r) => r.status === 'completed').length
                      }
                      onChange={toggleSelectAll}
                      aria-label="Select all reports"
                    />
                  </th>
                  <th>Status</th>
                  <th
                    className="sortable"
                    onClick={() => handleSortChange('type')}
                    role="button"
                    tabIndex={0}
                  >
                    Type {sortBy === 'type' && (sortOrder === 'asc' ? '↑' : '↓')}
                  </th>
                  <th
                    className="sortable"
                    onClick={() => handleSortChange('date')}
                    role="button"
                    tabIndex={0}
                  >
                    Date {sortBy === 'date' && (sortOrder === 'asc' ? '↑' : '↓')}
                  </th>
                  <th>Format</th>
                  <th
                    className="sortable"
                    onClick={() => handleSortChange('size')}
                    role="button"
                    tabIndex={0}
                  >
                    Size {sortBy === 'size' && (sortOrder === 'asc' ? '↑' : '↓')}
                  </th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {reports.map((report) => (
                  <tr key={report.report_id}>
                    <td>
                      <input
                        type="checkbox"
                        checked={selectedReports.has(report.report_id)}
                        onChange={() => toggleReportSelection(report.report_id)}
                        disabled={report.status !== 'completed'}
                        aria-label={`Select report ${report.report_id}`}
                      />
                    </td>
                    <td>
                      {getStatusIcon(report.status)}
                      <span className={`status-text status-${report.status}`}>
                        {report.status}
                      </span>
                    </td>
                    <td>{getReportTypeLabel(report.report_type)}</td>
                    <td>{formatters.formatDateTime(report.generated_at)}</td>
                    <td>
                      <span className="format-badge">{report.format.toUpperCase()}</span>
                    </td>
                    <td>{formatters.formatFileSize(report.size_bytes)}</td>
                    <td>
                      <div className="action-buttons">
                        {report.status === 'completed' && (
                          <>
                            <button
                              className="btn-icon"
                              onClick={() => handlePreview(report)}
                              title="Preview"
                              aria-label="Preview report"
                            >
                              👁️
                            </button>
                            <button
                              className="btn-icon"
                              onClick={() => handleDownload(report.report_id, report.format)}
                              disabled={downloading.has(report.report_id)}
                              title="Download"
                              aria-label="Download report"
                            >
                              {downloading.has(report.report_id) ? '⏳' : '⬇️'}
                            </button>
                          </>
                        )}
                        {report.status === 'failed' && (
                          <button
                            className="btn-icon"
                            onClick={() => alert('Retry functionality coming soon')}
                            title="Retry"
                            aria-label="Retry report generation"
                          >
                            🔄
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          <div className="pagination">
            <div className="pagination-info">
              Showing {(currentPage - 1) * pageSize + 1} to{' '}
              {Math.min(currentPage * pageSize, totalReports)} of {totalReports} reports
            </div>
            <div className="pagination-controls">
              <button
                onClick={() => setCurrentPage(1)}
                disabled={currentPage === 1}
                aria-label="First page"
              >
                ⏮️
              </button>
              <button
                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                disabled={currentPage === 1}
                aria-label="Previous page"
              >
                ◀️
              </button>
              <span className="page-indicator">
                Page {currentPage} of {totalPages}
              </span>
              <button
                onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                disabled={currentPage === totalPages}
                aria-label="Next page"
              >
                ▶️
              </button>
              <button
                onClick={() => setCurrentPage(totalPages)}
                disabled={currentPage === totalPages}
                aria-label="Last page"
              >
                ⏭️
              </button>
            </div>
          </div>
        </>
      )}

      {/* Preview Modal */}
      {showPreview && selectedReport && (
        <div className="modal-overlay" onClick={() => setShowPreview(false)}>
          <div className="modal-content report-preview" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>Report Preview</h2>
              <button
                className="modal-close"
                onClick={() => setShowPreview(false)}
                aria-label="Close preview"
              >
                ✕
              </button>
            </div>
            <div className="modal-body">
              <div className="report-metadata">
                <div className="metadata-item">
                  <strong>Type:</strong> {getReportTypeLabel(selectedReport.report_type)}
                </div>
                <div className="metadata-item">
                  <strong>Format:</strong> {selectedReport.format.toUpperCase()}
                </div>
                <div className="metadata-item">
                  <strong>Generated:</strong> {formatters.formatDateTime(selectedReport.generated_at)}
                </div>
                <div className="metadata-item">
                  <strong>Size:</strong> {formatters.formatFileSize(selectedReport.size_bytes)}
                </div>
                <div className="metadata-item">
                  <strong>Version:</strong> {selectedReport.version || '1.0'}
                </div>
              </div>

              {selectedReport.format === 'pdf' && (
                <div className="pdf-preview">
                  <iframe
                    src={`/api/v1/reports/download/${selectedReport.report_id}`}
                    title="PDF Preview"
                    width="100%"
                    height="600px"
                  />
                </div>
              )}

              {(selectedReport.format === 'json' || selectedReport.format === 'csv') && (
                <div className="text-preview">
                  <p>Preview for {selectedReport.format.toUpperCase()} files is available after download.</p>
                </div>
              )}
            </div>
            <div className="modal-footer">
              <button
                className="btn-primary"
                onClick={() => handleDownload(selectedReport.report_id, selectedReport.format)}
              >
                Download Report
              </button>
              <button className="btn-secondary" onClick={() => setShowPreview(false)}>
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default ReportsPage;
