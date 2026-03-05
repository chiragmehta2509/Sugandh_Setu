@echo off
echo Final React Fix - Complete Reinstall
echo.

cd ui

echo Step 1: Stopping any running dev servers...
echo Press Ctrl+C if dev server is running, then run this script again
echo.

echo Step 2: Removing ALL dependencies and caches...
if exist node_modules rmdir /s /q node_modules
if exist .vite rmdir /s /q .vite
if exist dist rmdir /s /q dist
if exist package-lock.json del /f /q package-lock.json

echo.
echo Step 3: Clearing npm cache...
call npm cache clean --force

echo.
echo Step 4: Reinstalling with exact versions...
call npm install react@18.2.0 react-dom@18.2.0 --save-exact
call npm install

echo.
echo Step 5: Verifying React installation...
call npm list react react-dom

echo.
echo Done! Now run: npm run dev
echo.
pause
