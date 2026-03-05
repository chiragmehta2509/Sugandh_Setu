# Quick Start Guide - SugandhSetu UI

## Prerequisites
- Node.js 18+ installed
- Python 3.8+ installed
- Git Bash or PowerShell

## Step-by-Step Setup

### 1. Start the Backend (Terminal 1)

```bash
# Install Python dependencies (first time only)
pip install -r requirements.txt

# Start the mock backend
python app_mock.py
```

You should see:
```
============================================================
Mock API Server Starting
============================================================

Test Credentials:
  Username: farmer1 / admin1 / stakeholder1
  Password: password123
```

**Keep this terminal open!** The backend must stay running.

### 2. Start the Frontend (Terminal 2)

Open a NEW terminal window:

```bash
# Navigate to UI directory
cd ui

# Install dependencies (first time only)
npm install

# Start the development server
npm run dev
```

You should see:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

### 3. Open the Application

Open your browser and go to:
```
http://localhost:3000
```

### 4. Login

Use these test credentials:

**Farmer Account:**
- Username: `farmer1`
- Password: `password123`

**Admin Account:**
- Username: `admin1`
- Password: `password123`

**Stakeholder Account:**
- Username: `stakeholder1`
- Password: `password123`

## Troubleshooting

### "Network error" when logging in

**Problem:** Frontend can't connect to backend

**Solution:**
1. Check Terminal 1 - is the backend still running?
2. If not, run: `python app_mock.py`
3. Make sure you see "Running on http://0.0.0.0:5000"

### "npm is not recognized"

**Problem:** Node.js not installed

**Solution:**
1. Download Node.js from: https://nodejs.org/
2. Install Node.js 18 LTS or 20 LTS
3. Restart your terminal
4. Verify: `node --version` and `npm --version`

### Port 5000 already in use

**Problem:** Another app is using port 5000

**Solution:**
1. Stop the other app
2. Or change the port:
   - In `app_mock.py`: Change `port=5000` to `port=5001`
   - In `ui/.env.development`: Change URL to `http://localhost:5001/api/v1`
   - Restart both backend and frontend

### "An error occurred during authentication"

**Problem:** Backend error or connection issue

**Solution:**
1. Open browser Developer Tools (F12)
2. Go to Console tab
3. Look for error messages (they'll be red)
4. Check what the error says:
   - "ERR_NETWORK" → Backend not running
   - "CORS error" → Backend CORS issue (shouldn't happen with app_mock.py)
   - Other errors → Share the error message

### Still having issues?

Use the debug tool:
1. Open `ui/debug_auth.html` in your browser
2. Click "Test Health Endpoint"
3. If it fails → Backend issue
4. If it works → Frontend issue

## What's Running?

When everything is working, you should have:

1. **Terminal 1:** Backend running on port 5000
   - Shows: "Running on http://0.0.0.0:5000"

2. **Terminal 2:** Frontend running on port 3000
   - Shows: "Local: http://localhost:3000/"

3. **Browser:** Application at http://localhost:3000
   - Shows: Login page

## Next Steps

After logging in successfully:
- You'll see a role-based dashboard
- Different users see different features based on their role
- Explore the navigation menu
- Try the different features

## Need Help?

If you're still stuck:
1. Check both terminal windows for error messages
2. Check browser console (F12 → Console tab)
3. Try the debug tool (`ui/debug_auth.html`)
4. Share the specific error message you're seeing
