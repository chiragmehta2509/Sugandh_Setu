import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { validators } from '../utils/validators';

function LoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [email, setEmail] = useState("");
  const [rememberMe, setRememberMe] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [validationErrors, setValidationErrors] = useState({});
  const { login, loading, error } = useAuth();
  const navigate = useNavigate();
  const usernameInputRef = useRef(null);

  // Auto-focus on username field when component mounts
  useEffect(() => {
    usernameInputRef.current?.focus();
  }, []);

  // Client-side validation
  const validateForm = () => {
    const errors = {};

    if (!username.trim()) {
      errors.username = 'Username is required';
    } else if (!validators.validateUsername(username)) {
      errors.username = 'Username must be between 1 and 100 characters';
    }

    if (!password) {
      errors.password = 'Password is required';
    } else if (!validators.validatePassword(password)) {
      errors.password = 'Password must be at least 8 characters';
    }

    setValidationErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Clear previous validation errors
    setValidationErrors({});

    // Validate form
    if (!validateForm()) {
      return;
    }

    // Attempt login
    const result = await login(username, password, rememberMe);
    if (result.success) {
      navigate('/dashboard');
    }
  };

  const handleUsernameChange = (e) => {
    setUsername(e.target.value);
    // Clear validation error when user starts typing
    if (validationErrors.username) {
      setValidationErrors((prev) => ({ ...prev, username: undefined }));
    }
  };

  const handlePasswordChange = (e) => {
    setPassword(e.target.value);
    // Clear validation error when user starts typing
    if (validationErrors.password) {
      setValidationErrors((prev) => ({ ...prev, password: undefined }));
    }
  };

  const togglePasswordVisibility = () => {
    setShowPassword(!showPassword);
  };

  // Parse error messages from backend
  const getErrorMessage = () => {
    if (!error) return null;

    // Handle specific error codes
    if (error.includes('AUTH-001') || error.includes('INVALID_CREDENTIALS')) {
      return 'Invalid username or password. Please try again.';
    }
    if (error.includes('AUTH-002') || error.includes('ACCOUNT_LOCKED')) {
      return 'Your account has been locked due to multiple failed login attempts. Please try again in 30 minutes.';
    }
    if (error.includes('AUTH-003') || error.includes('SESSION_EXPIRED')) {
      return 'Your session has expired. Please log in again.';
    }
    if (error.includes('Network') || error.includes('network')) {
      return 'Network error. Please check your connection and try again.';
    }

    // Return the original error message if no specific match
    return error;
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <div className="login-header">
          <h1 id="login-title">SugandhSetu</h1>
          <p className="subtitle">Agricultural Waste Analysis Platform</p>
        </div>

        <form onSubmit={handleSubmit} noValidate aria-labelledby="login-title">
          <div className="form-group">
            <label htmlFor="username">
              Username <span className="required" aria-label="required">*</span>
            </label>
            <input
              ref={usernameInputRef}
              id="username"
              type="text"
              value={username}
              onChange={handleUsernameChange}
              disabled={loading}
              className={validationErrors.username ? 'input-error' : ''}
              aria-invalid={!!validationErrors.username}
              aria-describedby={validationErrors.username ? 'username-error' : undefined}
              aria-required="true"
              autoComplete="username"
            />
            {validationErrors.username && (
              <span id="username-error" className="field-error" role="alert">
                {validationErrors.username}
              </span>
            )}
          </div>

          <div className="form-group">
            <label htmlFor="password">
              Password <span className="required" aria-label="required">*</span>
            </label>
            <div className="password-input-wrapper">
              <input
                id="password"
                type={showPassword ? 'text' : 'password'}
                value={password}
                onChange={handlePasswordChange}
                disabled={loading}
                className={validationErrors.password ? 'input-error' : ''}
                aria-invalid={!!validationErrors.password}
                aria-describedby={validationErrors.password ? 'password-error' : undefined}
                aria-required="true"
                autoComplete="current-password"
              />
              <button
                type="button"
                className="password-toggle"
                onClick={togglePasswordVisibility}
                disabled={loading}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
                aria-pressed={showPassword}
              >
                <span aria-hidden="true">{showPassword ? '👁️' : '👁️‍🗨️'}</span>
              </button>
            </div>
            {validationErrors.password && (
              <span id="password-error" className="field-error" role="alert">
                {validationErrors.password}
              </span>
            )}
          </div>

          <div className="form-group checkbox-group">
            <label htmlFor="rememberMe" className="checkbox-label">
              <input
                id="rememberMe"
                type="checkbox"
                checked={rememberMe}
                onChange={(e) => setRememberMe(e.target.checked)}
                disabled={loading}
                aria-describedby="remember-me-description"
              />
              <span id="remember-me-description">Remember me (extends session to 7 days)</span>
            </label>
          </div>

          {error && (
            <div className="error-message" role="alert" aria-live="assertive">
              {getErrorMessage()}
            </div>
          )}

          <button 
            type="submit" 
            className="login-button" 
            disabled={loading}
            aria-busy={loading}
            aria-live="polite"
          >
            {loading ? (
              <>
                <span className="spinner" aria-hidden="true"></span>
                <span>Logging in...</span>
              </>
            ) : (
              'Login'
            )}
          </button>
        </form>

        <div className="login-footer">
          <p className="help-text">
            Having trouble logging in? Contact your administrator.
          </p>
        </div>
      </div>
    </div>
  );
}

export default LoginPage;
