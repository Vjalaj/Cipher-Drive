"""
WebDAV server with AES key authentication for sharing the data/ folder.
Run with: python server.py
Then expose via ngrok: ngrok http 8080
"""
import os
from dotenv import load_dotenv
from wsgidav.wsgidav_app import WsgiDAVApp
from cheroot import wsgi

load_dotenv()
AES_KEY = os.getenv("AES_KEY")

config = {
    "host": "0.0.0.0",
    "port": 8080,
    "provider_mapping": {"/": os.path.join(os.path.dirname(__file__), "data")},
    "simple_dc": {"user_mapping": {"/": {"user": {"password": AES_KEY}}}},
    "accept_basic": True,
    "accept_digest": False,
    "default_to_digest": False,
    "verbose": 1,
}

app = WsgiDAVApp(config)
server = wsgi.Server(("0.0.0.0", 8080), app)

print(f"WebDAV server running on http://0.0.0.0:8080")
print(f"Share folder: {config['provider_mapping']['/']}")
print(f"Connect with - Username: user, Password: {AES_KEY}")
print("\nExpose via ngrok: ngrok http 8080")
print("Press Ctrl+C to stop\n")

try:
    server.start()
except KeyboardInterrupt:
    print("\nShutting down...")
finally:
    server.stop()
