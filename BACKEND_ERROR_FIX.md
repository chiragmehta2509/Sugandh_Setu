# Backend Internal Server Error - Quick Fix

You're getting this error because the backend can't connect to PostgreSQL or Redis.

## Quick Diagnosis

Run these commands to check what's missing:

### Check PostgreSQL
```bash
psql --version
```
- ✅ If you see version number → PostgreSQL is installed
- ❌ If "command not found" → Need to install PostgreSQL

### Check Redis
```bash
redis-cli ping
```
- ✅ If you see "PONG" → Redis is running
- ❌ If error → Need to install/start Redis

### Check Python Dependencies
```bash
pip list | grep -E "psycopg2|redis|flask"
```
- Should see: psycopg2-binary, redis, flask
- ❌ If missing → Run `pip install -r requirements.txt`

---

## Fix Based on What's Missing

### Scenario 1: PostgreSQL Not Installed

**You need to install PostgreSQL first.**

1. Download: https://www.postgresql.org/download/windows/
2. Install (set password during install)
3. Create database:
   ```bash
   psql -U postgres
   CREATE DATABASE sugandhsetu;
   \q
   ```
4. Update `.env` with your password:
   ```
   DB_PASSWORD=your_password_here
   ```

### Scenario 2: Redis Not Installed/Running

**Option A - WSL (Recommended):**
```bash
# Install WSL
wsl --install
# Restart computer
# Then in WSL:
sudo apt update
sudo apt install redis-server -y
sudo service redis-server start
redis-cli ping
```

**Option B - Windows Redis:**
1. Download: https://github.com/microsoftarchive/redis/releases
2. Install `Redis-x64-3.0.504.msi`
3. Test: `redis-cli ping`

### Scenario 3: Python Dependencies Missing

```bash
# Make sure you're in project root (not ui folder)
pip install -r requirements.txt
```

### Scenario 4: Database Not Initialized

Even if PostgreSQL is installed, tables might not exist:

```bash
# Run these in order:
python core_module/auth/init_db.py
python core_module/database/migrate_enhanced_features.py
python create_test_users.py
```

---

## Step-by-Step Fix (Most Common Issue)

Most likely you haven't installed PostgreSQL and Redis yet. Here's the order:

### 1. Install PostgreSQL (15 min)
- Download from postgresql.org
- Install with password
- Create `sugandhsetu` database
- Update `.env` file

### 2. Install Redis (10 min)
- Use WSL method (recommended)
- Or download Windows version
- Start Redis service
- Test with `redis-cli ping`

### 3. Install Python Dependencies (2 min)
```bash
pip install -r requirements.txt
```

### 4. Initialize Database (3 min)
```bash
python core_module/auth/init_db.py
python core_module/database/migrate_enhanced_features.py
python create_test_users.py
```

### 5. Restart Backend
```bash
python app.py
```

---

## How to See the Actual Error

The backend terminal should show the real error. Look for:

**Database connection error:**
```
psycopg2.OperationalError: could not connect to server
```
→ PostgreSQL not installed or not running

**Redis connection error:**
```
redis.exceptions.ConnectionError: Error connecting to Redis
```
→ Redis not installed or not running

**Module not found:**
```
ModuleNotFoundError: No module named 'psycopg2'
```
→ Run `pip install -r requirements.txt`

---

## Quick Test Commands

After each fix, test:

```bash
# Test PostgreSQL
psql -U postgres -c "SELECT 1;"

# Test Redis
redis-cli ping

# Test Python packages
python -c "import psycopg2, redis, flask; print('All packages installed')"

# Test backend
python app.py
```

---

## Still Getting Errors?

**Copy the error from your backend terminal** (where you ran `python app.py`) and share it. The error will tell us exactly what's missing.

Look for lines like:
- `psycopg2.OperationalError`
- `redis.exceptions.ConnectionError`
- `ModuleNotFoundError`
- `Configuration validation failed`

---

## Current Status Checklist

Check what you have:

- [ ] PostgreSQL installed (`psql --version`)
- [ ] PostgreSQL database created (`sugandhsetu`)
- [ ] `.env` file has correct DB_PASSWORD
- [ ] Redis installed and running (`redis-cli ping`)
- [ ] Python packages installed (`pip list | grep psycopg2`)
- [ ] Database tables initialized (ran init_db.py)
- [ ] Backend starts without errors

Once all are checked, the backend should work!
