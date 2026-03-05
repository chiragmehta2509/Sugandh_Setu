# Authentication Troubleshooting Guide

## Current Issue
You're seeing the error: "An error occurred during authentication" when trying to log in.

## Quick Diagnosis Steps

### Step 1: Verify Backend is Running

Open a terminal and run:
```bash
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

API Endpoints:
  Health: http://localhost:5000/api/v1/health
  Login:  http://localhost:5000/api/v1/auth/login

============================================================

 * Running on http://0.0.0.0:5000
```

**If you see an error:**
- Check if port 5000 is already in use
- Make sure Python dependencies are installed: `pip install -r requirements.txt`

### Step 2: Test Backend Directly

Open your browser and go to:
```
http://localhost:5000/api/v1/health
```

You should see:
```json
{
  "status": "healthy",
  "timestamp": "2026-02-27T...",
  "version": "1.0.0"
}
```

**If you see an error or can't connect:**
- Backend is not running - go back to Step 1
- Firewall is blocking port 5000

### Step 3: Use Debug Tool

Open the debug tool in your browser:
```
ui/debug_auth.html
```

1. Click "Test Health Endpoint" - should show green checkmark
2. Enter credentials (farmer1 / password123)
3. Click "Test Login" - should show green checkmark and session token
4. Click "Test Validate" - should show green checkmark

**This will tell you exactly where the problem is.**

### Step 4: Check Browser Console

1. Open your UI at `http://localhost:3000`
2. Press F12 to open Developer Tools
3. Go to the "Console" tab
4. Try to log in
5. Look for red error messages

Common errors:
- `CORS error` - Backend CORS not configured (but app_mock.py has CORS enabled)
- `Network Error` - Backend not running or wrong port
- `404 Not Found` - Wrong API endpoint URL

### Step 5: Check Network Tab

1. In Developer Tools, go to "Network" tab
2. Try to log in
3. Look for the request to `/api/v1/auth/login`
4. Click on it to see:
   - Request URL (should be http://localhost:5000/api/v1/auth/login)
   - Status Code (should be 200 for success, 401 for wrong credentials)
   - Response body (shows the actual error)

## Common Issues and Solutions

### Issue 1: "Network error. Please check your connection"
**Cause:** Frontend can't reach backend

**Solutions:**
1. Make sure backend is running: `python app_mock.py`
2. Check backend is on port 5000
3. Verify no firewall blocking localhost:5000

### Issue 2: "Invalid username or password"
**Cause:** Wrong credentials

**Solution:** Use these test credentials:
- Username: `farmer1` (or `admin1` or `stakeholder1`)
- Password: `password123`

### Issue 3: CORS Error in Console
**Cause:** Backend not allowing requests from frontend

**Solution:** The `app_mock.py` already has CORS enabled. If you're using `app.py` instead, you need to:
1. Stop `app.py`
2. Run `app_mock.py` instead
3. Or configure CORS in `app.py`

### Issue 4: Port 5000 Already in Use
**Cause:** Another application is using port 5000

**Solution:**
1. Find and stop the other application
2. Or change the port in both:
   - `app_mock.py`: Change `app.run(port=5000)` to `app.run(port=5001)`
   - `ui/.env.development`: Change `VITE_API_BASE_URL=http://localhost:5001/api/v1`
   - Restart both frontend and backend

### Issue 5: Frontend Shows Old Cached Data
**Cause:** Browser cache

**Solution:**
1. Hard refresh: Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)
2. Or clear browser cache
3. Or open in Incognito/Private window

## Verification Checklist

- [ ] Backend is running (`python app_mock.py`)
- [ ] Backend health endpoint works (http://localhost:5000/api/v1/health)
- [ ] Frontend is running (`npm run dev` in ui/ directory)
- [ ] Frontend is accessible (http://localhost:3000)
- [ ] No CORS errors in browser console
- [ ] Using correct credentials (farmer1 / password123)
- [ ] No firewall blocking localhost connections

## Still Having Issues?

Run this command to check if backend is accessible:
```bash
curl http://localhost:5000/api/v1/health
```

Or use PowerShell:
```powershell
Invoke-WebRequest -Uri http://localhost:5000/api/v1/health
```

If this works but the UI doesn't, the issue is in the frontend.
If this doesn't work, the issue is in the backend.

## Next Steps

Once you've identified the issue using the steps above, let me know:
1. What step failed?
2. What error message did you see?
3. What's in the browser console?

I'll help you fix the specific issue.
