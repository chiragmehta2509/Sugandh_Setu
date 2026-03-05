import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import ReportsPage from '../ReportsPage';
import { reportService } from '../../services/reportService';

// Mock the services
vi.mock('../../services/reportService');
vi.mock('../../stores/authStore', () => ({
  useAuthStore: () => ({
    user: { username: 'testuser' },
  }),
}));

const mockReports = [
  {
    report_id: 'report-001',
    report_type: 'analysis',
    format: 'pdf',
    status: 'completed',
    size_bytes: 245678,
    generated_at: '2024-01-15T10:30:00Z',
    version: '1.0',
  },
  {
    report_id: 'report-002',
    report_type: 'activity',
    format: 'json',
    status: 'pending',
    size_bytes: 123456,
    generated_at: '2024-01-14T09:20:00Z',
    version: '1.0',
  },
  {
    report_id: 'report-003',
    report_type: 'environmental',
    format: 'csv',
    status: 'failed',
    size_bytes: 98765,
    generated_at: '2024-01-13T08:10:00Z',
    version: '1.0',
  },
];

describe('ReportsPage', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders the reports page with title', async () => {
    reportService.listReports.mockResolvedValue({
      reports: mockReports,
      total_records: 3,
      total_pages: 1,
      current_page: 1,
      page_size: 20,
    });

    render(
      <BrowserRouter>
        <ReportsPage />
      </BrowserRouter>
    );

    expect(screen.getByText('Reports')).toBeInTheDocument();
    expect(screen.getByText('View and download your generated reports')).toBeInTheDocument();
  });

  it('displays reports list after loading', async () => {
    reportService.listReports.mockResolvedValue({
      reports: mockReports,
      total_records: 3,
      total_pages: 1,
      current_page: 1,
      page_size: 20,
    });

    render(
      <BrowserRouter>
        <ReportsPage />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Analysis')).toBeInTheDocument();
      expect(screen.getByText('Activity')).toBeInTheDocument();
      expect(screen.getByText('Environmental')).toBeInTheDocument();
    });
  });

  it('displays empty state when no reports', async () => {
    reportService.listReports.mockResolvedValue({
      reports: [],
      total_records: 0,
      total_pages: 0,
      current_page: 1,
      page_size: 20,
    });

    render(
      <BrowserRouter>
        <ReportsPage />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('No Reports Yet')).toBeInTheDocument();
      expect(
        screen.getByText('Generate reports from the Analysis page to see them here.')
      ).toBeInTheDocument();
    });
  });

  it('shows status icons correctly', async () => {
    reportService.listReports.mockResolvedValue({
      reports: mockReports,
      total_records: 3,
      total_pages: 1,
      current_page: 1,
      page_size: 20,
    });

    render(
      <BrowserRouter>
        <ReportsPage />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('completed')).toBeInTheDocument();
      expect(screen.getByText('pending')).toBeInTheDocument();
      expect(screen.getByText('failed')).toBeInTheDocument();
    });
  });

  it('applies filters correctly', async () => {
    reportService.listReports.mockResolvedValue({
      reports: mockReports,
      total_records: 3,
      total_pages: 1,
      current_page: 1,
      page_size: 20,
    });

    render(
      <BrowserRouter>
        <ReportsPage />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Analysis')).toBeInTheDocument();
    });

    // Change type filter
    const typeFilter = screen.getByLabelText('Type');
    fireEvent.change(typeFilter, { target: { value: 'analysis' } });

    await waitFor(() => {
      expect(reportService.listReports).toHaveBeenCalledWith(
        expect.objectContaining({ type: 'analysis' }),
        1,
        20
      );
    });
  });

  it('handles pagination correctly', async () => {
    reportService.listReports.mockResolvedValue({
      reports: mockReports,
      total_records: 50,
      total_pages: 3,
      current_page: 1,
      page_size: 20,
    });

    render(
      <BrowserRouter>
        <ReportsPage />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Page 1 of 3')).toBeInTheDocument();
    });

    // Click next page
    const nextButton = screen.getByLabelText('Next page');
    fireEvent.click(nextButton);

    await waitFor(() => {
      expect(reportService.listReports).toHaveBeenCalledWith(expect.anything(), 2, 20);
    });
  });

  it('opens preview modal when preview button clicked', async () => {
    reportService.listReports.mockResolvedValue({
      reports: [mockReports[0]], // Only completed report
      total_records: 1,
      total_pages: 1,
      current_page: 1,
      page_size: 20,
    });

    render(
      <BrowserRouter>
        <ReportsPage />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Analysis')).toBeInTheDocument();
    });

    // Click preview button
    const previewButton = screen.getByLabelText('Preview report');
    fireEvent.click(previewButton);

    await waitFor(() => {
      expect(screen.getByText('Report Preview')).toBeInTheDocument();
    });
  });

  it('handles download correctly', async () => {
    const mockBlob = new Blob(['test'], { type: 'application/pdf' });
    reportService.listReports.mockResolvedValue({
      reports: [mockReports[0]],
      total_records: 1,
      total_pages: 1,
      current_page: 1,
      page_size: 20,
    });
    reportService.downloadReport.mockResolvedValue(mockBlob);

    // Mock URL.createObjectURL
    global.URL.createObjectURL = vi.fn(() => 'blob:mock-url');
    global.URL.revokeObjectURL = vi.fn();

    render(
      <BrowserRouter>
        <ReportsPage />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Analysis')).toBeInTheDocument();
    });

    // Click download button
    const downloadButton = screen.getByLabelText('Download report');
    fireEvent.click(downloadButton);

    await waitFor(() => {
      expect(reportService.downloadReport).toHaveBeenCalledWith('report-001');
    });
  });

  it('handles batch selection and download', async () => {
    reportService.listReports.mockResolvedValue({
      reports: mockReports.filter((r) => r.status === 'completed'),
      total_records: 1,
      total_pages: 1,
      current_page: 1,
      page_size: 20,
    });

    render(
      <BrowserRouter>
        <ReportsPage />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Analysis')).toBeInTheDocument();
    });

    // Select a report
    const checkbox = screen.getByLabelText('Select report report-001');
    fireEvent.click(checkbox);

    await waitFor(() => {
      expect(screen.getByText('1 report(s) selected')).toBeInTheDocument();
    });
  });

  it('displays error message on fetch failure', async () => {
    reportService.listReports.mockRejectedValue(new Error('Network error'));

    render(
      <BrowserRouter>
        <ReportsPage />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Network error')).toBeInTheDocument();
    });
  });

  it('clears filters when clear button clicked', async () => {
    reportService.listReports.mockResolvedValue({
      reports: mockReports,
      total_records: 3,
      total_pages: 1,
      current_page: 1,
      page_size: 20,
    });

    render(
      <BrowserRouter>
        <ReportsPage />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Analysis')).toBeInTheDocument();
    });

    // Set a filter
    const typeFilter = screen.getByLabelText('Type');
    fireEvent.change(typeFilter, { target: { value: 'analysis' } });

    // Click clear filters
    const clearButton = screen.getByText('Clear Filters');
    fireEvent.click(clearButton);

    await waitFor(() => {
      expect(typeFilter.value).toBe('');
    });
  });
});
