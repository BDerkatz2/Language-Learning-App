# API Keys & Secrets Management Guide

## Overview

This guide covers how to securely manage API keys, credentials, and secrets for the Language Learning App across development, staging, and production environments.

---

## 🔐 Security Principles

### Never Commit Secrets to Git

**❌ NEVER DO THIS:**
- Commit `.env` files with real credentials
- Hardcode API keys in source code
- Store passwords in plain text
- Share credentials in chat/email

**✅ ALWAYS DO THIS:**
- Use `.env` files (gitignored)
- Use environment variables
- Use secrets management services for production
- Rotate keys regularly
- Use different keys for dev/staging/prod

---

## 📦 Required Services & API Keys

### 1. Anthropic Claude
**Purpose:** AI-generated learning plans, writing analysis  
**Free Tier:** $5 credit, then pay-as-you-go  
**Get Key:** https://console.anthropic.com/

```bash
# Sign up → API Keys → Create Key
ANTHROPIC_API_KEY=sk-ant-api03-XXXXXXXXXXXXXXXXXXXX
```

### 2. Azure Speech Services
**Purpose:** Speech recognition, pronunciation assessment, tone detection  
**Free Tier:** 5 hours/month speech-to-text  
**Get Key:** https://portal.azure.com/

```bash
# Azure Portal → Create Resource → Speech Services
# → Keys and Endpoint
AZURE_SPEECH_KEY=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
AZURE_SPEECH_REGION=eastus  # Your region
```

### 3. ElevenLabs
**Purpose:** High-quality text-to-speech for native speaker audio  
**Free Tier:** 10,000 characters/month  
**Get Key:** https://elevenlabs.io/

```bash
# Sign up → Profile → API Key
ELEVENLABS_API_KEY=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

### 4. Azure Blob Storage
**Purpose:** Store user audio recordings and generated files  
**Pricing:** Pay-as-you-go (very cheap for audio files)  
**Get Key:** https://portal.azure.com/

```bash
# Azure Portal → Storage Account → Access Keys
AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;AccountName=XXXXX;...
AZURE_STORAGE_CONTAINER=audio-files
```

### 5. Firebase
**Purpose:** Mobile authentication, push notifications  
**Free Tier:** Generous free tier (Spark plan)  
**Get Key:** https://console.firebase.google.com/

```bash
# Download google-services.json (Android) and GoogleService-Info.plist (iOS)
# For backend verification:
FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json
```

### 6. Amplitude
**Purpose:** User analytics, feature usage tracking  
**Free Tier:** 10M events/month  
**Get Key:** https://amplitude.com/

```bash
# Sign up → Settings → Projects → API Keys
AMPLITUDE_API_KEY=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

### 7. RevenueCat
**Purpose:** In-app purchase management, subscriptions  
**Free Tier:** Up to $10k monthly tracked revenue  
**Get Key:** https://www.revenuecat.com/

```bash
# Dashboard → Projects → API Keys
REVENUECAT_SECRET_KEY=sk_XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX  # Backend
REVENUECAT_API_KEY_IOS=appl_XXXXXXXXXXXXXXXXXXXX  # iOS app
REVENUECAT_API_KEY_ANDROID=goog_XXXXXXXXXXXXXXXXXXXX  # Android app
```

---

## 🛠️ Setup Instructions

### Backend Setup

1. **Copy environment template:**
   ```bash
   cd backend
   cp .env.example .env
   ```

2. **Generate secret key:**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

3. **Fill in `.env` file:**
   ```dotenv
   SECRET_KEY=<generated-key-from-step-2>
   ANTHROPIC_API_KEY=<your-anthropic-key>
   AZURE_SPEECH_KEY=<your-azure-speech-key>
   AZURE_SPEECH_REGION=<your-azure-region>
   ELEVENLABS_API_KEY=<your-elevenlabs-key>
   AZURE_STORAGE_CONNECTION_STRING=<your-azure-storage-string>
   FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json
   AMPLITUDE_API_KEY=<your-amplitude-key>
   REVENUECAT_SECRET_KEY=<your-revenuecat-key>
   ```

4. **Download Firebase credentials:**
   - Firebase Console → Project Settings → Service Accounts
   - Click "Generate New Private Key"
   - Save as `backend/firebase-credentials.json`

5. **Verify `.env` is gitignored:**
   ```bash
   git check-ignore .env
   # Should output: .env
   ```

### Mobile App Setup

1. **Copy environment template:**
   ```bash
   cd mobile
   cp .env.example .env
   ```

2. **Fill in `.env` file:**
   ```dotenv
   API_BASE_URL=http://localhost:8000  # Or your backend URL
   AZURE_SPEECH_KEY=<your-azure-speech-key>
   AZURE_SPEECH_REGION=<your-azure-region>
   AMPLITUDE_API_KEY=<your-amplitude-key>
   REVENUECAT_API_KEY_IOS=<your-revenuecat-ios-key>
   REVENUECAT_API_KEY_ANDROID=<your-revenuecat-android-key>
   ```

3. **Add Firebase configuration files:**
   - **Android:** Download `google-services.json` → place in `mobile/android/app/`
   - **iOS:** Download `GoogleService-Info.plist` → add to Xcode project

4. **Verify `.env` is gitignored:**
   ```bash
   git check-ignore .env
   # Should output: .env
   ```

---

## 🚀 Environment Management

### Development Environment

**Backend (`backend/.env`):**
```dotenv
ENVIRONMENT=development
SECRET_KEY=development-key-not-secure
POSTGRES_PASSWORD=postgres
# Use development/test API keys with rate limits
ANTHROPIC_API_KEY=<dev-key>
```

**Mobile (`mobile/.env`):**
```dotenv
ENVIRONMENT=development
API_BASE_URL=http://localhost:8000
ENABLE_DEBUG_MENU=true
```

### Staging Environment

**Backend:**
- Use separate staging database
- Use separate API keys (if available)
- Use staging Firebase project
- Test with production-like data

**Mobile:**
- Point to staging API: `https://staging-api.yourdomain.com`
- Use staging Firebase configuration
- Enable analytics but tag as staging

### Production Environment

**Backend:**
- **NEVER** use `.env` files directly in production
- Use secrets management service:
  - Azure: Azure Key Vault
  - AWS: AWS Secrets Manager
  - Google Cloud: Secret Manager
  - Docker: Docker Secrets
  - Kubernetes: Kubernetes Secrets

**Mobile:**
- Use separate build flavors/schemes
- Different Bundle IDs / Package names
- Production API keys only
- Disable debug features

---

## 🔒 Production Secrets Management

### Option 1: Azure Key Vault (Recommended for Azure)

```python
# backend/app/core/config.py
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

if settings.ENVIRONMENT == "production":
    credential = DefaultAzureCredential()
    client = SecretClient(
        vault_url="https://your-vault.vault.azure.net/",
        credential=credential
    )
    ANTHROPIC_API_KEY = client.get_secret("anthropic-api-key").value
```

### Option 2: AWS Secrets Manager

```python
import boto3
from botocore.exceptions import ClientError

def get_secret(secret_name):
    client = boto3.client('secretsmanager', region_name='us-east-1')
    try:
        response = client.get_secret_value(SecretId=secret_name)
        return response['SecretString']
    except ClientError as e:
        raise e
```

### Option 3: Docker Secrets

```yaml
# docker-compose.prod.yml
services:
  backend:
    secrets:
      - anthropic_api_key
      - azure_speech_key

secrets:
  anthropic_api_key:
    external: true
  azure_speech_key:
    external: true
```

### Option 4: Kubernetes Secrets

```yaml
# k8s/secrets.yaml
apiVersion: v1
kind: Secret
metadata:
  name: api-keys
type: Opaque
data:
  anthropic-api-key: <base64-encoded-key>
  azure-speech-key: <base64-encoded-key>
```

---

## 🔄 Key Rotation

### When to Rotate Keys

- **Immediately:** If a key is compromised or accidentally exposed
- **Regularly:** Every 90 days for production keys
- **After:** Employee offboarding
- **Before:** Major security audits

### How to Rotate Keys

1. **Generate new key** from service provider
2. **Test new key** in staging environment
3. **Update secrets** in production (Key Vault, etc.)
4. **Deploy application** with new configuration
5. **Verify** application is using new key
6. **Wait 24-48 hours** for traffic to shift
7. **Revoke old key**

---

## ⚠️ Common Security Mistakes

### ❌ Mistake 1: Hardcoding API Keys

```python
# DON'T DO THIS!
ANTHROPIC_API_KEY = "sk-ant-api03-XXXXXXXXXX"
```

```python
# DO THIS:
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
```

### ❌ Mistake 2: Committing .env Files

```bash
# Check before committing
git status
# If .env appears, add to .gitignore immediately
echo ".env" >> .gitignore
git rm --cached .env  # Remove from git if already committed
```

### ❌ Mistake 3: Using Same Keys Everywhere

```dotenv
# DON'T: Same key for dev, staging, prod
ANTHROPIC_API_KEY=sk-ant-api03-PROD-KEY
```

```dotenv
# DO: Separate keys per environment
# dev/.env
ANTHROPIC_API_KEY=sk-ant-api03-DEV-KEY

# prod: Use Key Vault
```

### ❌ Mistake 4: Sharing Keys in Chat/Email

- Use password managers (1Password, LastPass)
- Use secure sharing tools (Vault, sealed secrets)
- Use time-limited access tokens when possible

### ❌ Mistake 5: No Monitoring

**Set up alerts for:**
- Unusual API usage
- Failed authentication attempts
- Key expiration warnings
- Rate limit approaching

---

## 🧪 Testing with Mock Keys

For CI/CD and testing, use mock keys:

```python
# backend/tests/conftest.py
@pytest.fixture
def mock_anthropic():
    with patch.dict(os.environ, {
        'ANTHROPIC_API_KEY': 'test-key-12345'
    }):
        yield
```

---

## 📋 Security Checklist

### Development
- [ ] `.env` files are gitignored
- [ ] No hardcoded credentials in code
- [ ] Using separate dev API keys
- [ ] Firebase test project configured

### Staging
- [ ] Separate staging database
- [ ] Separate API keys from production
- [ ] Staging Firebase project
- [ ] Can deploy without production access

### Production
- [ ] Using secrets management service (Key Vault/Secrets Manager)
- [ ] All API keys rotated from development keys
- [ ] Database credentials are strong and unique
- [ ] SECRET_KEY is cryptographically random (32+ bytes)
- [ ] CORS configured for production domains only
- [ ] Rate limiting enabled
- [ ] Monitoring and alerting configured
- [ ] Key rotation schedule established

### Mobile Apps
- [ ] Different Bundle ID / Package name per environment
- [ ] Firebase projects separated (dev/staging/prod)
- [ ] API keys loaded from .env, not hardcoded
- [ ] Debug menu disabled in production builds
- [ ] Code obfuscation enabled for production

---

## 🆘 What to Do If Keys Are Exposed

### Immediate Actions (Within 1 Hour)

1. **Revoke compromised key** from service provider dashboard
2. **Generate new key**
3. **Update production** with new key
4. **Remove exposed key** from git history:
   ```bash
   # If key was committed to git
   git filter-branch --force --index-filter \
     "git rm --cached --ignore-unmatch .env" \
     --prune-empty --tag-name-filter cat -- --all
   ```

### Follow-Up Actions (Within 24 Hours)

5. **Review access logs** for unauthorized usage
6. **Notify team** of the incident
7. **Document** what happened and how it was resolved
8. **Update security practices** to prevent recurrence
9. **Consider** rotating other related credentials

### Prevention

- Use pre-commit hooks to scan for secrets:
  ```bash
  # Install git-secrets
  git secrets --install
  git secrets --register-aws
  ```
- Use tools like `truffleHog` or `gitleaks` in CI/CD

---

## 📚 Additional Resources

- **OWASP API Security:** https://owasp.org/www-project-api-security/
- **Azure Key Vault:** https://azure.microsoft.com/en-us/services/key-vault/
- **AWS Secrets Manager:** https://aws.amazon.com/secrets-manager/
- **Google Secret Manager:** https://cloud.google.com/secret-manager
- **12-Factor App:** https://12factor.net/config

---

## 🎯 Summary

**Key Takeaways:**
1. Never commit secrets to git
2. Use environment variables for configuration
3. Separate keys per environment (dev/staging/prod)
4. Use secrets management for production
5. Rotate keys regularly
6. Monitor for unusual activity
7. Have an incident response plan

**Quick Reference:**
- Development: Use `.env` files (gitignored)
- Staging: Use `.env` or basic secrets management
- Production: Use Azure Key Vault / AWS Secrets Manager
- Mobile: Use `.env` + build configurations
- Testing: Use mock/test keys

Stay secure! 🔒
