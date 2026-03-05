# How to Download and Install Redis on Windows

You have two options for Redis on Windows. I recommend **Option 1 (WSL)** as it's more reliable.

---

## Option 1: Redis via WSL (Recommended) ⭐

WSL (Windows Subsystem for Linux) lets you run Linux apps on Windows. This is the best way to run Redis.

### Step 1: Install WSL

1. **Open PowerShell as Administrator**:
   - Press `Windows + X`
   - Click "Windows PowerShell (Admin)" or "Terminal (Admin)"

2. **Run this command**:
   ```powershell
   wsl --install
   ```

3. **Restart your computer** when prompted

4. **After restart**, Ubuntu will open automatically:
   - Create a username (e.g., `admin`)
   - Create a password (remember this!)

### Step 2: Install Redis in WSL

1. **Open Ubuntu/WSL**:
   - Search "Ubuntu" in Start Menu
   - Or type `wsl` in any terminal

2. **Update package list**:
   ```bash
   sudo apt update
   ```
   - Enter your WSL password when prompted

3. **Install Redis**:
   ```bash
   sudo apt install redis-server -y
   ```
   - Wait 1-2 minutes for installation

4. **Start Redis**:
   ```bash
   sudo service redis-server start
   ```

5. **Test Redis**:
   ```bash
   redis-cli ping
   ```
   - Should return: `PONG` ✅

### Step 3: Make Redis Start Automatically

Every time you open WSL, Redis needs to be started. To make it easier:

```bash
echo "sudo service redis-server start" >> ~/.bashrc
```

Now Redis will start automatically when you open WSL!

### Using Redis with WSL

**To start Redis** (if not running):
```bash
wsl
sudo service redis-server start
```

**To check if Redis is running**:
```bash
redis-cli ping
```

**To stop Redis**:
```bash
sudo service redis-server stop
```

---

## Option 2: Redis for Windows (Alternative)

If you can't use WSL, use this older Windows version of Redis.

### Step 1: Download Redis

1. **Go to GitHub releases**:
   - Visit: https://github.com/microsoftarchive/redis/releases

2. **Download the installer**:
   - Click on: `Redis-x64-3.0.504.msi`
   - File size: ~5 MB
   - Save to your Downloads folder

### Step 2: Install Redis

1. **Run the installer**:
   - Double-click `Redis-x64-3.0.504.msi`
   - Click "Next"

2. **Accept license**:
   - Check "I accept"
   - Click "Next"

3. **Choose install location**:
   - Keep default: `C:\Program Files\Redis`
   - Click "Next"

4. **Port configuration**:
   - Keep default port: `6379`
   - Check "Add Redis to PATH"
   - Click "Next"

5. **Memory limit**:
   - Keep default or set to 100 MB
   - Click "Next"

6. **Install**:
   - Click "Install"
   - Wait for installation (30 seconds)
   - Click "Finish"

### Step 3: Verify Installation

1. **Open Command Prompt or PowerShell**

2. **Test Redis**:
   ```bash
   redis-cli ping
   ```
   - Should return: `PONG` ✅

3. **Check Redis service**:
   - Press `Windows + R`
   - Type: `services.msc`
   - Press Enter
   - Look for "Redis" in the list
   - Status should be "Running"

### Managing Redis Service

**Start Redis**:
```bash
net start Redis
```

**Stop Redis**:
```bash
net stop Redis
```

**Check if running**:
```bash
redis-cli ping
```

---

## Troubleshooting

### "wsl --install" doesn't work

**Solution 1**: Enable WSL manually
1. Open PowerShell as Admin
2. Run:
   ```powershell
   dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
   dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart
   ```
3. Restart computer
4. Run: `wsl --install -d Ubuntu`

**Solution 2**: Use Option 2 (Windows Redis) instead

### "redis-cli: command not found" (WSL)

**Solution**: Install redis-tools
```bash
sudo apt install redis-tools -y
```

### "redis-cli: command not found" (Windows)

**Solution**: Add Redis to PATH
1. Search "Environment Variables" in Windows
2. Edit "Path" variable
3. Add: `C:\Program Files\Redis`
4. Restart terminal

### "Could not connect to Redis at 127.0.0.1:6379"

**WSL Solution**:
```bash
sudo service redis-server start
```

**Windows Solution**:
- Open Services (`services.msc`)
- Find "Redis"
- Right-click → Start

### Redis service won't start (Windows)

**Solution**: Run as administrator
```bash
# Open PowerShell as Admin
net start Redis
```

---

## Which Option Should I Choose?

### Choose Option 1 (WSL) if:
- ✅ You're on Windows 10/11
- ✅ You want the most reliable Redis
- ✅ You don't mind using Linux commands
- ✅ You might deploy to Linux servers later

### Choose Option 2 (Windows) if:
- ✅ You can't install WSL
- ✅ You want a simpler Windows-native solution
- ✅ You're only testing locally

---

## Quick Reference

### WSL Commands
```bash
# Open WSL
wsl

# Start Redis
sudo service redis-server start

# Stop Redis
sudo service redis-server stop

# Test Redis
redis-cli ping

# Check Redis status
sudo service redis-server status
```

### Windows Commands
```bash
# Start Redis service
net start Redis

# Stop Redis service
net stop Redis

# Test Redis
redis-cli ping
```

---

## Next Steps

After installing Redis:

1. ✅ Verify Redis is running: `redis-cli ping`
2. ✅ Continue with `SETUP_CHECKLIST.md` Step 5
3. ✅ Install Python dependencies
4. ✅ Initialize database
5. ✅ Start the application

---

## Need Help?

If you're stuck:
1. Check which Windows version you have (Windows 10/11 recommended for WSL)
2. Try Option 1 first (WSL)
3. If WSL doesn't work, use Option 2 (Windows Redis)
4. Make sure to test with `redis-cli ping` before proceeding
