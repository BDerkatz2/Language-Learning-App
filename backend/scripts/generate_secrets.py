#!/usr/bin/env python3
"""
Secret Key Generator
Generate cryptographically secure secret keys for the Language Learning App
"""

import secrets
import string
import sys


def generate_secret_key(length=32):
    """Generate a URL-safe base64-encoded secret key"""
    return secrets.token_urlsafe(length)


def generate_password(length=16, include_special=True):
    """Generate a strong random password"""
    alphabet = string.ascii_letters + string.digits
    if include_special:
        alphabet += "!@#$%^&*()-_=+[]{}|;:,.<>?"
    
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return password


def generate_api_key(prefix="sk", length=32):
    """Generate an API key with a prefix"""
    key = secrets.token_hex(length)
    return f"{prefix}_{key}"


def main():
    print("=" * 70)
    print("Language Learning App - Secret Key Generator")
    print("=" * 70)
    print()
    
    print("1. JWT Secret Key (for SECRET_KEY in .env):")
    print(f"   {generate_secret_key(32)}")
    print()
    
    print("2. Database Password (for POSTGRES_PASSWORD):")
    print(f"   {generate_password(20, include_special=True)}")
    print()
    
    print("3. Redis Password (optional, for REDIS_PASSWORD):")
    print(f"   {generate_password(16, include_special=False)}")
    print()
    
    print("4. MongoDB Password (for MongoDB Atlas):")
    print(f"   {generate_password(20, include_special=False)}")
    print()
    
    print("=" * 70)
    print("IMPORTANT: Store these securely and never commit to git!")
    print("=" * 70)
    print()
    
    print("Add to backend/.env:")
    print(f"SECRET_KEY={generate_secret_key(32)}")
    print(f"POSTGRES_PASSWORD={generate_password(20)}")
    print(f"REDIS_PASSWORD={generate_password(16, False)}")
    print()


if __name__ == "__main__":
    main()
