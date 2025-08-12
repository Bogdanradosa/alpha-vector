"""
Setup script for Factor Investing Platform
"""
import subprocess
import sys
import os

def create_virtual_environment():
    """Create a virtual environment if it doesn't exist"""
    if not os.path.exists('venv'):
        print("Creating virtual environment...")
        subprocess.run([sys.executable, '-m', 'venv', 'venv'])
        print("Virtual environment created successfully!")
    else:
        print("Virtual environment already exists.")

def install_requirements():
    """Install required packages"""
    print("Installing requirements...")
    if os.name == 'nt':  # Windows
        pip_path = os.path.join('venv', 'Scripts', 'pip')
    else:  # Unix/Linux/MacOS
        pip_path = os.path.join('venv', 'bin', 'pip')
    
    subprocess.run([pip_path, 'install', '-r', 'requirements.txt'])
    print("Requirements installed successfully!")

def setup_directories():
    """Create necessary directories"""
    directories = [
        'data/cache',
        'data/raw',
        'modules/data',
        'modules/factors',
        'modules/portfolio',
        'modules/backtesting',
        'modules/utils',
        'static/css',
        'static/js',
        'templates',
        'tests'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    print("Directory structure created successfully!")

def main():
    """Main setup function"""
    print("Setting up Factor Investing Platform...")
    
    # Create virtual environment
    create_virtual_environment()
    
    # Setup directories
    setup_directories()
    
    # Install requirements
    install_requirements()
    
    print("\nSetup completed successfully!")
    print("\nTo activate the virtual environment:")
    if os.name == 'nt':  # Windows
        print("  venv\\Scripts\\activate")
    else:  # Unix/Linux/MacOS
        print("  source venv/bin/activate")
    
    print("\nTo run the application:")
    print("  streamlit run app.py")

if __name__ == "__main__":
    main()
