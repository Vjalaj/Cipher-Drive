# CipherDrive - Secure WebDAV File Sharing

Share your `data/` folder securely over the internet with AES key authentication. Mount it as a network drive on any device!

## Features
- 🔒 AES-256 key authentication
- 🌐 Access from anywhere via ngrok
- 📁 Mount as network drive (Windows/Mac/Linux)
- 🔐 HTTPS encryption via ngrok
- 🚀 Simple setup

## Quick Start

### One-Time Setup (Do this once)

#### 1. Clone the Repository
```bash
git clone https://github.com/Vjalaj/Cipher-Drive.git
cd Cipher-Drive
```

#### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Generate AES Key
```bash
python generate_key.py > .env
```
This creates a `.env` file with a secure 256-bit AES key. **Keep this secret!**

#### 5. Install ngrok
Download from [ngrok.com](https://ngrok.com/download) and add to PATH, or:
```bash
# Windows (with Chocolatey)
choco install ngrok

# Mac (with Homebrew)
brew install ngrok

# Linux
sudo snap install ngrok
```

---

### Every Time You Want to Share (Repeat these steps)

#### 1. Activate Virtual Environment
```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

#### 2. Start the Server
```bash
python server.py
```
Server runs on `http://0.0.0.0:8080` (local network only)

#### 3. Expose to Internet (in a new terminal)
```bash
# Activate venv first (if needed for your terminal)
ngrok http 8080
```
Copy the `https://` URL (e.g., `https://abc123.ngrok.io`)

#### 4. Share Access
Send to others:
- **URL**: Your ngrok URL
- **Username**: `user`
- **Password**: The `AES_KEY` value from your `.env` file

## Connecting from File Manager

### Windows
1. Open **File Explorer**
2. Right-click **"This PC"** → **"Map network drive"**
3. Click **"Connect to a web site..."** (at bottom)
4. Enter: `https://your-ngrok-url.ngrok.io`
5. Username: `user`
6. Password: Your `AES_KEY` from `.env`

### macOS
1. Open **Finder**
2. Press **⌘K** (or Go → Connect to Server)
3. Enter: `https://your-ngrok-url.ngrok.io`
4. Username: `user`
5. Password: Your `AES_KEY` from `.env`

### Linux
```bash
# Install davfs2
sudo apt install davfs2

# Create mount point
sudo mkdir -p /mnt/cipherdrive

# Mount
sudo mount -t davfs https://your-ngrok-url.ngrok.io /mnt/cipherdrive
# Username: user
# Password: <AES_KEY from .env>
```

## File Structure
```
CipherDrive/
├── data/              # Your shared files go here
├── server.py          # WebDAV server
├── generate_key.py    # AES key generator
├── requirements.txt   # Python dependencies
├── .env              # Your secret AES key (DO NOT SHARE)
└── README.md         # This file
```

## Security Notes

✅ **What's Secure:**
- ngrok provides automatic HTTPS/TLS encryption
- AES-256 key authentication
- Only users with the key can access files

⚠️ **Important:**
- **Never commit `.env` to git** (already in `.gitignore`)
- Only share the AES_KEY with trusted users
- Anyone with the key has full read/write access to `data/`
- ngrok free URLs change on restart (consider paid plan for fixed URLs)
- For production use, consider a VPN or dedicated server

## Troubleshooting

**Port 8080 already in use:**
```bash
# Windows
netstat -ano | findstr :8080
taskkill /F /PID <PID>

# Linux/Mac
lsof -ti:8080 | xargs kill -9
```

**Can't connect:**
- Ensure server is running (`python server.py`)
- Ensure ngrok is running (`ngrok http 8080`)
- Use the `https://` URL from ngrok (not http)
- Username must be exactly `user`
- Password must be the full AES_KEY including `=` at the end

**Stop server:**
- Press `Ctrl+C` in the terminal

## License
MIT - Use freely, no warranty provided.
