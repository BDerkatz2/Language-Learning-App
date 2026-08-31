# Setup Guide

## Quick Start

This guide will help you set up the Language Learning App development environment.

## Step 1: Install Prerequisites

### Flutter
1. Download Flutter SDK: https://flutter.dev/docs/get-started/install
2. Add Flutter to your PATH
3. Run `flutter doctor` to verify installation

### Python
1. Download Python 3.11+: https://www.python.org/downloads/
2. Verify: `python --version`

### Docker Desktop
1. Download: https://www.docker.com/products/docker-desktop
2. Install and start Docker Desktop

## Step 2: Get API Keys

Create accounts and get API keys from:

1. **Anthropic**: https://console.anthropic.com/
   - Sign up for an account
   - Generate API key from dashboard
   
2. **Azure Speech Services**: https://portal.azure.com/
   - Create Speech Services resource
   - Get key and region
   
3. **ElevenLabs**: https://elevenlabs.io/
   - Sign up for account
   - Get API key from settings
   
4. **Firebase**: https://console.firebase.google.com/
   - Create new project
   - Enable Authentication
   - Download configuration files

## Step 3: Configure Backend

```bash
# Navigate to backend folder
cd backend

# Copy environment template
cp .env.example .env

# Edit .env file and add your API keys
# Use any text editor (notepad, VS Code, etc.)
```

Required environment variables:
- `ANTHROPIC_API_KEY`
- `AZURE_SPEECH_KEY`
- `AZURE_SPEECH_REGION`
- `ELEVENLABS_API_KEY`
- `SECRET_KEY` (generate a random string)

## Step 4: Configure Mobile App

```bash
# Navigate to mobile folder
cd mobile

# Copy environment template
cp .env.example .env

# Edit .env file
```

### Configure Firebase

```bash
# Install FlutterFire CLI
dart pub global activate flutterfire_cli

# Configure Firebase (interactive)
flutterfire configure

# Follow prompts to select your Firebase project
```

## Step 5: Start Development Environment

### Option A: Using Docker (Recommended)

```bash
# From project root
docker-compose up -d

# This starts:
# - PostgreSQL on port 5432
# - MongoDB on port 27017
# - Redis on port 6379
# - Backend API on port 8000
```

### Option B: Manual Setup

**Start Databases:**
```bash
# PostgreSQL
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres --name postgres postgres:16-alpine

# MongoDB
docker run -d -p 27017:27017 --name mongodb mongo:7

# Redis
docker run -d -p 6379:6379 --name redis redis:7-alpine
```

**Start Backend:**
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

## Step 6: Run Mobile App

```bash
cd mobile

# Install dependencies
flutter pub get

# Run on iOS simulator
flutter run -d ios

# Or run on Android emulator
flutter run -d android
```

## Verify Setup

### Backend
- Open http://localhost:8000/docs
- You should see the API documentation

### Mobile App
- App should launch on your simulator/emulator
- You should see the splash screen

## Troubleshooting

### Flutter Doctor Issues
```bash
flutter doctor -v
# Fix any issues reported
```

### Port Already in Use
```bash
# Kill process on port 8000 (example)
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Mac/Linux:
lsof -ti:8000 | xargs kill -9
```

### Database Connection Issues
```bash
# Check if Docker containers are running
docker ps

# Restart containers
docker-compose restart
```

### Firebase Configuration Issues
```bash
# Reconfigure Firebase
cd mobile
flutterfire configure --force
```

## Next Steps

1. Review the [README.md](README.md) for full documentation
2. Check out the API documentation at http://localhost:8000/docs
3. Explore the codebase structure
4. Start implementing features!

## Need Help?

- Check the API docs: http://localhost:8000/docs
- Review Flutter documentation: https://flutter.dev/docs
- FastAPI documentation: https://fastapi.tiangolo.com/

## Development Workflow

1. **Backend changes**: Code auto-reloads with `--reload` flag
2. **Mobile changes**: Hot reload with `r` in terminal or save files
3. **Database changes**: Create Alembic migrations
4. **API changes**: Update both backend endpoints and mobile API client

Happy coding! 🚀
