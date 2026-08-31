"""
Monitoring and logging setup validation script

This script validates that the monitoring and logging system is properly configured.

Usage:
    python scripts/validate_monitoring.py
"""

import os
import sys
from pathlib import Path
import logging

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'


def print_section(title: str):
    """Print a section header"""
    print(f"\n{BLUE}{'=' * 70}")
    print(f"{title}")
    print(f"{'=' * 70}{RESET}\n")


def print_success(message: str):
    """Print success message"""
    print(f"{GREEN}✓{RESET} {message}")


def print_error(message: str):
    """Print error message"""
    print(f"{RED}✗{RESET} {message}")


def print_warning(message: str):
    """Print warning message"""
    print(f"{YELLOW}⚠{RESET} {message}")


def check_environment_variables():
    """Check if monitoring environment variables are configured"""
    print_section("1. Environment Variables")
    
    checks_passed = 0
    checks_total = 0
    
    # Required variables
    required_vars = {
        "LOG_LEVEL": "INFO",
        "ENVIRONMENT": "development",
    }
    
    # Optional but recommended
    optional_vars = {
        "SENTRY_DSN": None,
        "ENABLE_METRICS": "true",
        "DEBUG": "true",
    }
    
    # Check required variables
    for var_name, default_value in required_vars.items():
        checks_total += 1
        value = os.getenv(var_name)
        if value:
            print_success(f"{var_name}={value}")
            checks_passed += 1
        else:
            if default_value:
                print_warning(f"{var_name} not set (will use default: {default_value})")
                checks_passed += 1
            else:
                print_error(f"{var_name} not set")
    
    # Check optional variables
    for var_name, default_value in optional_vars.items():
        checks_total += 1
        value = os.getenv(var_name)
        if value:
            print_success(f"{var_name}={value[:50]}{'...' if len(value) > 50 else ''}")
            checks_passed += 1
        else:
            if var_name == "SENTRY_DSN":
                print_warning(f"{var_name} not set (error tracking disabled)")
            else:
                print_warning(f"{var_name} not set (will use default: {default_value})")
            checks_passed += 1
    
    return checks_passed, checks_total


def check_log_directory():
    """Check if log directory exists and is writable"""
    print_section("2. Log Directory")
    
    log_dir = Path("logs")
    
    if not log_dir.exists():
        print_warning("Log directory doesn't exist, will be created on startup")
        try:
            log_dir.mkdir(exist_ok=True)
            print_success("Created log directory")
            return 1, 1
        except Exception as e:
            print_error(f"Failed to create log directory: {e}")
            return 0, 1
    
    print_success(f"Log directory exists: {log_dir.absolute()}")
    
    # Check if writable
    test_file = log_dir / ".test_write"
    try:
        test_file.write_text("test")
        test_file.unlink()
        print_success("Log directory is writable")
        return 2, 2
    except Exception as e:
        print_error(f"Log directory is not writable: {e}")
        return 1, 2


def check_logging_module():
    """Check if logging configuration can be imported"""
    print_section("3. Logging Configuration")
    
    try:
        from app.core.logging_config import setup_logging, LogContext, JSONFormatter
        print_success("Logging configuration module imported successfully")
        
        # Test JSONFormatter
        formatter = JSONFormatter()
        print_success("JSONFormatter instantiated successfully")
        
        # Test LogContext
        with LogContext(test_key="test_value"):
            pass
        print_success("LogContext works correctly")
        
        return 3, 3
    except Exception as e:
        print_error(f"Failed to import logging configuration: {e}")
        return 0, 3


def check_monitoring_module():
    """Check if monitoring module can be imported"""
    print_section("4. Monitoring Module")
    
    try:
        from app.core.monitoring import (
            RequestLoggingMiddleware,
            get_system_metrics,
            track_performance
        )
        print_success("Monitoring module imported successfully")
        
        # Test system metrics
        try:
            metrics = get_system_metrics()
            print_success(f"System metrics collected: CPU={metrics['cpu']['percent']}%, "
                         f"Memory={metrics['memory']['used_percent']}%")
        except Exception as e:
            print_warning(f"Could not collect system metrics: {e}")
        
        return 3, 3
    except Exception as e:
        print_error(f"Failed to import monitoring module: {e}")
        import traceback
        traceback.print_exc()
        return 0, 3


def check_prometheus():
    """Check if Prometheus client is available"""
    print_section("5. Prometheus Client")
    
    try:
        from prometheus_client import Counter, Histogram, Gauge, generate_latest
        print_success("Prometheus client imported successfully")
        
        # Test metric creation
        test_counter = Counter('test_counter', 'Test counter')
        test_counter.inc()
        print_success("Can create and increment counters")
        
        # Test metric generation
        metrics = generate_latest()
        print_success("Can generate Prometheus metrics")
        
        return 3, 3
    except Exception as e:
        print_error(f"Prometheus client not available: {e}")
        print_warning("Install with: pip install prometheus-client==0.19.0")
        return 0, 3


def check_sentry():
    """Check if Sentry SDK is available"""
    print_section("6. Sentry SDK")
    
    try:
        import sentry_sdk
        print_success("Sentry SDK imported successfully")
        
        sentry_dsn = os.getenv("SENTRY_DSN")
        if sentry_dsn:
            print_success("Sentry DSN configured")
            print_warning("Note: Sentry will be initialized when the app starts")
        else:
            print_warning("Sentry DSN not configured (error tracking disabled)")
        
        return 2, 2
    except Exception as e:
        print_error(f"Sentry SDK not available: {e}")
        print_warning("Install with: pip install sentry-sdk[fastapi]==1.40.0")
        return 0, 2


def check_health_endpoints():
    """Check if health check module can be imported"""
    print_section("7. Health Check Endpoints")
    
    try:
        from app.api.health import router
        print_success("Health check router imported successfully")
        
        # List endpoints
        endpoints = [route.path for route in router.routes]
        print_success(f"Health check endpoints available: {', '.join(endpoints)}")
        
        return 2, 2
    except Exception as e:
        print_error(f"Failed to import health check module: {e}")
        import traceback
        traceback.print_exc()
        return 0, 2


def check_dependencies():
    """Check if all monitoring dependencies are installed"""
    print_section("8. Dependencies")
    
    dependencies = {
        "prometheus-client": "prometheus_client",
        "sentry-sdk": "sentry_sdk",
        "python-json-logger": "pythonjsonlogger",
        "psutil": "psutil",
    }
    
    checks_passed = 0
    checks_total = len(dependencies)
    
    for package_name, import_name in dependencies.items():
        try:
            __import__(import_name)
            print_success(f"{package_name} is installed")
            checks_passed += 1
        except ImportError:
            print_error(f"{package_name} is not installed")
            print_warning(f"Install with: pip install {package_name}")
    
    return checks_passed, checks_total


def main():
    """Run all monitoring validation checks"""
    print(f"\n{BLUE}{'=' * 70}")
    print("Language Learning App - Monitoring & Logging Validation")
    print(f"{'=' * 70}{RESET}\n")
    
    total_passed = 0
    total_checks = 0
    
    # Run all checks
    checks = [
        ("Environment Variables", check_environment_variables),
        ("Log Directory", check_log_directory),
        ("Logging Configuration", check_logging_module),
        ("Monitoring Module", check_monitoring_module),
        ("Prometheus Client", check_prometheus),
        ("Sentry SDK", check_sentry),
        ("Health Check Endpoints", check_health_endpoints),
        ("Dependencies", check_dependencies),
    ]
    
    for check_name, check_func in checks:
        try:
            passed, total = check_func()
            total_passed += passed
            total_checks += total
        except Exception as e:
            print_error(f"Check failed with exception: {e}")
            import traceback
            traceback.print_exc()
    
    # Print summary
    print_section("Summary")
    
    percentage = (total_passed / total_checks * 100) if total_checks > 0 else 0
    
    if percentage == 100:
        print(f"{GREEN}✓ All checks passed! ({total_passed}/{total_checks}){RESET}")
        print("\nYour monitoring and logging system is properly configured.")
        print("\nNext steps:")
        print("1. Start the application: docker-compose up")
        print("2. View logs: tail -f backend/logs/app.log")
        print("3. Check health: curl http://localhost:8000/health/detailed")
        print("4. View metrics: curl http://localhost:8000/metrics")
        return 0
    elif percentage >= 75:
        print(f"{YELLOW}⚠ Most checks passed ({total_passed}/{total_checks}){RESET}")
        print("\nYour monitoring system is mostly configured but has some warnings.")
        print("Review the warnings above and address any critical issues.")
        return 0
    else:
        print(f"{RED}✗ Some checks failed ({total_passed}/{total_checks}){RESET}")
        print("\nYour monitoring system needs attention. Please:")
        print("1. Review the errors above")
        print("2. Install missing dependencies: pip install -r requirements.txt")
        print("3. Configure environment variables: cp .env.example .env")
        print("4. Run this script again to verify")
        return 1


if __name__ == "__main__":
    sys.exit(main())
