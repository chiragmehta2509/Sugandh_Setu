import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import GPSLocationCapture from '../GPSLocationCapture';
import { validationService } from '../../services/validationService';

// Mock the validation service
vi.mock('../../services/validationService', () => ({
  validationService: {
    validateGPS: vi.fn(),
  },
}));

describe('GPSLocationCapture', () => {
  let mockGeolocation;
  let mockPermissions;

  beforeEach(() => {
    // Mock geolocation API
    mockGeolocation = {
      getCurrentPosition: vi.fn(),
    };
    global.navigator.geolocation = mockGeolocation;

    // Mock permissions API
    mockPermissions = {
      query: vi.fn().mockResolvedValue({
        state: 'prompt',
        addEventListener: vi.fn(),
      }),
    };
    global.navigator.permissions = mockPermissions;

    // Reset validation service mock
    validationService.validateGPS.mockReset();
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('renders GPS location capture component', () => {
    render(<GPSLocationCapture />);
    
    expect(screen.getByText('Use Current Location')).toBeInTheDocument();
    expect(screen.getByLabelText('Latitude')).toBeInTheDocument();
    expect(screen.getByLabelText('Longitude')).toBeInTheDocument();
  });

  it('displays map placeholder initially', () => {
    render(<GPSLocationCapture />);
    
    expect(screen.getByText('Map View')).toBeInTheDocument();
    expect(screen.getByText('Location will be displayed here')).toBeInTheDocument();
  });

  it('captures current location when button is clicked', async () => {
    const mockPosition = {
      coords: {
        latitude: 28.6139,
        longitude: 77.2090,
        accuracy: 15,
      },
      timestamp: Date.now(),
    };

    mockGeolocation.getCurrentPosition.mockImplementation((success) => {
      success(mockPosition);
    });

    validationService.validateGPS.mockResolvedValue({
      valid: true,
      within_india: true,
      accuracy_acceptable: true,
    });

    render(<GPSLocationCapture />);
    
    const captureButton = screen.getByText('Use Current Location');
    fireEvent.click(captureButton);

    await waitFor(() => {
      expect(mockGeolocation.getCurrentPosition).toHaveBeenCalled();
    });

    await waitFor(() => {
      expect(screen.getByDisplayValue('28.6139')).toBeInTheDocument();
      expect(screen.getByDisplayValue('77.209')).toBeInTheDocument();
    });
  });

  it('handles geolocation permission denied', async () => {
    const mockError = {
      code: 1, // PERMISSION_DENIED
      message: 'User denied geolocation',
    };

    mockGeolocation.getCurrentPosition.mockImplementation((success, error) => {
      error(mockError);
    });

    render(<GPSLocationCapture />);
    
    const captureButton = screen.getByText('Use Current Location');
    fireEvent.click(captureButton);

    await waitFor(() => {
      expect(screen.getByText(/Location permission denied/i)).toBeInTheDocument();
    });
  });

  it('validates manual coordinate input', async () => {
    render(<GPSLocationCapture />);
    
    const latInput = screen.getByLabelText('Latitude');
    const lonInput = screen.getByLabelText('Longitude');

    fireEvent.change(latInput, { target: { value: '28.6139' } });
    fireEvent.change(lonInput, { target: { value: '77.2090' } });

    await waitFor(() => {
      expect(latInput.value).toBe('28.6139');
      expect(lonInput.value).toBe('77.2090');
    });
  });

  it('shows validation error for invalid coordinates', async () => {
    render(<GPSLocationCapture />);
    
    const latInput = screen.getByLabelText('Latitude');
    const lonInput = screen.getByLabelText('Longitude');

    // Enter coordinates outside India
    fireEvent.change(latInput, { target: { value: '51.5074' } }); // London
    fireEvent.change(lonInput, { target: { value: '-0.1278' } });

    await waitFor(() => {
      expect(screen.getByText(/Coordinates must be within Indian boundaries/i)).toBeInTheDocument();
    });
  });

  it('shows validation error for out-of-range latitude', async () => {
    render(<GPSLocationCapture />);
    
    const latInput = screen.getByLabelText('Latitude');
    const lonInput = screen.getByLabelText('Longitude');

    fireEvent.change(latInput, { target: { value: '100' } }); // Invalid
    fireEvent.change(lonInput, { target: { value: '77.2090' } });

    await waitFor(() => {
      expect(screen.getByText(/Invalid latitude/i)).toBeInTheDocument();
    });
  });

  it('shows validation error for out-of-range longitude', async () => {
    render(<GPSLocationCapture />);
    
    const latInput = screen.getByLabelText('Latitude');
    const lonInput = screen.getByLabelText('Longitude');

    fireEvent.change(latInput, { target: { value: '28.6139' } });
    fireEvent.change(lonInput, { target: { value: '200' } }); // Invalid

    await waitFor(() => {
      expect(screen.getByText(/Invalid longitude/i)).toBeInTheDocument();
    });
  });

  it('calls server validation when coordinates are entered', async () => {
    validationService.validateGPS.mockResolvedValue({
      valid: true,
      within_india: true,
      accuracy_acceptable: true,
    });

    const mockPosition = {
      coords: {
        latitude: 28.6139,
        longitude: 77.2090,
        accuracy: 15,
      },
      timestamp: Date.now(),
    };

    mockGeolocation.getCurrentPosition.mockImplementation((success) => {
      success(mockPosition);
    });

    render(<GPSLocationCapture />);
    
    const captureButton = screen.getByText('Use Current Location');
    fireEvent.click(captureButton);

    await waitFor(() => {
      expect(validationService.validateGPS).toHaveBeenCalledWith(
        28.6139,
        77.2090,
        15,
        expect.any(String)
      );
    });
  });

  it('displays accuracy indicator when location is captured', async () => {
    const mockPosition = {
      coords: {
        latitude: 28.6139,
        longitude: 77.2090,
        accuracy: 15,
      },
      timestamp: Date.now(),
    };

    mockGeolocation.getCurrentPosition.mockImplementation((success) => {
      success(mockPosition);
    });

    validationService.validateGPS.mockResolvedValue({
      valid: true,
      within_india: true,
      accuracy_acceptable: true,
    });

    render(<GPSLocationCapture />);
    
    const captureButton = screen.getByText('Use Current Location');
    fireEvent.click(captureButton);

    await waitFor(() => {
      expect(screen.getByText(/Accuracy: ±15m/i)).toBeInTheDocument();
    });
  });

  it('shows warning for poor accuracy', async () => {
    const mockPosition = {
      coords: {
        latitude: 28.6139,
        longitude: 77.2090,
        accuracy: 150, // Poor accuracy
      },
      timestamp: Date.now(),
    };

    mockGeolocation.getCurrentPosition.mockImplementation((success) => {
      success(mockPosition);
    });

    validationService.validateGPS.mockResolvedValue({
      valid: true,
      within_india: true,
      accuracy_acceptable: false,
    });

    render(<GPSLocationCapture />);
    
    const captureButton = screen.getByText('Use Current Location');
    fireEvent.click(captureButton);

    await waitFor(() => {
      expect(screen.getByText(/Accuracy: ±150m/i)).toBeInTheDocument();
      expect(screen.getByText(/Required: ≤100m/i)).toBeInTheDocument();
    });
  });

  it('calls onLocationCapture callback when location is confirmed', async () => {
    const mockCallback = vi.fn();
    const mockPosition = {
      coords: {
        latitude: 28.6139,
        longitude: 77.2090,
        accuracy: 15,
      },
      timestamp: Date.now(),
    };

    mockGeolocation.getCurrentPosition.mockImplementation((success) => {
      success(mockPosition);
    });

    validationService.validateGPS.mockResolvedValue({
      valid: true,
      within_india: true,
      accuracy_acceptable: true,
    });

    render(<GPSLocationCapture onLocationCapture={mockCallback} />);
    
    const captureButton = screen.getByText('Use Current Location');
    fireEvent.click(captureButton);

    await waitFor(() => {
      expect(screen.getByText('Confirm Location')).toBeInTheDocument();
    });

    const confirmButton = screen.getByText('Confirm Location');
    fireEvent.click(confirmButton);

    expect(mockCallback).toHaveBeenCalledWith({
      latitude: 28.6139,
      longitude: 77.2090,
      accuracy: 15,
      timestamp: expect.any(String),
    });
  });

  it('clears location when clear button is clicked', async () => {
    const mockPosition = {
      coords: {
        latitude: 28.6139,
        longitude: 77.2090,
        accuracy: 15,
      },
      timestamp: Date.now(),
    };

    mockGeolocation.getCurrentPosition.mockImplementation((success) => {
      success(mockPosition);
    });

    validationService.validateGPS.mockResolvedValue({
      valid: true,
      within_india: true,
      accuracy_acceptable: true,
    });

    render(<GPSLocationCapture />);
    
    const captureButton = screen.getByText('Use Current Location');
    fireEvent.click(captureButton);

    await waitFor(() => {
      expect(screen.getByText('Clear')).toBeInTheDocument();
    });

    const clearButton = screen.getByText('Clear');
    fireEvent.click(clearButton);

    await waitFor(() => {
      const latInput = screen.getByLabelText('Latitude');
      const lonInput = screen.getByLabelText('Longitude');
      expect(latInput.value).toBe('');
      expect(lonInput.value).toBe('');
    });
  });

  it('displays permission denied notice when permission is denied', async () => {
    mockPermissions.query.mockResolvedValue({
      state: 'denied',
      addEventListener: vi.fn(),
    });

    render(<GPSLocationCapture />);

    await waitFor(() => {
      expect(screen.getByText('Location Access Denied')).toBeInTheDocument();
    });
  });

  it('disables capture button when permission is denied', async () => {
    mockPermissions.query.mockResolvedValue({
      state: 'denied',
      addEventListener: vi.fn(),
    });

    render(<GPSLocationCapture />);

    await waitFor(() => {
      const captureButton = screen.getByText('Use Current Location');
      expect(captureButton).toBeDisabled();
    });
  });

  it('validates India boundaries correctly', async () => {
    render(<GPSLocationCapture />);
    
    const latInput = screen.getByLabelText('Latitude');
    const lonInput = screen.getByLabelText('Longitude');

    // Valid India coordinates
    fireEvent.change(latInput, { target: { value: '28.6139' } });
    fireEvent.change(lonInput, { target: { value: '77.2090' } });

    await waitFor(() => {
      // Should not show boundary error
      expect(screen.queryByText(/Coordinates must be within Indian boundaries/i)).not.toBeInTheDocument();
    });
  });

  it('prevents confirmation with poor accuracy', async () => {
    const mockCallback = vi.fn();
    const mockPosition = {
      coords: {
        latitude: 28.6139,
        longitude: 77.2090,
        accuracy: 150, // Poor accuracy
      },
      timestamp: Date.now(),
    };

    mockGeolocation.getCurrentPosition.mockImplementation((success) => {
      success(mockPosition);
    });

    validationService.validateGPS.mockResolvedValue({
      valid: true,
      within_india: true,
      accuracy_acceptable: false,
    });

    render(<GPSLocationCapture onLocationCapture={mockCallback} />);
    
    const captureButton = screen.getByText('Use Current Location');
    fireEvent.click(captureButton);

    await waitFor(() => {
      expect(screen.getByText('Confirm Location')).toBeInTheDocument();
    });

    const confirmButton = screen.getByText('Confirm Location');
    fireEvent.click(confirmButton);

    await waitFor(() => {
      expect(screen.getByText(/Location accuracy is 150m. Required: ≤100m/i)).toBeInTheDocument();
    });

    expect(mockCallback).not.toHaveBeenCalled();
  });
});
