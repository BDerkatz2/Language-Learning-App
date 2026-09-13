# Test Requirements Installation

## Prerequisites
Ensure Python 3.9+ and pip are installed.

## Installation Steps

### Windows
```powershell
# Navigate to backend directory
cd "c:\Users\braed\OneDrive\Documents\Language Learning App\backend"

# Install test dependencies
python -m pip install -r requirements-test.txt

# Or if using a virtual environment
.\venv\Scripts\Activate.ps1
pip install -r requirements-test.txt
```

### Linux/Mac
```bash
cd backend
pip install -r requirements-test.txt
```

## Running Tests

### Unit Tests
```bash
pytest tests/unit/ -v --cov=app
```

### Integration Tests
```bash
pytest tests/integration/ -v
```

### Load Tests (Locust)
```bash
# Start Locust web UI
locust -f tests/load/locustfile.py --host=http://localhost:8000

# Or run headless
locust -f tests/load/locustfile.py --host=http://localhost:8000 --headless -u 100 -r 10 -t 5m
```
Parameters:
- `-u 100`: 100 concurrent users
- `-r 10`: Spawn rate of 10 users/second
- `-t 5m`: Run for 5 minutes

### E2E Tests (Playwright)
```bash
# Install Playwright browsers first
playwright install

# Run E2E tests
pytest tests/e2e/ -v -m e2e
```

### Audio Validation Tests
```bash
pytest tests/validation/ -v
```

### Run All Tests
```bash
# Windows
.\run_tests.ps1

# Linux/Mac
chmod +x run_tests.sh
./run_tests.sh
```

## Coverage Report
After running tests with coverage:
```bash
# Generate HTML report
coverage html

# View report
# Windows: start htmlcov\index.html
# Linux/Mac: open htmlcov/index.html
```

## Troubleshooting

### Locust not found
```bash
pip install locust
```

### Playwright not found
```bash
pip install playwright
playwright install
```

### Database connection issues
Update `TEST_DATABASE_URL` in `tests/conftest.py` with your test database credentials.

### Import errors
```bash
pip install -e .  # Install package in editable mode
```
