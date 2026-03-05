import { useOfflineDetection } from '../hooks/useOfflineDetection';
import '../styles/offline-indicator.css';

/**
 * Offline Indicator Component
 * Shows a banner when the user is offline
 */
function OfflineIndicator() {
  const { isOnline } = useOfflineDetection({ showNotifications: false });

  if (isOnline) {
    return null;
  }

  return (
    <div className="offline-indicator" role="alert" aria-live="assertive">
      <div className="offline-indicator-content">
        <svg
          className="offline-indicator-icon"
          viewBox="0 0 20 20"
          fill="currentColor"
        >
          <path
            fillRule="evenodd"
            d="M3 3a1 1 0 000 2v8a2 2 0 002 2h2.586l-1.293 1.293a1 1 0 101.414 1.414L10 15.414l2.293 2.293a1 1 0 001.414-1.414L12.414 15H15a2 2 0 002-2V5a1 1 0 100-2H3zm11.707 4.707a1 1 0 00-1.414-1.414L10 9.586 6.707 6.293a1 1 0 00-1.414 1.414L8.586 11l-3.293 3.293a1 1 0 101.414 1.414L10 12.414l3.293 3.293a1 1 0 001.414-1.414L11.414 11l3.293-3.293z"
            clipRule="evenodd"
          />
        </svg>
        <span className="offline-indicator-text">
          You are offline. Some features may not be available.
        </span>
      </div>
    </div>
  );
}

export default OfflineIndicator;
