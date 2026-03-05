@echo off
echo Fixing React Import Error...
echo.

cd ui

echo Step 1: Removing node_modules...
if exist node_modules rmdir /s /q node_modules

echo Step 2: Removing .vite cache...
if exist .vite rmdir /s /q .vite

echo Step 3: Removing dist folder...
if exist dist rmdir /s /q dist

echo Step 4: Removing package-lock.json...
if exist package-lock.json del /f /q package-lock.json

echo.
echo Step 5: Reinstalling dependencies...
call npm install

echo.
echo Done! Now run: npm run dev
echo.
pause
