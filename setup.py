#!/usr/bin/env python3
"""
Setup and initialization script for Zimbabwe Cadastral Database System
"""

import os
import sys
import argparse
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def create_directories():
    """Create necessary directories"""
    directories = [
        'data/uploads',
        'data/exports', 
        'data/reports',
        'logs'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"Created directory: {directory}")

def check_dependencies():
    """Check if all dependencies are installed"""
    required_packages = [
        'streamlit', 'pandas', 'numpy', 'psycopg2-binary', 
        'sqlalchemy', 'geoalchemy2', 'geopandas', 'folium',
        'streamlit-folium', 'plotly', 'shapely'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("Missing dependencies:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\nHint: Run: pip install -r requirements.txt")
        return False
    else:
        print("All dependencies are installed")
        return True

def check_environment():
    """Check environment configuration"""
    if os.path.exists('.env'):
        print("Environment file (.env) found")
        return True
    else:
        print("Environment file (.env) not found")
        print("Hint: Copy .env.example to .env and update database settings")
        return False

def main():
    parser = argparse.ArgumentParser(description='Setup Zimbabwe Cadastral Database System')
    parser.add_argument('--check-deps', action='store_true', help='Check dependencies')
    parser.add_argument('--full-setup', action='store_true', help='Run full setup')
    
    args = parser.parse_args()
    
    print("Zimbabwe Cadastral Database System - Setup")
    print("=" * 50)
    
    if args.full_setup or not any(vars(args).values()):
        print("\nCreating directories...")
        create_directories()
        
        print("\nChecking dependencies...")
        deps_ok = check_dependencies()
        
        print("\nChecking environment...")
        env_ok = check_environment()
        
        print("\n" + "=" * 50)
        print("Setup complete")
        
        if deps_ok and env_ok:
            print("\nReady to run:")
            print("   streamlit run app.py")
        else:
            print("\nPlease fix the issues above before running the application")
    
    if args.check_deps:
        check_dependencies()

if __name__ == "__main__":
    main()