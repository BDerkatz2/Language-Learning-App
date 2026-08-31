# Environment Validation & Secret Generation Scripts

## Generate Secrets

Generate cryptographically secure secrets for your environment:

```powershell
cd backend
python scripts/generate_secrets.py
```

**Output:**
```
======================================================================
Language Learning App - Secret Key Generator
======================================================================

1. JWT Secret Key (for SECRET_KEY in .env):
   xK9mP2nQ8vR5wS3tY7zL1jN4hG6fD0bA9cE8iO5uM3xK

2. Database Password (for POSTGRES_PASSWORD):
   aB3#xY9@mN2$vL8^wQ

3. Redis Password (optional, for REDIS_PASSWORD):
   kP9mN3xL2wQ7vR

4. MongoDB Password (for MongoDB Atlas):
   hG8jK2nM9pL3vR6wT

======================================================================
IMPORTANT: Store these securely and never commit to git!
======================================================================
```

## Validate Environment

Check that all required environment variables are set:

```powershell
cd backend
python scripts/validate_env.py
```

**Output:**
```
======================================================================
Validating DEVELOPMENT Environment
======================================================================

✅ SECRET_KEY: OK
✅ POSTGRES_SERVER: OK
✅ POSTGRES_USER: OK
✅ POSTGRES_PASSWORD: OK
✅ POSTGRES_DB: OK
⚠️  ANTHROPIC_API_KEY: PLACEHOLDER (needs real value)
⚠️  AZURE_SPEECH_KEY: PLACEHOLDER (needs real value)

----------------------------------------------------------------------
Security Checks
----------------------------------------------------------------------

✅ No security issues detected

======================================================================
Validation Summary
======================================================================

⚠️  Invalid variables (2): ANTHROPIC_API_KEY, AZURE_SPEECH_KEY

Please fix the issues above before proceeding.
```

## Quick Setup

### 1. Generate secrets
```powershell
python backend/scripts/generate_secrets.py > secrets.txt
```

### 2. Copy to .env file
```powershell
cp backend/.env.example backend/.env
# Edit backend/.env and paste generated secrets
```

### 3. Validate configuration
```powershell
python backend/scripts/validate_env.py
```

### 4. Test backend
```powershell
docker-compose up -d
```

## Usage in CI/CD

### GitHub Actions

```yaml
- name: Validate Environment
  run: |
    cd backend
    python scripts/validate_env.py
  env:
    ENVIRONMENT: production
    SECRET_KEY: ${{ secrets.SECRET_KEY }}
    # ... other secrets from GitHub Secrets
```

### Azure DevOps

```yaml
- script: |
    cd backend
    python scripts/validate_env.py
  env:
    ENVIRONMENT: production
    SECRET_KEY: $(SECRET_KEY)
  displayName: 'Validate Environment Variables'
```

## Pre-commit Hook

Add to `.git/hooks/pre-commit`:

```bash
#!/bin/bash
# Prevent committing .env files
if git diff --cached --name-only | grep -q "\.env$"; then
    echo "Error: Attempting to commit .env file!"
    echo "Please remove .env from staging area:"
    echo "  git reset HEAD .env"
    exit 1
fi
```

Make executable:
```bash
chmod +x .git/hooks/pre-commit
```
