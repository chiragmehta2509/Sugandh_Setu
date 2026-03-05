import { useEffect } from 'react';
import PropTypes from 'prop-types';
import FeedbackForm from './FeedbackForm';
import { useFocusTrap, useFocusRestore } from '../hooks/useFocusManagement';

function FeedbackModal({ isOpen, onClose, analysisId, analysisName }) {
  const focusTrapRef = useFocusTrap(isOpen);
  const saveFocus = useFocusRestore();

  useEffect(() => {
    if (isOpen) {
      saveFocus();
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = 'unset';
    }

    return () => {
      document.body.style.overflow = 'unset';
    };
  }, [isOpen, saveFocus]);

  useEffect(() => {
    const handleEscape = (e) => {
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };

    document.addEventListener('keydown', handleEscape);
    return () => document.removeEventListener('keydown', handleEscape);
  }, [isOpen, onClose]);

  if (!isOpen) {
    return null;
  }

  const handleBackdropClick = (e) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  const handleSubmitSuccess = () => {
    setTimeout(() => {
      onClose();
    }, 1500);
  };

  return (
    <div 
      className="modal-backdrop" 
      onClick={handleBackdropClick}
      role="dialog"
      aria-modal="true"
      aria-labelledby="feedback-modal-title"
      aria-describedby="feedback-modal-description"
    >
      <div className="modal-content feedback-modal" ref={focusTrapRef}>
        <div className="modal-header">
          <h2 id="feedback-modal-title">Provide Feedback</h2>
          <button
            type="button"
            className="modal-close"
            onClick={onClose}
            aria-label="Close feedback form"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
              aria-hidden="true"
            >
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        </div>

        {analysisName && (
          <div className="modal-subtitle" id="feedback-modal-description">
            <p>Analysis: <strong>{analysisName}</strong></p>
          </div>
        )}

        <div className="modal-body">
          <FeedbackForm
            analysisId={analysisId}
            onSubmitSuccess={handleSubmitSuccess}
            onCancel={onClose}
          />
        </div>
      </div>
    </div>
  );
}

FeedbackModal.propTypes = {
  isOpen: PropTypes.bool.isRequired,
  onClose: PropTypes.func.isRequired,
  analysisId: PropTypes.string.isRequired,
  analysisName: PropTypes.string,
};

export default FeedbackModal;
