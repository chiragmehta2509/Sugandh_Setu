# Fix React Error - Windows Instructions

## Quick Fix (Recommended)

### Option 1: Use the Batch Script
1. Stop the frontend server (Ctrl+C)
2. Double-click `fix-react-windows.bat`
3. Wait for it to complete
4. Run: `cd ui` then `npm run dev`

### Option 2: Manual Commands
Stop the frontend server (Ctrl+C), then run these commands:

```bash
cd ui
rmdir /s /q node_modules
rmdir /s /q .vite
rmdir /s /q dist
del /f /q package-lock.json
npm install
npm run dev
```

## What This Does
- Removes corrupted node_modules folder
- Clears Vite cache (.vite folder)
- Removes build artifacts (dist folder)
- Deletes package-lock.json
- Reinstalls all dependencies fresh
- This fixes the React import error

## After the Fix
The app will run on: http://localhost:3000

## Still Not Working?

### Check Node Version
```bash
node --version
```
Should be v16 or higher. Update Node.js if needed.

### Clear npm Cache
```bash
npm cache clean --force
cd ui
npm install
npm run dev
```

## Next Steps After React Fix

Once the frontend loads without errors, you still need to:
1. Install PostgreSQL
2. Install Redis
3. Initialize database tables
4. Start backend server

See `SETUP_CHECKLIST.md` for complete setup guide.
