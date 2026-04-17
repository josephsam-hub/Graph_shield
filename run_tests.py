#!/usr/bin/env python3
# run_tests.py - Comprehensive test runner for GraphShield

import subprocess
import sys
import time
import requests
import json
from pathlib import Path

def run_command(cmd, description):
    """Run a command and handle errors"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=Path(__file__).parent)
        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
            return True
        else:
            print(f"❌ {description} failed with return code {result.returncode}")
            print(f"Error output: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ {description} failed with exception: {e}")
        return False

def check_service_health():
    """Check if all services are healthy"""
    services = {
        "Frontend": "http://localhost:3000",
        "Backend API": "http://localhost:8000/health",
        "Neo4j": "http://localhost:7474",
        "Redis": "http://localhost:6379"
    }
    
    all_healthy = True
    for name, url in services.items():
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {name}: Healthy")
            else:
                print(f"❌ {name}: Unhealthy (Status: {response.status_code})")
                all_healthy = False
        except requests.exceptions.RequestException as e:
            print(f"❌ {name}: Connection failed - {e}")
            all_healthy = False
    
    return all_healthy

def run_backend_tests():
    """Run backend test suite"""
    return run_command(
        ["python", "-m", "pytest", "tests/", "-v"],
        "Backend unit and integration tests"
    )

def run_frontend_tests():
    """Run frontend tests (if available)"""
    # Check if frontend tests exist
    frontend_test_dir = Path("frontend/src/tests")
    if frontend_test_dir.exists():
        return run_command(
            ["cd", "frontend", "&&", "npm", "test"],
            "Frontend unit tests"
        )
    else:
        print("ℹ️ Frontend tests not found - skipping")
        return True

def generate_test_data():
    """Generate test data for demo purposes"""
    return run_command(
        ["cd", "backend", "&&", "python", "data/generate.py"],
        "Generate sample fraud data"
    )

def start_services():
    """Start all required services"""
    print("🚀 Starting GraphShield services...")
    
    # Start with docker-compose if available, otherwise individual services
    if run_command(["docker-compose", "--version"], "Check Docker Compose"):
        # Use docker-compose
        return run_command(
            ["docker-compose", "up", "-d"],
            "Start all services with Docker Compose"
        )
    else:
        print("⚠️ Docker Compose not available - start services individually")
        # Fallback to individual service startup
        services_started = True
        
        # Start Neo4j (check if already running)
        if not check_service_health()["Neo4j"]:
            services_started &= run_command(
                ["docker", "run", "-d", "--name", "graphshield-neo4j", "neo4j:5.15-community"],
                "Start Neo4j database"
            )
        
        # Start Redis
        if not check_service_health()["Redis"]:
            services_started &= run_command(
                ["docker", "run", "-d", "--name", "graphshield-redis", "redis:7-alpine"],
                "Start Redis cache"
            )
        
        # Start Backend
        if not check_service_health()["Backend API"]:
            services_started &= run_command(
                ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"],
                "Start FastAPI backend"
            )
        
        return services_started

def main():
    """Main test runner"""
    print("=" * 60)
    print("🛡️  GraphShield Test Runner & Development Environment")
    print("=" * 60)
    
    # Check current service status
    print("\n📊 Service Health Check:")
    check_service_health()
    
    # Interactive menu
    print("\n🎛 What would you like to do?")
    print("1. 🧪 Run all tests")
    print("2. 📦 Generate test data")
    print("3. 🚀 Start all services")
    print("4. 🔧 Backend tests only")
    print("5. 🎨 Frontend tests only")
    print("6. 📊 Service health check")
    print("7. 🚪 Exit")
    
    while True:
        try:
            choice = input("\nEnter your choice (1-7): ").strip()
            
            if choice == "1":
                print("\n🧪 Running complete test suite...")
                success = run_backend_tests()
                if run_frontend_tests():
                    print("✅ All tests completed!")
                else:
                    print("⚠️ Backend tests completed, frontend tests skipped")
                
            elif choice == "2":
                print("\n📦 Generating test fraud data...")
                generate_test_data()
                
            elif choice == "3":
                print("\n🚀 Starting all services...")
                if start_services():
                    print("✅ All services started successfully!")
                    print("\n🌐 Access GraphShield at:")
                    print("   Frontend: http://localhost:3000")
                    print("   Backend API: http://localhost:8000")
                    print("   Neo4j Browser: http://localhost:7474")
                    print("   API Docs: http://localhost:8000/docs")
                else:
                    print("❌ Some services failed to start")
                    
            elif choice == "4":
                print("\n🔧 Running backend tests only...")
                run_backend_tests()
                
            elif choice == "5":
                print("\n🎨 Running frontend tests only...")
                run_frontend_tests()
                
            elif choice == "6":
                print("\n📊 Checking service health...")
                check_service_health()
                
            elif choice == "7":
                print("\n👋 Goodbye!")
                break
                
            else:
                print("❌ Invalid choice. Please enter 1-7.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Exiting GraphShield test runner...")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            break

if __name__ == "__main__":
    main()
