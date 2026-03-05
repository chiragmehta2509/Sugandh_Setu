# Setup Checklist - Follow These Steps

## ✅ Pre-Setup (Already Done)
- [x] `.env` file created
- [x] `requirements.txt` exists
- [x] Frontend dependencies installed (`npm install` in ui folder)

## 📋 Step-by-Step Setup

### Step 1: Install PostgreSQL (15-20 minutes)

- [ ] Download PostgreSQL from https://www.postgresql.org/download/windows/
- [ ] Run installer
- [ ] Set postgres password (write it down!): `_______________`
- [ ] Complete installation
- [ ] Verify: Run `psql --version` in terminal
- [ ] If command not found, add to PATH: `C:\Program Files\PostgreSQL\16\bin`

### Step 2: Create Database (2 minutes)

Choose one method:

**Method A - Command Line:**
```bash
psql -U postgres
# Enter password
CREATE DATABASE sugandhsetu;
\q
```

**Method B - pgAdmin GUI:**
- [ ] Open pgAdmin 4
- [ ] Right-click Databases → Create → Database
- [ ] Name: `sugandhsetu`
- [ ] Save

### Step 3: Update .env File (1 minute)

- [ ] Open `.env` file in project root
- [ ] Find line: `DB_PASSWORD=`
- [ ] Update to: `DB_PASSWORD=your_postgres_password`
- [ ] Save file

### Step 4: Install Redis (10 minutes)

**Recommended: WSL Method**

- [ ] Open PowerShell as Administrator
- [ ] Run: `wsl --install`
- [ ] Restart computer if prompted
- [ ] Open WSL/Ubuntu terminal
- [ ] Run: `sudo apt update`
- [ ] Run: `sudo apt install redis-server -y`
- [ ] Run: `sudo service redis-server start`
- [ ] Verify: `redis-cli ping` (should return PONG)

**Alternative: Windows Redis**
- [ ] Download from https://github.com/microsoftarchive/redis/releases
- [ ] Install Redis-x64-3.0.504.msi
- [ ] Verify: `redis-cli ping`

### Step 5: Install Python Dependencies (2 minutes)

```bash
# From project root (not ui folder!)
pip install -r requirements.txt
```

- [ ] Run command above
- [ ] Wait for installation to complete
- [ ] No errors should appear

### Step 6: Initialize Database (3 minutes)

Run these commands from project root:

```bash
# 1. Initialize auth tables
python core_module/auth/init_db.py

# 2. Initialize enhanced features
python core_module/database/migrate_enhanced_features.py

# 3. Create test users
python create_test_users.py
```

- [ ] Run command 1 - should see "Database initialized successfully"
- [ ] Run command 2 - should see "Migration completed successfully"
- [ ] Run command 3 - should see "Test users created successfully"

### Step 7: Start Backend (1 minute)

**Open Terminal 1:**
```bash
# Make sure you're in project root
python app.py
```

- [ ] Backend starts without errors
- [ ] See: "Running on http://0.0.0.0:5000"
- [ ] Leave this terminal running

### Step 8: Start Frontend (1 minute)

**Open Terminal 2:**
```bash
cd ui
npm start
```

- [ ] Frontend starts without errors
- [ ] See: "Local: http://localhost:5173/"
- [ ] Leave this terminal running

### Step 9: Test Application (2 minutes)

- [ ] Open browser: http://localhost:5173
- [ ] Login page loads
- [ ] Login with: `admin@sugandhsetu.com` / `Admin@123`
- [ ] Dashboard loads successfully
- [ ] Click "Admin" link in sidebar
- [ ] Admin dashboard loads: http://localhost:5173/admin

## 🎉 Success Criteria

You're done when:
- ✅ Backend running on http://localhost:5000
- ✅ Frontend running on http://localhost:5173
- ✅ Can login successfully
- ✅ Can access admin dashboard
- ✅ No errors in browser console
- ✅ No errors in backend terminal

## 🚨 Common Issues

### Issue: "psql: command not found"
**Solution**: Add PostgreSQL to PATH
1. Search "Environment Variables" in Windows
2. Edit "Path" variable
3. Add: `C:\Program Files\PostgreSQL\16\bin`
4. Restart terminal

### Issue: "password authentication failed"
**Solution**: Check `.env` file
- Ensure `DB_PASSWORD` matches your PostgreSQL password

### Issue: "Could not connect to Redis"
**Solution**: Start Redis
- WSL: `sudo service redis-server start`
- Windows: Check Redis service is running

### Issue: "ModuleNotFoundError"
**Solution**: Install Python dependencies
```bash
pip install -r requirements.txt
```

### Issue: Backend shows errors on startup
**Solution**: Check the error message
- Database connection error → Check PostgreSQL is running
- Redis connection error → Check Redis is running
- Module not found → Run `pip install -r requirements.txt`

## 📝 Notes

- Keep both terminals (backend + frontend) running
- PostgreSQL usually auto-starts on Windows
- Redis (WSL) needs manual start: `sudo service redis-server start`
- Admin credentials are in `create_test_users.py`

## 🔗 Next Steps

After successful setup:
1. Read `ADMIN_ACCESS_GUIDE.md` for admin features
2. Test all admin pages
3. Create your own admin user if needed

## ⏱️ Total Time Estimate

- First-time setup: 30-40 minutes
- Subsequent starts: 2 minutes (just start backend + frontend)

---

**Current Step**: Start with Step 1 (Install PostgreSQL)

**Need Help?** Check `INSTALLATION_GUIDE.md` for detailed instructions.
