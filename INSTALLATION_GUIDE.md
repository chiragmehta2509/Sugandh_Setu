# Installation Guide - PostgreSQL and Redis Setup

## Step 1: Install PostgreSQL

### Download and Install

1. **Download PostgreSQL Installer**:
   - Visit: https://www.postgresql.org/download/windows/
   - Click "Download the installer" (by EDB)
   - Download PostgreSQL 16.x or 15.x (latest stable version)

2. **Run the Installer**:
   - Double-click the downloaded `.exe` file
   - Click "Next" through the welcome screen

3. **Installation Directory**:
   - Keep default: `C:\Program Files\PostgreSQL\16`
   - Click "Next"

4. **Select Components**:
   - ✅ PostgreSQL Server (required)
   - ✅ pgAdmin 4 (recommended - GUI tool)
   - ✅ Command Line Tools (required)
   - Click "Next"

5. **Data Directory**:
   - Keep default: `C:\Program Files\PostgreSQL\16\data`
   - Click "Next"

6. **Set Password**:
   - **IMPORTANT**: Set a password for the `postgres` superuser
   - Example: `postgres123` (remember this!)
   - Confirm the password
   - Click "Next"

7. **Port**:
   - Keep default: `5432`
   - Click "Next"

8. **Locale**:
   - Keep default locale
   - Click "Next"

9. **Complete Installation**:
   - Click "Next" to start installation
   - Wait for installation to complete (2-5 minutes)
   - Uncheck "Launch Stack Builder" (not needed)
   - Click "Finish"

### Verify PostgreSQL Installation

Open Command Prompt or PowerShell and run:

```bash
psql --version
```

Expected output: `psql (PostgreSQL) 16.x`

If you get "command not found", add PostgreSQL to PATH:
1. Search "Environment Variables" in Windows
2. Edit "Path" variable
3. Add: `C:\Program Files\PostgreSQL\16\bin`
4. Restart terminal

## Step 2: Create Database

### Option A: Using Command Line

```bash
# Connect to PostgreSQL
psql -U postgres

# Enter your password when prompted

# Create database
CREATE DATABASE sugandhsetu;

# Verify database was created
\l

# Exit
\q
```

### Option B: Using pgAdmin (GUI)

1. Open pgAdmin 4 from Start Menu
2. Enter master password (if prompted)
3. Expand "Servers" → "PostgreSQL 16"
4. Enter your postgres password
5. Right-click "Databases" → "Create" → "Database"
6. Database name: `sugandhsetu`
7. Click "Save"

## Step 3: Update .env File

Open the `.env` file in your project root and update:

```env
DB_PASSWORD=your_postgres_password_here
```

Replace `your_postgres_password_here` with the password you set during installation.

## Step 4: Install Redis

### Option A: Using WSL (Recommended)

1. **Install WSL** (if not already installed):
   ```bash
   wsl --install
   ```
   - Restart your computer if prompted

2. **Open WSL Terminal**:
   - Search "Ubuntu" or "WSL" in Start Menu
   - Or run `wsl` in PowerShell

3. **Install Redis in WSL**:
   ```bash
   sudo apt update
   sudo apt install redis-server -y
   ```

4. **Start Redis**:
   ```bash
   sudo service redis-server start
   ```

5. **Verify Redis is running**:
   ```bash
   redis-cli ping
   ```
   Expected output: `PONG`

6. **Make Redis start automatically**:
   ```bash
   echo "sudo service redis-server start" >> ~/.bashrc
   ```

### Option B: Redis for Windows (Alternative)

1. **Download Redis**:
   - Visit: https://github.com/microsoftarchive/redis/releases
   - Download: `Redis-x64-3.0.504.msi`

2. **Install**:
   - Run the installer
   - Keep default settings
   - Check "Add to PATH"
   - Complete installation

3. **Start Redis**:
   - Redis should start automatically as a Windows service
   - Or run: `redis-server`

4. **Verify**:
   ```bash
   redis-cli ping
   ```
   Expected output: `PONG`

## Step 5: Initialize Database Schema

Run these commands from your project root:

```bash
# Initialize authentication tables
python core_module/auth/init_db.py

# Initialize enhanced features tables
python core_module/database/migrate_enhanced_features.py

# Create test users (including admin)
python create_test_users.py
```

Expected output for each:
- ✅ "Database initialized successfully"
- ✅ "Migration completed successfully"
- ✅ "Test users created successfully"

## Step 6: Start the Application

### Terminal 1 - Backend

```bash
python app.py
```

Expected output:
```
 * Serving Flask app 'core_module.api'
 * Debug mode: on
 * Running on http://0.0.0.0:5000
```

### Terminal 2 - Frontend

```bash
cd ui
npm start
```

Expected output:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

## Step 7: Test the Application

1. **Open browser**: http://localhost:5173

2. **Login with test admin user**:
   - Check `create_test_users.py` for credentials
   - Default admin: `admin@sugandhsetu.com` / `Admin@123`

3. **Access admin dashboard**: http://localhost:5173/admin

## Troubleshooting

### PostgreSQL Issues

**"psql: command not found"**
- Add PostgreSQL to PATH (see Step 1)
- Restart terminal

**"password authentication failed"**
- Check password in `.env` matches PostgreSQL password
- Try resetting postgres password:
  ```bash
  psql -U postgres
  ALTER USER postgres PASSWORD 'newpassword';
  ```

**"could not connect to server"**
- Ensure PostgreSQL service is running
- Windows Services → PostgreSQL → Start

### Redis Issues

**"redis-cli: command not found"**
- If using WSL: `sudo apt install redis-tools`
- If using Windows: Add Redis to PATH

**"Could not connect to Redis"**
- WSL: `sudo service redis-server start`
- Windows: Start Redis service

**"Connection refused"**
- Check Redis is running: `redis-cli ping`
- Check port 6379 is not blocked

### Database Initialization Issues

**"relation already exists"**
- Database tables already created (this is OK)
- Or drop and recreate: `DROP DATABASE sugandhsetu; CREATE DATABASE sugandhsetu;`

**"module not found"**
- Install Python dependencies: `pip install -r requirements.txt`

### Backend Startup Issues

**"ModuleNotFoundError"**
```bash
pip install -r requirements.txt
```

**"Configuration validation failed"**
- Check `.env` file exists
- Verify all required variables are set

## Next Steps

Once everything is running:

1. ✅ Backend: http://localhost:5000
2. ✅ Frontend: http://localhost:5173
3. ✅ Login page: http://localhost:5173/login
4. ✅ Admin dashboard: http://localhost:5173/admin

See `ADMIN_ACCESS_GUIDE.md` for detailed admin features documentation.

## Quick Reference

### Start Services

```bash
# PostgreSQL (usually auto-starts)
# Check: Services → PostgreSQL

# Redis (WSL)
sudo service redis-server start

# Backend
python app.py

# Frontend
cd ui
npm start
```

### Stop Services

```bash
# Backend: Ctrl+C in terminal
# Frontend: Ctrl+C in terminal

# Redis (WSL)
sudo service redis-server stop
```

### Check Status

```bash
# PostgreSQL
psql -U postgres -c "SELECT version();"

# Redis
redis-cli ping

# Backend
curl http://localhost:5000/health

# Frontend
curl http://localhost:5173
```
