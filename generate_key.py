"""
Generate a secure 32-byte AES key and print a `.env` snippet.

Usage:
  python generate_key.py > .env

This writes an AES_KEY value (base64). Keep it secret.
"""
import base64
import os

def main():
    key = os.urandom(32)
    print(f"AES_KEY={base64.b64encode(key).decode()}")

if __name__ == "__main__":
    main()
