# Complete Step-by-Step Setup Guide

## Current Situation
- ✅ All backend code is complete
- ✅ All frontend code is complete
- ❌ React environment issue preventing frontend from loading
- ❌ Database not set up yet

## Phase 1: Fix React Error (10 minutes)

### Step 1: Stop the Frontend Server
If the frontend is running, press `Ctrl+C` in that terminal window.

### Step 2: Check Your Node.js Version
Open a terminal and run:
```bash
node --version
```

**You need Node.js v16 or higher.** If you have an older version:
- Download from: https://nodejs.org/
- Install the LTS version
- Restart your terminal

### Step 3: Run the Fix Script
Double-click the file `fix-react-final.bat` in your project root folder.

Wait for it to complete (it will say "Done! Now run: npm run dev").

### Step 4: Start the Frontend
Open a terminal in your project root and run:
```bash
cd ui
npm run dev
```

You should see:
```
VITE v7.3.1  ready in XXX ms

➜  Local:   http://localhost:3000/
```

### Step 5: Test the Frontend
Open your browser and go to: http://localhost:3000

**Expected Result**: You should see the login page (even though you can't log in yet because the database isn't set up).

**If you still see the React error**, tell me and we'll try a different approach.

---

## Phase 2: Set Up PostgreSQL (20 minutes)

### Step 1: Download PostgreSQL
1. Go to: https://www.postgresql.org/download/windows/
2. Click "Download the installer"
3. Download the latest version (16.x)

### Step 2: Install PostgreSQL
1. Run the installer
2. Click "Next" through the welcome screens
3. **Installation Directory**: Keep default (`C:\Program Files\PostgreSQL\16`)
4. **Select Components**: Keep all checked
5. **Data Directory**: Keep default
6. **Password**: Enter a password and WRITE IT DOWN!
   - Example: `postgres123`
   - You'll need this later!
7. **Port**: Keep default (5432)
8. **Locale**: Keep default
9. Click "Next" and wait for installation to complete

### Step 3: Add PostgreSQL to PATH
1. Press `Windows Key` and search for "Environment Variables"
2. Click "Edit the system environment variables"
3. Click "Environment Variables" button
4. Under "System variables", find and select "Path"
5. Click "Edit"
6. Click "New"
7. Add: `C:\Program Files\PostgreSQL\16\bin`
8. Click "OK" on all windows
9. **Close and reopen any terminal windows**

### Step 4: Verify PostgreSQL Installation
Open a NEW terminal and run:
```bash
psql --version
```

You should see: `psql (PostgreSQL) 16.x`

### Step 5: Create the Database
Run this command (replace `YOUR_PASSWORD` with the password you set):
```bash
psql -U postgres
```

When prompted, enter your password.

You should see: `postgres=#`

Now type:
```sql
CREATE DATABASE sugandhsetu;
```

You should see: `CREATE DATABASE`

Type:
```sql
\q
```

This exits psql.

### Step 6: Update the .env File
1. Open the `.env` file in your project root
2. Find the line that says: `DB_PASSWORD=your_password_here`
3. Change it to your actual password: `DB_PASSWORD=postgres123`
4. Save the file

---

## Phase 3: Set Up Redis (15 minutes)

### Option A: Using WSL (Recommended)

#### Step 1: Install WSL
Open PowerShell as Administrator and run:
```powershell
wsl --install
```

If it says "WSL is already installed", skip to Step 3.

#### Step 2: Restart Computer
If prompted, restart your computer.

#### Step 3: Open WSL
Press `Windows Key` and search for "Ubuntu" or "WSL".
Open it.

#### Step 4: Install Redis
In the WSL terminal, run these commands one by one:
```bash
sudo apt update
sudo apt install redis-server -y
```

#### Step 5: Start Redis
```bash
sudo service redis-server start
```

#### Step 6: Verify Redis
```bash
redis-cli ping
```

You should see: `PONG`

**Keep this WSL window open** - you'll need to start Redis each time you restart your computer.

### Option B: Windows Redis (Alternative)

#### Step 1: Download Redis
Go to: https://github.com/microsoftarchive/redis/releases
Download: `Redis-x64-3.0.504.msi`

#### Step 2: Install Redis
Run the installer and follow the prompts.

#### Step 3: Verify Redis
Open a terminal and run:
```bash
redis-cli ping
```

You should see: `PONG`

---

## Phase 4: Install Python Dependencies (5 minutes)

### Step 1: Check Python Version
```bash
python --version
```

You need Python 3.8 or higher.

### Step 2: Install Dependencies
From your project root, run:
```bash
pip install -r requirements.txt
```

Wait for all packages to install (this may take a few minutes).

---

## Phase 5: Initialize the Database (5 minutes)

Run these commands from your project root, one at a time:

### Step 1: Create Auth Tables
```bash
python core_module/auth/init_db.py
```

You should see: "Database initialized successfully"

### Step 2: Create Enhanced Features Tables
```bash
python core_module/database/migrate_enhanced_features.py
```

You should see: "Migration completed successfully"

### Step 3: Create Test Users
```bash
python create_test_users.py
```

You should see: "Test users created successfully"

---

## Phase 6: Start the Application (2 minutes)

### Step 1: Start the Backend
Open a NEW terminal in your project root and run:
```bash
python app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
```

**Leave this terminal running.**

### Step 2: Start the Frontend (if not already running)
Open ANOTHER terminal in your project root and run:
```bash
cd ui
npm run dev
```

You should see:
```
➜  Local:   http://localhost:3000/
```

**Leave this terminal running.**

---

## Phase 7: Test the Application (2 minutes)

### Step 1: Open the Application
Open your browser and go to: http://localhost:3000

### Step 2: Log In
Use these credentials:
- **Username**: `admin@sugandhsetu.com`
- **Password**: `Admin@123`

### Step 3: Test Admin Dashboard
After logging in, click "Admin" in the sidebar.

You should see the admin dashboard at: http://localhost:3000/admin

---

## Success! 🎉

You now have:
- ✅ Frontend running on http://localhost:3000
- ✅ Backend running on http://localhost:5000
- ✅ PostgreSQL database with all tables
- ✅ Redis for session management
- ✅ Test users created

---

## Daily Startup (After Initial Setup)

After the first setup, you only need to do this each time:

1. **Start Redis** (if using WSL):
   ```bash
   sudo service redis-server start
   ```

2. **Start Backend** (Terminal 1):
   ```bash
   python app.py
   ```

3. **Start Frontend** (Terminal 2):
   ```bash
   cd ui
   npm run dev
   ```

4. **Open Browser**: http://localhost:3000

---

## Troubleshooting

### Frontend Still Shows React Error
Try this:
```bash
cd ui
rmdir /s /q node_modules
del /f /q package-lock.json
npm install react@18.2.0 react-dom@18.2.0 --save-exact
npm install
npm run dev
```

### Backend Shows "Connection Refused" Error
- Check PostgreSQL is running
- Check Redis is running (WSL: `sudo service redis-server start`)
- Verify `.env` file has correct `DB_PASSWORD`

### Can't Log In
- Make sure backend is running (Terminal 1)
- Check you ran all 3 database initialization scripts
- Try creating users again: `python create_test_users.py`

### Port Already in Use
If port 3000 or 5000 is already in use:
- Find and stop the other process
- Or change the port in `ui/vite.config.js` (frontend) or `app.py` (backend)

---

## Need Help?

If you get stuck at any step, tell me:
1. Which step you're on
2. What command you ran
3. What error message you see

I'll help you fix it!
