#!/usr/bin/env python3
"""
Environment Validator
Validate that all required environment variables are set correctly
"""

import os
import sys
from pathlib import Path


# Required environment variables
REQUIRED_VARS = {
    "development": [
        "SECRET_KEY",
        "POSTGRES_SERVER",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
        "POSTGRES_DB",
    ],
    "staging": [
        "SECRET_KEY",
        "POSTGRES_SERVER",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
        "POSTGRES_DB",
        "MONGODB_URL",
        "REDIS_HOST",
        "ANTHROPIC_API_KEY",
        "AZURE_SPEECH_KEY",
        "AZURE_SPEECH_REGION",
    ],
    "production": [
        "SECRET_KEY",
        "POSTGRES_SERVER",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
        "POSTGRES_DB",
        "MONGODB_URL",
        "REDIS_HOST",
        "REDIS_PASSWORD",
        "ANTHROPIC_API_KEY",
        "AZURE_SPEECH_KEY",
        "AZURE_SPEECH_REGION",
        "ELEVENLABS_API_KEY",
        "AZURE_STORAGE_CONNECTION_STRING",
        "FIREBASE_CREDENTIALS_PATH",
        "AMPLITUDE_API_KEY",
        "REVENUECAT_SECRET_KEY",
    ]
}

# Validation rules
VALIDATIONS = {
    "SECRET_KEY": lambda v: len(v) >= 32,
    "POSTGRES_PASSWORD": lambda v: len(v) >= 8,
    "ANTHROPIC_API_KEY": lambda v: v.startswith("sk-ant-"),
    "AZURE_SPEECH_REGION": lambda v: len(v) > 0 and not v.startswith("your-"),
}


def load_env_file(env_file=".env"):
    """Load environment variables from .env file"""
    env_path = Path(env_file)
    if not env_path.exists():
        return False, f"File not found: {env_file}"
    
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ[key.strip()] = value.strip()
    
    return True, "Environment loaded successfully"


def validate_environment(environment="development"):
    """Validate all required environment variables"""
    required = REQUIRED_VARS.get(environment, REQUIRED_VARS["development"])
    
    missing = []
    invalid = []
    warnings = []
    
    print(f"\n{'=' * 70}")
    print(f"Validating {environment.upper()} Environment")
    print(f"{'=' * 70}\n")
    
    # Check for required variables
    for var in required:
        value = os.getenv(var)
        
        if not value:
            missing.append(var)
            print(f"❌ {var}: MISSING")
        elif value in ["your-api-key-here", "CHANGE_THIS_IN_PRODUCTION", ""]:
            invalid.append(var)
            print(f"⚠️  {var}: PLACEHOLDER (needs real value)")
        else:
            # Run specific validations
            if var in VALIDATIONS:
                if not VALIDATIONS[var](value):
                    invalid.append(var)
                    print(f"❌ {var}: INVALID (failed validation)")
                else:
                    print(f"✅ {var}: OK")
            else:
                print(f"✅ {var}: OK")
    
    # Security warnings
    print(f"\n{'-' * 70}")
    print("Security Checks")
    print(f"{'-' * 70}\n")
    
    secret_key = os.getenv("SECRET_KEY", "")
    if "development" in secret_key.lower() and environment == "production":
        warnings.append("SECRET_KEY appears to be a development key in production!")
        print("⚠️  SECRET_KEY: Using development key in production!")
    
    if os.getenv("POSTGRES_PASSWORD") == "postgres" and environment == "production":
        warnings.append("POSTGRES_PASSWORD is using default value!")
        print("⚠️  POSTGRES_PASSWORD: Using default password!")
    
    # Print summary
    print(f"\n{'=' * 70}")
    print("Validation Summary")
    print(f"{'=' * 70}\n")
    
    if not missing and not invalid and not warnings:
        print("✅ All checks passed! Environment is properly configured.")
        return 0
    else:
        if missing:
            print(f"❌ Missing variables ({len(missing)}): {', '.join(missing)}")
        if invalid:
            print(f"⚠️  Invalid variables ({len(invalid)}): {', '.join(invalid)}")
        if warnings:
            print(f"⚠️  Warnings ({len(warnings)}):")
            for warning in warnings:
                print(f"   - {warning}")
        print()
        print("Please fix the issues above before proceeding.")
        return 1


def main():
    # Determine environment
    environment = os.getenv("ENVIRONMENT", "development")
    
    # Load .env file if it exists
    success, message = load_env_file(".env")
    if not success:
        print(f"⚠️  {message}")
        print("Using system environment variables only.\n")
    
    # Validate
    exit_code = validate_environment(environment)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
