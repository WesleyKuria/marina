import subprocess
import os

def install_dependencies(requirements_file):
    """Install Python dependencies from a requirements.txt file."""
    if not os.path.exists(requirements_file):
        print(f"Requirements file not found: {requirements_file}")
        return
    
    try:
        print("Installing dependencies...")
        subprocess.check_call(["pip", "install", "-r", requirements_file])
        print("Dependencies installed successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Error: Failed to install dependencies.\n{e}")

if __name__ == "__main__":
    requirements_file = "requirements.txt"  # Path to requirements.txt file
    install_dependencies(requirements_file)
