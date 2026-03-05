import { useState, useEffect, useRef } from 'react';
import { validators } from '../utils/validators';
import { validationService } from '../services/validationService';

function GPSLocationCapture({ onLocationCapture, initialLocation = null }) {
  const [location, setLocation] = useState(initialLocation || {
    latitude: '',
    longitude: '',
    accuracy: null,
    timestamp: null,
  });
  const [isCapturing, setIsCapturing] = useState(false);
  const [validationError, setValidationError] = useState('');
  const [serverValidation, setServerValidation] = useState(null);
  const [isValidating, setIsValidating] = useState(false);
  const [permissionStatus, setPermissionStatus] = useState('prompt'); // 'prompt', 'granted', 'denied'
  const mapRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const markerRef = useRef(null);

  // Initialize map when component mounts
  useEffect(() => {
    initializeMap();
    checkGeolocationPermission();

    return () => {
      // Cleanup map on unmount
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, []);

  // Update map marker when location changes
  useEffect(() => {
    if (location.latitude && location.longitude && mapInstanceRef.current) {
      updateMapMarker(parseFloat(location.latitude), parseFloat(location.longitude));
    }
  }, [location.latitude, location.longitude]);

  // Check geolocation permission status
  const checkGeolocationPermission = async () => {
    if (!navigator.permissions) {
      return;
    }

    try {
      const result = await navigator.permissions.query({ name: 'geolocation' });
      setPermissionStatus(result.state);

      result.addEventListener('change', () => {
        setPermissionStatus(result.state);
      });
    } catch (error) {
      console.log('Permission API not supported');
    }
  };

  // Initialize Leaflet map (using simple implementation without external library)
  const initializeMap = () => {
    if (!mapRef.current || mapInstanceRef.current) {
      return;
    }

    // For MVP, we'll use a simple static map placeholder
    // In production, integrate with Leaflet or Google Maps
    const mapContainer = mapRef.current;
    mapContainer.innerHTML = `
      <div class="map-placeholder">
        <div class="map-placeholder-content">
          <span class="map-icon">🗺️</span>
          <p>Map View</p>
          <p class="map-placeholder-hint">Location will be displayed here</p>
        </div>
      </div>
    `;

    // Store reference for cleanup
    mapInstanceRef.current = { remove: () => {} };
  };

  // Update map marker (simplified for MVP)
  const updateMapMarker = (lat, lon) => {
    if (!mapRef.current) return;

    const mapContainer = mapRef.current;
    mapContainer.innerHTML = `
      <div class="map-placeholder map-with-location">
        <div class="map-placeholder-content">
          <span class="map-icon">📍</span>
          <p class="map-coordinates">${lat.toFixed(6)}°, ${lon.toFixed(6)}°</p>
          <p class="map-placeholder-hint">Location captured</p>
        </div>
      </div>
    `;
  };

  // Capture current GPS location
  const captureCurrentLocation = () => {
    if (!navigator.geolocation) {
      setValidationError('Geolocation is not supported by your browser');
      return;
    }

    setIsCapturing(true);
    setValidationError('');

    const options = {
      enableHighAccuracy: true,
      timeout: 10000,
      maximumAge: 0,
    };

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const newLocation = {
          latitude: position.coords.latitude.toString(),
          longitude: position.coords.longitude.toString(),
          accuracy: position.coords.accuracy,
          timestamp: new Date(position.timestamp).toISOString(),
        };

        setLocation(newLocation);
        setIsCapturing(false);

        // Validate on server
        validateLocationOnServer(newLocation);
      },
      (error) => {
        setIsCapturing(false);
        
        switch (error.code) {
          case error.PERMISSION_DENIED:
            setValidationError('Location permission denied. Please enable location access in your browser settings.');
            setPermissionStatus('denied');
            break;
          case error.POSITION_UNAVAILABLE:
            setValidationError('Location information is unavailable. Please try again.');
            break;
          case error.TIMEOUT:
            setValidationError('Location request timed out. Please try again.');
            break;
          default:
            setValidationError('An unknown error occurred while capturing location.');
            break;
        }
      },
      options
    );
  };

  // Handle manual coordinate input
  const handleCoordinateChange = (field, value) => {
    const newLocation = { ...location, [field]: value };
    setLocation(newLocation);
    setValidationError('');
    setServerValidation(null);

    // Client-side validation
    if (newLocation.latitude && newLocation.longitude) {
      const validation = validators.validateGPSCoordinates(
        newLocation.latitude,
        newLocation.longitude
      );

      if (!validation.valid) {
        setValidationError(validation.error);
      }
    }
  };

  // Validate location on server
  const validateLocationOnServer = async (loc) => {
    if (!loc.latitude || !loc.longitude) {
      return;
    }

    setIsValidating(true);
    setServerValidation(null);

    try {
      const result = await validationService.validateGPS(
        parseFloat(loc.latitude),
        parseFloat(loc.longitude),
        loc.accuracy,
        loc.timestamp
      );

      setServerValidation(result);
      setIsValidating(false);

      if (!result.valid) {
        setValidationError(result.errors?.[0]?.message || 'Server validation failed');
      }
    } catch (error) {
      setIsValidating(false);
      setValidationError('Server validation failed. Please try again.');
    }
  };

  // Handle confirm location
  const handleConfirmLocation = () => {
    // Client-side validation
    const validation = validators.validateGPSCoordinates(
      location.latitude,
      location.longitude
    );

    if (!validation.valid) {
      setValidationError(validation.error);
      return;
    }

    // Check accuracy if available
    if (location.accuracy && location.accuracy > 100) {
      setValidationError(`Location accuracy is ${location.accuracy.toFixed(0)}m. Required: ≤100m. Please try capturing location again.`);
      return;
    }

    // Check timestamp if available
    if (location.timestamp) {
      const timestampAge = Date.now() - new Date(location.timestamp).getTime();
      const maxAge = 24 * 60 * 60 * 1000; // 24 hours

      if (timestampAge > maxAge) {
        setValidationError('Location timestamp is older than 24 hours. Please capture a fresh location.');
        return;
      }
    }

    // Call parent callback
    if (onLocationCapture) {
      onLocationCapture({
        latitude: parseFloat(location.latitude),
        longitude: parseFloat(location.longitude),
        accuracy: location.accuracy,
        timestamp: location.timestamp || new Date().toISOString(),
      });
    }
  };

  // Clear location
  const handleClearLocation = () => {
    setLocation({
      latitude: '',
      longitude: '',
      accuracy: null,
      timestamp: null,
    });
    setValidationError('');
    setServerValidation(null);
    initializeMap();
  };

  const hasLocation = location.latitude && location.longitude;
  const isValid = hasLocation && !validationError && serverValidation?.valid !== false;

  return (
    <div className="gps-location-capture">
      {/* Map Display */}
      <div className="location-map-container">
        <div ref={mapRef} className="location-map"></div>
        
        {/* Accuracy Indicator */}
        {location.accuracy && (
          <div className={`accuracy-indicator ${location.accuracy <= 100 ? 'accuracy-good' : 'accuracy-poor'}`}>
            <span className="accuracy-icon">
              {location.accuracy <= 100 ? '✓' : '⚠'}
            </span>
            <span className="accuracy-text">
              Accuracy: ±{location.accuracy.toFixed(0)}m
              {location.accuracy > 100 && ' (Required: ≤100m)'}
            </span>
          </div>
        )}
      </div>

      {/* Permission Status */}
      {permissionStatus === 'denied' && (
        <div className="permission-denied-notice" role="alert">
          <span className="notice-icon">🔒</span>
          <div className="notice-content">
            <strong>Location Access Denied</strong>
            <p>Please enable location permissions in your browser settings to use automatic location capture.</p>
          </div>
        </div>
      )}

      {/* Capture Button */}
      <div className="location-capture-section">
        <button
          className="capture-location-button"
          onClick={captureCurrentLocation}
          disabled={isCapturing || permissionStatus === 'denied'}
        >
          {isCapturing ? (
            <>
              <span className="spinner" aria-hidden="true"></span>
              Capturing Location...
            </>
          ) : (
            <>
              <span className="button-icon">📍</span>
              Use Current Location
            </>
          )}
        </button>

        <div className="or-divider">
          <span>or enter manually</span>
        </div>
      </div>

      {/* Manual Input */}
      <div className="manual-coordinates-section">
        <div className="coordinate-inputs">
          <div className="form-group">
            <label htmlFor="latitude">
              Latitude <span className="required">*</span>
            </label>
            <input
              id="latitude"
              type="number"
              step="0.000001"
              min="-90"
              max="90"
              value={location.latitude}
              onChange={(e) => handleCoordinateChange('latitude', e.target.value)}
              placeholder="e.g., 28.6139"
              className={validationError && location.latitude ? 'input-error' : ''}
              disabled={isCapturing}
            />
            <span className="input-hint">Range: -90 to 90</span>
          </div>

          <div className="form-group">
            <label htmlFor="longitude">
              Longitude <span className="required">*</span>
            </label>
            <input
              id="longitude"
              type="number"
              step="0.000001"
              min="-180"
              max="180"
              value={location.longitude}
              onChange={(e) => handleCoordinateChange('longitude', e.target.value)}
              placeholder="e.g., 77.2090"
              className={validationError && location.longitude ? 'input-error' : ''}
              disabled={isCapturing}
            />
            <span className="input-hint">Range: -180 to 180</span>
          </div>
        </div>

        {/* Validation Status */}
        {isValidating && (
          <div className="validation-status">
            <span className="spinner" aria-hidden="true"></span>
            Validating coordinates...
          </div>
        )}

        {/* Server Validation Result */}
        {serverValidation && !isValidating && (
          <div className={`validation-result ${serverValidation.valid ? 'validation-success' : 'validation-error'}`}>
            {serverValidation.valid ? (
              <>
                <span className="validation-icon">✓</span>
                <div className="validation-content">
                  <strong>Valid Location</strong>
                  {serverValidation.within_india && (
                    <p>✓ Within Indian boundaries</p>
                  )}
                  {serverValidation.accuracy_acceptable && (
                    <p>✓ Accuracy acceptable</p>
                  )}
                </div>
              </>
            ) : (
              <>
                <span className="validation-icon">✗</span>
                <div className="validation-content">
                  <strong>Validation Failed</strong>
                  {serverValidation.errors?.map((error, index) => (
                    <p key={index}>{error.message}</p>
                  ))}
                </div>
              </>
            )}
          </div>
        )}

        {/* Validation Error */}
        {validationError && (
          <div className="field-error" role="alert">
            {validationError}
          </div>
        )}

        {/* Location Metadata */}
        {location.timestamp && (
          <div className="location-metadata">
            <p className="metadata-item">
              <span className="metadata-label">Captured:</span>
              <span className="metadata-value">
                {new Date(location.timestamp).toLocaleString()}
              </span>
            </p>
          </div>
        )}
      </div>

      {/* Action Buttons */}
      {hasLocation && (
        <div className="location-actions">
          <button
            className="confirm-location-button"
            onClick={handleConfirmLocation}
            disabled={!isValid || isValidating}
          >
            Confirm Location
          </button>

          <button
            className="clear-location-button"
            onClick={handleClearLocation}
            disabled={isCapturing || isValidating}
          >
            Clear
          </button>
        </div>
      )}
    </div>
  );
}

export default GPSLocationCapture;
