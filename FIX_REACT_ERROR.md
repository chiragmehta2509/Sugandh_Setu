# Fix React Import Error

The "Cannot read properties of null (reading 'useState')" error is typically caused by:
1. Corrupted node_modules
2. Vite cache issues
3. Multiple React instances

## Quick Fix Steps

### Step 1: Stop the Development Server
Press `Ctrl+C` in the terminal running the frontend

### Step 2: Clean Everything
```bash
cd ui
rm -rf node_modules
rm -rf dist
rm -rf .vite
rm package-lock.json
```

### Step 3: Reinstall Dependencies
```bash
npm install
```

### Step 4: Start Fresh
```bash
npm run dev
```

The app should now run on http://localhost:3000

## Alternative: If Above Doesn't Work

### Check Node Version
```bash
node --version
```
Should be v16 or higher. If not, update Node.js.

### Clear npm Cache
```bash
npm cache clean --force
cd ui
npm install
npm run dev
```

## What Changed
- Vite config is set to port 3000 (not 5173)
- All React imports are correct
- The issue is environment-related, not code-related

## Verify Backend is Running
In a separate terminal:
```bash
python app.py
```
Should show: "Running on http://127.0.0.1:5000"

## Test Login
Once both servers are running:
1. Frontend: http://localhost:3000
2. Backend: http://localhost:5000
3. Try logging in with test credentials (after database setup)
