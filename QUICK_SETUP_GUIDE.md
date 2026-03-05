# Quick Setup Guide - SugandhSetu

## Current Issue
The backend is showing "Internal server error" because PostgreSQL and Redis are not installed/configured.

## Option 1: Install PostgreSQL and Redis (Recommended)

### Install PostgreSQL on Windows

1. **Download PostgreSQL**:
   - Visit: https://www.postgresql.org/download/windows/
   - Download the installer (version 14 or higher)
   - Run the installer

2. **During Installation**:
   - Set password for postgres user (remember this!)
   - Default port: 5432 (keep default)
   - Install pgAdmin (optional but helpful)

3. **Create Database**:
   ```bash
   # Open Command Prompt or PowerShell
   psql -U postgres
   # Enter your postgres password
   
   # Create database
   CREATE DATABASE sugandhsetu;
   \q
   ```

4. **Update .env file**:
   ```
   DB_PASSWORD=your_postgres_password
   ```

### Install Redis on Windows

1. **Using WSL (Windows Subsystem for Linux)**:
   ```bash
   # Install WSL if not already installed
   wsl --install
   
   # In WSL terminal
   sudo apt update
   sudo apt install redis-server
   sudo service redis-server start
   ```

2. **Or use Redis for Windows**:
   - Download from: https://github.com/microsoftarchive/redis/releases
   - Install and start Redis service

### Initialize Database

```bash
# From project root
python core_module/auth/init_db.py
python core_module/database/migrate_enhanced_features.py
python create_test_users.py
```

### Start Application

**Terminal 1 - Backend**:
```bash
python app.py
```

**Terminal 2 - Frontend**:
```bash
cd ui
npm start
```

## Option 2: Use SQLite (Quick Development Alternative)

If you want to quickly test without PostgreSQL/Redis, we can modify the app to use SQLite and in-memory session storage.

### Steps:

1. I can create a simplified `app_dev.py` that uses:
   - SQLite instead of PostgreSQL
   - In-memory dictionary instead of Redis
   - Simplified configuration

2. You would run:
   ```bash
   python app_dev.py
   ```

Would you like me to create Option 2 (SQLite version) for quick testing?

## Option 3: Use Docker (Easiest)

If you have Docker installed:

```bash
# Start PostgreSQL and Redis
docker-compose up -d

# Initialize database
python core_module/auth/init_db.py
python core_module/database/migrate_enhanced_features.py
python create_test_users.py

# Start backend
python app.py

# Start frontend (in another terminal)
cd ui
npm start
```

## Troubleshooting

### Check if PostgreSQL is running:
```bash
psql -U postgres -c "SELECT version();"
```

### Check if Redis is running:
```bash
redis-cli ping
# Should return: PONG
```

### View backend error logs:
When you run `python app.py`, check the terminal output for specific error messages.

## Next Steps

After setup:
1. Backend will run on: http://localhost:5000
2. Frontend will run on: http://localhost:5173
3. Login at: http://localhost:5173/login
4. Admin dashboard: http://localhost:5173/admin

## Which Option?

- **Option 1**: Full production-like setup (takes 15-30 minutes)
- **Option 2**: Quick SQLite version (ready in 2 minutes)
- **Option 3**: Docker (if you have Docker installed)

Let me know which option you prefer!
