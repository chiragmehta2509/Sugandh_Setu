import { useState, useEffect } from 'react';
import PropTypes from 'prop-types';
import StarRating from './StarRating';
import { feedbackService } from '../services/feedbackService';
import { validators } from '../utils/validators';

function FeedbackForm({ analysisId, onSubmitSuccess, onCancel }) {
  const [rating, setRating] = useState(0);
  const [feedbackText, setFeedbackText] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [existingFeedback, setExistingFeedback] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  const MIN_CHARS = 10;
  const MAX_CHARS = 1000;
  const charCount = feedbackText.length;
  const isValidLength = charCount >= MIN_CHARS && charCount <= MAX_CHARS;
  const isValidRating = validators.validateRating(rating);
  const isFormValid = isValidRating && isValidLength;

  useEffect(() => {
    loadExistingFeedback();
  }, [analysisId]);

  const loadExistingFeedback = async () => {
    try {
      setIsLoading(true);
      const data = await feedbackService.getFeedback(analysisId);
      if (data && data.feedback) {
        setExistingFeedback(data.feedback);
        setRating(data.feedback.rating);
        setFeedbackText(data.feedback.text);
      }
    } catch (err) {
      // No existing feedback or error loading - that's okay
      console.log('No existing feedback found');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!isFormValid) {
      return;
    }

    setIsSubmitting(true);
    setError(null);

    try {
      if (existingFeedback) {
        await feedbackService.updateFeedback(existingFeedback.feedback_id, rating, feedbackText);
      } else {
        await feedbackService.submitFeedback(analysisId, rating, feedbackText);
      }
      
      setSuccess(true);
      
      // Call success callback after a short delay
      setTimeout(() => {
        if (onSubmitSuccess) {
          onSubmitSuccess();
        }
      }, 1500);
    } catch (err) {
      console.error('Error submitting feedback:', err);
      setError(
        err.response?.data?.message || 
        'Failed to submit feedback. Please try again.'
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleReset = () => {
    setRating(existingFeedback?.rating || 0);
    setFeedbackText(existingFeedback?.text || '');
    setError(null);
    setSuccess(false);
  };

  const getCharCountClass = () => {
    if (charCount === 0) return 'char-count';
    if (charCount < MIN_CHARS) return 'char-count char-count-low';
    if (charCount > MAX_CHARS) return 'char-count char-count-high';
    return 'char-count char-count-valid';
  };

  if (isLoading) {
    return (
      <div className="feedback-form loading">
        <div className="spinner" aria-hidden="true"></div>
        <p>Loading feedback...</p>
      </div>
    );
  }

  if (success) {
    return (
      <div className="feedback-form success">
        <div className="success-icon" aria-hidden="true">✓</div>
        <h3>Thank you for your feedback!</h3>
        <p>Your feedback has been {existingFeedback ? 'updated' : 'submitted'} successfully.</p>
      </div>
    );
  }

  return (
    <div className="feedback-form">
      {existingFeedback && (
        <div className="feedback-notice">
          <p>You previously submitted feedback for this analysis. You can update it below.</p>
          <p className="feedback-date">
            Submitted on: {new Date(existingFeedback.created_at).toLocaleDateString()}
          </p>
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="rating" className="form-label required">
            Rating
          </label>
          <p className="form-help">How would you rate this analysis?</p>
          <StarRating 
            value={rating} 
            onChange={setRating}
            size="large"
          />
          {!isValidRating && rating === 0 && (
            <p className="form-error" role="alert">
              Please select a rating
            </p>
          )}
        </div>

        <div className="form-group">
          <label htmlFor="feedback-text" className="form-label required">
            Feedback
          </label>
          <p className="form-help">
            Share your thoughts about the analysis results (10-1000 characters)
          </p>
          <textarea
            id="feedback-text"
            className="form-textarea"
            value={feedbackText}
            onChange={(e) => setFeedbackText(e.target.value)}
            placeholder="Tell us what you think about the analysis accuracy, usefulness, or any suggestions for improvement..."
            rows={6}
            maxLength={MAX_CHARS}
            aria-describedby="char-count"
            aria-invalid={!isValidLength && charCount > 0}
          />
          <div id="char-count" className={getCharCountClass()}>
            {charCount} / {MAX_CHARS} characters
            {charCount > 0 && charCount < MIN_CHARS && (
              <span className="char-count-message">
                {' '}(minimum {MIN_CHARS} characters)
              </span>
            )}
            {charCount > MAX_CHARS && (
              <span className="char-count-message">
                {' '}(exceeds maximum)
              </span>
            )}
          </div>
        </div>

        {error && (
          <div className="form-error-box" role="alert">
            <strong>Error:</strong> {error}
          </div>
        )}

        <div className="form-actions">
          <button
            type="submit"
            className="btn btn-primary"
            disabled={!isFormValid || isSubmitting}
          >
            {isSubmitting ? (
              <>
                <span className="spinner-small" aria-hidden="true"></span>
                Submitting...
              </>
            ) : (
              existingFeedback ? 'Update Feedback' : 'Submit Feedback'
            )}
          </button>
          
          {existingFeedback && (
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handleReset}
              disabled={isSubmitting}
            >
              Reset
            </button>
          )}
          
          {onCancel && (
            <button
              type="button"
              className="btn btn-secondary"
              onClick={onCancel}
              disabled={isSubmitting}
            >
              Cancel
            </button>
          )}
        </div>
      </form>
    </div>
  );
}

FeedbackForm.propTypes = {
  analysisId: PropTypes.string.isRequired,
  onSubmitSuccess: PropTypes.func,
  onCancel: PropTypes.func,
};

export default FeedbackForm;
