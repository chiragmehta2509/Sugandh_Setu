# Configuration Management

The SugandhSetu Core Module uses environment-based configuration management to support different deployment environments while maintaining security and flexibility.

## Overview

Configuration is managed through the `config.py` module, which provides:

- **Environment-specific configurations**: Development, Staging, Production, and Testing
- **Environment variable support**: All sensitive values loaded from environment
- **Validation**: Automatic validation of configuration values
- **Secure defaults**: Production-ready security settings

## Configuration Environments

### Development

Optimized for local development with:
- Debug mode enabled
- Smaller connection pools (10-50 connections)
- Relaxed CORS settings
- Verbose logging (DEBUG level, text format)
- Lower security requirements

```python
from config import get_config

config = get_config('development')
```

### Staging

Pre-production environment with:
- Debug mode disabled
- Moderate connection pools (50-200 connections)
- Secure cookies enabled
- TLS enabled
- Structured logging (INFO level, JSON format)
- Production-like security

```python
config = get_config('staging')
```

### Production

Production environment with:
- Debug mode disabled
- Full connection pools (100-500 connections)
- Secure cookies required
- TLS required
- Strict CORS settings
- Structured logging (WARNING level, JSON format)
- Maximum security (bcrypt work factor 13)

```python
config = get_config('production')
```

### Testing

Test environment with:
- Debug mode enabled
- Minimal connection pools (5-20 connections)
- Isolated test database
- Fast bcrypt (work factor 10)
- Relaxed rate limits
- Short session TTL (1 hour)

```python
config = get_config('testing')
```

## Environment Variables

### Required for Production

These environment variables MUST be set in production:

```bash
# Security keys (generate with: python -c "import secrets; print(secrets.token_hex(32))")
SECRET_KEY=your-secret-key-here
ENCRYPTION_KEY=your-encryption-key-here

# CORS origins (comma-separated)
CORS_ORIGINS=https://yourdomain.com,https://app.yourdomain.com
```

### Database Configuration

```bash
# Individual settings
DB_HOST=localhost
DB_PORT=5432
DB_NAME=sugandhsetu
DB_USER=postgres
DB_PASSWORD=your-password

# Or use DATABASE_URL
DATABASE_URL=postgresql://user:password@host:port/database
```

### Redis Configuration

```bash
# Individual settings
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=your-password

# Or use REDIS_URL
REDIS_URL=redis://:password@host:port/db
```

### Connection Pool Settings

```bash
DB_MIN_CONNECTIONS=100
DB_MAX_CONNECTIONS=500
DB_CONNECTION_TIMEOUT_MS=50
DB_QUERY_TIMEOUT_MS=50
```

### Security Settings

```bash
BCRYPT_WORK_FACTOR=12
SESSION_TTL_HOURS=24
SESSION_COOKIE_SECURE=True
```

### Rate Limiting

```bash
RATE_LIMIT_AUTH_ATTEMPTS=5
RATE_LIMIT_AUTH_WINDOW_MIN=15
RATE_LIMIT_API_REQUESTS=1000
RATE_LIMIT_API_WINDOW_HOURS=1
```

## Usage

### Basic Usage

```python
from config import get_config

# Get config for current environment (reads from FLASK_ENV or APP_ENV)
config = get_config()

# Get config for specific environment
config = get_config('production')

# Access configuration values
print(config.DB_HOST)
print(config.REDIS_PORT)
print(config.SESSION_TTL_HOURS)
```

### Database URL

```python
# Get database connection URL
db_url = config.get_database_url()
# Returns: postgresql://user:password@host:port/database
```

### Redis URL

```python
# Get Redis connection URL
redis_url = config.get_redis_url()
# Returns: redis://:password@host:port/db
```

### Configuration Validation

```python
# Validate configuration
errors = config.validate()
if errors:
    for error in errors:
        print(f"Configuration error: {error}")
```

The `get_config()` function automatically validates configuration and raises `ValueError` if validation fails.

## Configuration Validation Rules

The configuration system validates:

1. **Encryption key**: Required in production (not debug/testing)
2. **Secret key**: Must not be default value in production
3. **Connection pool**: MIN_CONNECTIONS must not exceed MAX_CONNECTIONS
4. **Connection pool**: MIN_CONNECTIONS must be at least 1
5. **Bcrypt work factor**: Must be between 10 and 31
6. **Session TTL**: Must be at least 1 hour
7. **Login attempts**: Must be at least 1

## Security Best Practices

### 1. Generate Strong Keys

```bash
# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_hex(32))"

# Generate ENCRYPTION_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 2. Use Environment Variables

Never hardcode sensitive values in code. Always use environment variables:

```bash
# Create .env file (never commit to git!)
cp .env.example .env
# Edit .env with your values
```

### 3. Adjust Bcrypt Work Factor

- Development: 10-11 (faster)
- Production: 12-13 (more secure)
- Never use less than 10

### 4. Configure TLS

In production, always enable TLS:

```bash
TLS_ENABLED=True
TLS_CERT_FILE=/path/to/cert.pem
TLS_KEY_FILE=/path/to/key.pem
```

### 5. Restrict CORS Origins

In production, specify exact origins:

```bash
# Bad (allows all origins)
CORS_ORIGINS=*

# Good (specific origins)
CORS_ORIGINS=https://yourdomain.com,https://app.yourdomain.com
```

## Connection Pool Sizing

Choose pool sizes based on expected load:

| Environment | Min | Max | Use Case |
|-------------|-----|-----|----------|
| Development | 10  | 50  | Local development |
| Testing     | 5   | 20  | Running tests |
| Staging     | 50  | 200 | Pre-production testing |
| Production  | 100 | 500 | 10,000+ concurrent users |

## Logging Configuration

### Log Levels

- **DEBUG**: Detailed information for debugging
- **INFO**: General informational messages
- **WARNING**: Warning messages (production default)
- **ERROR**: Error messages
- **CRITICAL**: Critical errors

### Log Formats

- **text**: Human-readable format (development)
- **json**: Structured JSON format (production)

```bash
LOG_LEVEL=INFO
LOG_FORMAT=json
LOG_FILE=/var/log/sugandhsetu/app.log
```

## Troubleshooting

### Configuration Validation Failed

If you see "Configuration validation failed", check:

1. All required environment variables are set
2. SECRET_KEY is not the default value in production
3. ENCRYPTION_KEY is set in production
4. Connection pool settings are valid (MIN <= MAX)
5. Bcrypt work factor is between 10 and 31

### Environment Not Loading

If configuration doesn't match expected environment:

1. Check FLASK_ENV or APP_ENV environment variable
2. Verify environment variable is set before importing config
3. Use explicit environment: `get_config('production')`

### Database Connection Issues

If database connections fail:

1. Verify DATABASE_URL or individual DB_* settings
2. Check database is running and accessible
3. Verify credentials are correct
4. Check connection pool settings

## Examples

### Docker Compose

```yaml
version: '3.8'
services:
  app:
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=${SECRET_KEY}
      - ENCRYPTION_KEY=${ENCRYPTION_KEY}
      - DATABASE_URL=postgresql://user:pass@db:5432/sugandhsetu
      - REDIS_URL=redis://redis:6379/0
```

### Kubernetes ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  FLASK_ENV: "production"
  DB_HOST: "postgres-service"
  DB_PORT: "5432"
  REDIS_HOST: "redis-service"
  REDIS_PORT: "6379"
```

### Kubernetes Secret

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: app-secrets
type: Opaque
stringData:
  SECRET_KEY: "your-secret-key"
  ENCRYPTION_KEY: "your-encryption-key"
  DB_PASSWORD: "your-db-password"
```

## See Also

- `.env.example` - Example environment variable file
- `config.py` - Configuration implementation
- `tests/test_config.py` - Configuration tests
