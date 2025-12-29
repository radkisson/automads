#!/usr/bin/env python3
"""
Health check script for automads
Tests the Selenium connection and environment setup
"""

import os
import sys
import time
import requests
from pathlib import Path

def check_selenium_health(selenium_url="http://selenium:4444"):
    """Check if Selenium server is healthy"""
    try:
        response = requests.get(f"{selenium_url}/wd/hub/status", timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get("value", {}).get("ready", False)
    except Exception as e:
        print(f"Error checking Selenium health: {e}")
    return False

def check_environment():
    """Check if required environment variables are set"""
    required_vars = ["UDEC_USERNAME", "UDEC_PASSWORD"]
    missing = [var for var in required_vars if not os.environ.get(var)]
    return missing

def main():
    print("🏥 Running automads health check...\n")
    
    # Check if .env file exists
    env_file = Path(".env")
    if env_file.exists():
        print("✅ .env file found")
        # Load .env if python-dotenv is available
        try:
            from dotenv import load_dotenv
            load_dotenv()
            print("✅ .env file loaded")
        except ImportError:
            print("⚠️  python-dotenv not available, using system environment only")
    else:
        print("⚠️  .env file not found - using system environment variables")
    
    # Check environment variables
    missing_vars = check_environment()
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("   Please set these in your .env file or environment")
        return 1
    else:
        print("✅ Required environment variables are set")
    
    # Check Selenium connection
    selenium_url = os.environ.get("SELENIUM_URL", "http://selenium:4444")
    print(f"\n🔗 Checking Selenium connection at {selenium_url}...")
    
    max_retries = 3
    for attempt in range(max_retries):
        if check_selenium_health(selenium_url):
            print("✅ Selenium server is healthy and ready")
            break
        else:
            if attempt < max_retries - 1:
                print(f"⏳ Selenium not ready, retrying in 5 seconds... (attempt {attempt + 1}/{max_retries})")
                time.sleep(5)
            else:
                print("❌ Selenium server is not accessible")
                print("   Try: docker compose up -d selenium")
                return 1
    
    # Test basic automation setup
    print("\n🧪 Testing automation setup...")
    try:
        from main import Config, setup_logging
        config = Config()
        config.validate()
        logger = setup_logging(config.log_level)
        print("✅ Automation setup is functional")
    except Exception as e:
        print(f"❌ Automation setup failed: {e}")
        return 1
    
    print("\n🎉 Health check passed! The system is ready to run automation.")
    return 0

if __name__ == "__main__":
    sys.exit(main())