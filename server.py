import os
import secrets
import string
import subprocess
import threading
import sys
import time
from dotenv import load_dotenv
from wsgidav.wsgidav_app import WsgiDAVApp
from cheroot import wsgi
from pyngrok import ngrok, conf

# Patch subprocess.Popen to hide windows on Windows
original_popen = subprocess.Popen
def patched_popen(*args, **kwargs):
    if os.name == 'nt' and 'creationflags' not in kwargs:
        kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
    return original_popen(*args, **kwargs)
subprocess.Popen = patched_popen

# Configuration
STOP_FILE = "server.stop"
LOCK_FILE = "server.lock"
INFO_FILE = "connection_info.txt"
AES_KEY = ""

def log(message):
    """Writes logs to a file since we are in background mode."""
    with open("server.log", "a") as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")

def generate_key():
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()"
    return ''.join(secrets.choice(alphabet) for _ in range(32))

def get_or_create_key():
    load_dotenv()
    key = os.getenv("AES_KEY")
    if not key:
        key = generate_key()
        with open(".env", "a") as f:
            f.write(f"\nAES_KEY={key}\n")
    return key

def start_webdav(app, port):
    server = wsgi.Server(("0.0.0.0", port), app)
    try:
        server.start()
    except KeyboardInterrupt:
        server.stop()
    except Exception as e:
        log(f"WebDAV Server Crash: {e}")

def main():
    # Signal that we are starting
    with open(LOCK_FILE, "w") as f:
        f.write(str(os.getpid()))

    log("Starting CipherDrive...")
    
    # 1. Setup
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    aes_key = get_or_create_key()

    # 2. Start WebDAV
    config = {
        "host": "0.0.0.0",
        "port": 8080,
        "provider_mapping": {"/": data_dir},
        "simple_dc": {"user_mapping": {"/": {"user": {"password": aes_key}}}},
        "verbose": 0, # Quiet mode
    }
    app = WsgiDAVApp(config)
    server_thread = threading.Thread(target=start_webdav, args=(app, 8080), daemon=True)
    server_thread.start()
    log("WebDAV Server started on port 8080.")

    # 3. Start Ngrok
    try:
        auth_token = os.getenv("NGROK_AUTH_TOKEN")
        if auth_token:
            ngrok.set_auth_token(auth_token)
        
        # Kill any existing tunnels to avoid conflicts
        ngrok.kill()
        
        url = ngrok.connect(8080).public_url
        log(f"Ngrok connected: {url}")
        
        # Write connection info for the user
        with open(INFO_FILE, "w") as f:
            f.write("=== COPY AND SEND THIS TO YOUR FRIEND ===\n\n")
            f.write("Hey, I've managed to setup a private server for us.\n")
            f.write("You can access the shared files here:\n\n")
            f.write(f"Link:     {url}\n")
            f.write(f"Username: user\n")
            f.write(f"Password: {aes_key}\n\n")
            f.write("HOW TO USE:\n")
            f.write("1. Just click the link and login to download files.\n")
            f.write("2. OR Map it as a Network Drive on your PC for full access.\n")
            f.write("\n=========================================\n")
            f.write("(Close this window when done copying)")
            
    except Exception as e:
        log(f"Ngrok Error: {e}")
        with open(INFO_FILE, "w") as f:
            f.write(f"ERROR: Failed to start Ngrok.\n{e}\nCheck server.log for details.")
        return

    # 4. Main Loop
    try:
        while True:
            if os.path.exists(STOP_FILE):
                log("Stop signal received.")
                try:
                    os.remove(STOP_FILE)
                except:
                    pass
                break
            time.sleep(1)
    finally:
        log("Shutting down...")
        ngrok.kill()
        if os.path.exists(LOCK_FILE):
            os.remove(LOCK_FILE)
        # Clear the info file to indicate offline
        with open(INFO_FILE, "w") as f:
            f.write("CipherDrive is OFFLINE.")

if __name__ == "__main__":
    main()
