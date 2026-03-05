# Fix PowerShell Script Execution Error

## The Problem
You're seeing this error:
```
npm : File C:\Program Files\nodejs\npm.ps1 cannot be loaded because running scripts is disabled on this system.
```

This is a Windows security feature that blocks PowerShell scripts by default.

---

## Solution 1: Enable Scripts (Recommended)

### Step 1: Open PowerShell as Administrator
1. Press **Windows Key**
2. Type: **PowerShell**
3. **Right-click** on "Windows PowerShell"
4. Click **"Run as administrator"**
5. Click **"Yes"** when asked for permission

### Step 2: Enable Script Execution
In the Administrator PowerShell window, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 3: Confirm
- Type **Y** and press **Enter** when asked to confirm

### Step 4: Close Administrator PowerShell
You can close this window now.

### Step 5: Test in Regular PowerShell
Open a regular PowerShell window and try:
```powershell
npm --version
```

You should see the version number now!

---

## Solution 2: Use Command Prompt Instead (Alternative)

If you don't want to change PowerShell settings, use Command Prompt instead:

### Step 1: Open Command Prompt
1. Press **Windows Key + R**
2. Type: **cmd**
3. Press **Enter**

### Step 2: Navigate to Your Project
```cmd
cd "C:\Users\Admin\OneDrive\Desktop\AI Hackathon"
```

### Step 3: Use npm Commands
All npm commands work the same in Command Prompt:
```cmd
npm --version
cd ui
npm install
npm run dev
```

---

## Solution 3: Use Git Bash (Alternative)

If you have Git installed, you can use Git Bash:

### Step 1: Open Git Bash
1. Right-click in your project folder
2. Select **"Git Bash Here"**

### Step 2: Use npm Commands
```bash
npm --version
cd ui
npm install
npm run dev
```

---

## Which Solution Should You Use?

### Use Solution 1 (Enable Scripts) if:
- You want to use PowerShell
- You're comfortable with administrator access
- You want the most seamless experience

### Use Solution 2 (Command Prompt) if:
- You don't have administrator access
- You want a quick workaround
- You're familiar with Command Prompt

### Use Solution 3 (Git Bash) if:
- You have Git installed
- You prefer Unix-like commands
- You want a Linux-like terminal experience

---

## After Fixing, Continue With Setup

Once npm works, continue with these steps:

### 1. Install Python Packages
```powershell
py -m pip install flask flask-cors
```

### 2. Start Backend (Terminal 1)
```powershell
py app_mock.py
```

### 3. Install UI Dependencies (Terminal 2)
```powershell
cd ui
npm install
```

### 4. Start Frontend (Same Terminal 2)
```powershell
npm run dev
```

### 5. Open Browser
Go to: http://localhost:3000

Login with: farmer1 / password123

---

## Still Having Issues?

If none of these solutions work:
1. Restart your computer
2. Try Solution 1 again
3. Let me know what error you see
