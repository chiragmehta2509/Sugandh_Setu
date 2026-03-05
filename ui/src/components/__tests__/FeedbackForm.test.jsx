import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import FeedbackForm from '../FeedbackForm';
import { feedbackService } from '../../services/feedbackService';

vi.mock('../../services/feedbackService');

describe('FeedbackForm', () => {
  const mockAnalysisId = 'test-analysis-123';

  beforeEach(() => {
    vi.clearAllMocks();
    feedbackService.getFeedback.mockResolvedValue({ feedback: null });
  });

  it('renders feedback form with all elements', async () => {
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    
    await waitFor(() => {
      expect(screen.getByText(/Rating/i)).toBeInTheDocument();
      expect(screen.getByText(/Feedback/i)).toBeInTheDocument();
      expect(screen.getByRole('textbox')).toBeInTheDocument();
      expect(screen.getByText(/Submit Feedback/i)).toBeInTheDocument();
    });
  });

  it('shows loading state initially', () => {
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    expect(screen.getByText(/Loading feedback/i)).toBeInTheDocument();
  });

  it('loads existing feedback if available', async () => {
    const existingFeedback = {
      feedback_id: 'feedback-123',
      rating: 4,
      text: 'Great analysis!',
      created_at: '2024-01-15T10:00:00Z',
    };
    
    feedbackService.getFeedback.mockResolvedValue({ feedback: existingFeedback });
    
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    
    await waitFor(() => {
      expect(screen.getByText(/You previously submitted feedback/i)).toBeInTheDocument();
      expect(screen.getByRole('textbox')).toHaveValue('Great analysis!');
      expect(screen.getByText(/Update Feedback/i)).toBeInTheDocument();
    });
  });

  it('validates rating is required', async () => {
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    
    await waitFor(() => {
      expect(screen.getByRole('textbox')).toBeInTheDocument();
    });

    const textarea = screen.getByRole('textbox');
    fireEvent.change(textarea, { target: { value: 'This is valid feedback text' } });
    
    const submitButton = screen.getByText(/Submit Feedback/i);
    expect(submitButton).toBeDisabled();
  });

  it('validates feedback text length (minimum 10 characters)', async () => {
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    
    await waitFor(() => {
      expect(screen.getByRole('textbox')).toBeInTheDocument();
    });

    const textarea = screen.getByRole('textbox');
    
    // Too short
    fireEvent.change(textarea, { target: { value: 'Short' } });
    expect(screen.getByText(/minimum 10 characters/i)).toBeInTheDocument();
    
    const submitButton = screen.getByText(/Submit Feedback/i);
    expect(submitButton).toBeDisabled();
  });

  it('validates feedback text length (maximum 1000 characters)', async () => {
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    
    await waitFor(() => {
      expect(screen.getByRole('textbox')).toBeInTheDocument();
    });

    const textarea = screen.getByRole('textbox');
    const longText = 'a'.repeat(1001);
    
    fireEvent.change(textarea, { target: { value: longText } });
    expect(screen.getByText(/exceeds maximum/i)).toBeInTheDocument();
  });

  it('shows character count with correct styling', async () => {
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    
    await waitFor(() => {
      expect(screen.getByRole('textbox')).toBeInTheDocument();
    });

    const textarea = screen.getByRole('textbox');
    
    // Valid length
    fireEvent.change(textarea, { target: { value: 'This is a valid feedback text' } });
    const charCount = screen.getByText(/29 \/ 1000 characters/i);
    expect(charCount).toBeInTheDocument();
  });

  it('enables submit button when form is valid', async () => {
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    
    await waitFor(() => {
      expect(screen.getByRole('textbox')).toBeInTheDocument();
    });

    // Select rating
    const stars = screen.getAllByRole('radio');
    fireEvent.click(stars[3]); // 4 stars
    
    // Enter valid feedback
    const textarea = screen.getByRole('textbox');
    fireEvent.change(textarea, { target: { value: 'This is valid feedback text' } });
    
    const submitButton = screen.getByText(/Submit Feedback/i);
    expect(submitButton).not.toBeDisabled();
  });

  it('submits feedback successfully', async () => {
    feedbackService.submitFeedback.mockResolvedValue({ success: true });
    const onSubmitSuccess = vi.fn();
    
    render(<FeedbackForm analysisId={mockAnalysisId} onSubmitSuccess={onSubmitSuccess} />);
    
    await waitFor(() => {
      expect(screen.getByRole('textbox')).toBeInTheDocument();
    });

    // Fill form
    const stars = screen.getAllByRole('radio');
    fireEvent.click(stars[4]); // 5 stars
    
    const textarea = screen.getByRole('textbox');
    fireEvent.change(textarea, { target: { value: 'Excellent analysis results!' } });
    
    // Submit
    const submitButton = screen.getByText(/Submit Feedback/i);
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(feedbackService.submitFeedback).toHaveBeenCalledWith(
        mockAnalysisId,
        5,
        'Excellent analysis results!'
      );
    });

    await waitFor(() => {
      expect(screen.getByText(/Thank you for your feedback!/i)).toBeInTheDocument();
    });
  });

  it('updates existing feedback', async () => {
    const existingFeedback = {
      feedback_id: 'feedback-123',
      rating: 3,
      text: 'Good analysis',
      created_at: '2024-01-15T10:00:00Z',
    };
    
    feedbackService.getFeedback.mockResolvedValue({ feedback: existingFeedback });
    feedbackService.updateFeedback.mockResolvedValue({ success: true });
    
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    
    await waitFor(() => {
      expect(screen.getByText(/Update Feedback/i)).toBeInTheDocument();
    });

    // Update rating
    const stars = screen.getAllByRole('radio');
    fireEvent.click(stars[4]); // Change to 5 stars
    
    // Update text
    const textarea = screen.getByRole('textbox');
    fireEvent.change(textarea, { target: { value: 'Updated: Excellent analysis!' } });
    
    // Submit update
    const updateButton = screen.getByText(/Update Feedback/i);
    fireEvent.click(updateButton);
    
    await waitFor(() => {
      expect(feedbackService.updateFeedback).toHaveBeenCalledWith(
        'feedback-123',
        5,
        'Updated: Excellent analysis!'
      );
    });
  });

  it('handles submission error', async () => {
    feedbackService.submitFeedback.mockRejectedValue({
      response: { data: { message: 'Submission failed' } }
    });
    
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    
    await waitFor(() => {
      expect(screen.getByRole('textbox')).toBeInTheDocument();
    });

    // Fill and submit form
    const stars = screen.getAllByRole('radio');
    fireEvent.click(stars[3]);
    
    const textarea = screen.getByRole('textbox');
    fireEvent.change(textarea, { target: { value: 'Valid feedback text' } });
    
    const submitButton = screen.getByText(/Submit Feedback/i);
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText(/Submission failed/i)).toBeInTheDocument();
    });
  });

  it('calls onCancel when cancel button is clicked', async () => {
    const onCancel = vi.fn();
    
    render(<FeedbackForm analysisId={mockAnalysisId} onCancel={onCancel} />);
    
    await waitFor(() => {
      expect(screen.getByText(/Cancel/i)).toBeInTheDocument();
    });

    const cancelButton = screen.getByText(/Cancel/i);
    fireEvent.click(cancelButton);
    
    expect(onCancel).toHaveBeenCalled();
  });

  it('resets form to original values when reset is clicked', async () => {
    const existingFeedback = {
      feedback_id: 'feedback-123',
      rating: 3,
      text: 'Original feedback',
      created_at: '2024-01-15T10:00:00Z',
    };
    
    feedbackService.getFeedback.mockResolvedValue({ feedback: existingFeedback });
    
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    
    await waitFor(() => {
      expect(screen.getByText(/Reset/i)).toBeInTheDocument();
    });

    // Change values
    const stars = screen.getAllByRole('radio');
    fireEvent.click(stars[4]);
    
    const textarea = screen.getByRole('textbox');
    fireEvent.change(textarea, { target: { value: 'Modified feedback' } });
    
    // Reset
    const resetButton = screen.getByText(/Reset/i);
    fireEvent.click(resetButton);
    
    // Should show original values
    await waitFor(() => {
      expect(textarea).toHaveValue('Original feedback');
    });
  });

  it('shows submitting state during submission', async () => {
    feedbackService.submitFeedback.mockImplementation(() => 
      new Promise(resolve => setTimeout(resolve, 100))
    );
    
    render(<FeedbackForm analysisId={mockAnalysisId} />);
    
    await waitFor(() => {
      expect(screen.getByRole('textbox')).toBeInTheDocument();
    });

    // Fill form
    const stars = screen.getAllByRole('radio');
    fireEvent.click(stars[3]);
    
    const textarea = screen.getByRole('textbox');
    fireEvent.change(textarea, { target: { value: 'Valid feedback text' } });
    
    // Submit
    const submitButton = screen.getByText(/Submit Feedback/i);
    fireEvent.click(submitButton);
    
    // Should show submitting state
    expect(screen.getByText(/Submitting/i)).toBeInTheDocument();
  });
});
