# Quick Backend Setup

## Current Status
- ✅ Frontend running on http://localhost:3000
- ❌ Backend not running (causing "Internal server error")
- ❌ PostgreSQL not installed
- ❌ Redis not installed

## Option 1: Quick Mock Backend (5 minutes)
**Skip database setup and use a mock backend for testing:**

1. **Start mock backend:**
   ```bash
   python app_mock.py
   ```

2. **Test login with any credentials:**
   - Username: `admin@sugandhsetu.com`
   - Password: `Admin@123`

## Option 2: Full Setup (30 minutes)
**Complete database setup for full functionality:**

### Step 1: Install PostgreSQL
1. Download: https://www.postgresql.org/download/windows/
2. Install with password: `postgres123`
3. Add to PATH: `C:\Program Files\PostgreSQL\16\bin`

### Step 2: Install Redis (WSL)
```powershell
wsl --install
# After restart:
sudo apt update
sudo apt install redis-server
sudo service redis-server start
```

### Step 3: Setup Database
```bash
# Install Python dependencies
pip install -r requirements.txt

# Create database
psql -U postgres
CREATE DATABASE sugandhsetu;
\q

# Initialize tables
python core_module/auth/init_db.py
python core_module/database/migrate_enhanced_features.py
python create_test_users.py

# Start backend
python app.py
```

## Recommendation
**Try Option 1 first** to test the frontend, then do Option 2 for full functionality.