"""
JANI Quick Installer
Run this script first to set up everything automatically
"""

import subprocess
import sys
import os
import json
from pathlib import Path

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def install_package(package):
    """Install a Python package"""
    try:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])
        print(f"✓ {package} installed")
        return True
    except:
        print(f"✗ Failed to install {package}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("✗ Python 3.8+ required. You have:", sys.version)
        return False
    print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
    return True

def create_config():
    """Create initial configuration file"""
    config = {
        "openai_api_key": "",
        "wake_word": "hey jani",
        "voice_rate": 160,
        "voice_volume": 0.9,
        "voice_gender": "male",
        "contacts": {
            "sumit": {
                "whatsapp": "Sumit Kumar",
                "phone": "+911234567890",
                "email": "sumit@example.com"
            }
        },
        "apps": {
            "chrome": "Google Chrome",
            "vscode": "Visual Studio Code",
            "notepad": "Notepad",
            "excel": "Microsoft Excel"
        },
        "folders": {
            "downloads": str(Path.home() / "Downloads"),
            "documents": str(Path.home() / "Documents"),
            "desktop": str(Path.home() / "Desktop")
        },
        "file_categories": {
            "documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx"],
            "images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg"],
            "videos": [".mp4", ".avi", ".mkv", ".mov"],
            "audio": [".mp3", ".wav", ".flac"],
            "code": [".py", ".js", ".html", ".css", ".java", ".cpp"],
            "archives": [".zip", ".rar", ".7z", ".tar"]
        },
        "screenshot_folder": str(Path.home() / "Pictures" / "Screenshots"),
        "auto_organize": True
    }
    
    with open("jani_config.json", "w") as f:
        json.dump(config, f, indent=4)
    
    print("✓ Configuration file created")

def main():
    print_header("JANI Installation")
    
    # Step 1: Check Python
    print("\n[1/5] Checking Python version...")
    if not check_python_version():
        input("Press Enter to exit...")
        return
    
    # Step 2: Install required packages
    print("\n[2/5] Installing required packages...")
    packages = [
        "openai",
        "SpeechRecognition",
        "pyttsx3",
        "pyautogui",
        "pyperclip",
        "Pillow",
        "pywin32"
    ]
    
    failed = []
    for package in packages:
        if not install_package(package):
            failed.append(package)
    
    # Step 3: Install PyAudio (special handling)
    print("\n[3/5] Installing PyAudio (microphone support)...")
    try:
        if sys.platform == "win32":
            print("Installing pipwin...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pipwin", "-q"])
            print("Installing PyAudio via pipwin...")
            subprocess.check_call([sys.executable, "-m", "pipwin", "install", "pyaudio", "-q"])
        else:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyaudio", "-q"])
        print("✓ PyAudio installed")
    except:
        print("✗ PyAudio installation failed")
        print("\nManual installation:")
        print("  Run: pip install pipwin")
        print("  Then: pipwin install pyaudio")
        failed.append("pyaudio")
    
    # Step 4: Create config file
    print("\n[4/5] Creating configuration...")
    if not os.path.exists("jani_config.json"):
        create_config()
    else:
        print("✓ Configuration file already exists")
    
    # Step 5: API Key setup
    print("\n[5/5] API Key Configuration")
    print("\nTo use JANI, you need an OpenAI API key:")
    print("1. Visit: https://platform.openai.com/api-keys")
    print("2. Sign up or log in")
    print("3. Create a new API key")
    print("4. Copy the key (starts with sk-)")
    
    api_key = input("\nPaste your API key here (or press Enter to skip): ").strip()
    
    if api_key:
        with open("jani_config.json", "r") as f:
            config = json.load(f)
        
        config["openai_api_key"] = api_key
        
        with open("jani_config.json", "w") as f:
            json.dump(config, f, indent=4)
        
        print("✓ API key saved")
    else:
        print("⚠ You can add your API key later in jani_config.json")
    
    # Final summary
    print_header("Installation Complete!")
    
    if failed:
        print("\n⚠ Some packages failed to install:")
        for package in failed:
            print(f"  - {package}")
        print("\nYou can install them manually later with:")
        print("  pip install <package_name>")
    
    print("\n✓ JANI is ready to use!")
    print("\nNext steps:")
    print("1. Edit jani_config.json to add your OpenAI API key (if you skipped)")
    print("2. Add your contacts to jani_config.json")
    print("3. Run: python jani.py")
    print("4. Choose GUI mode (option 1)")
    
    print("\nQuick test commands:")
    print("  'Hey Jani, open Chrome'")
    print("  'Hey Jani, take a screenshot'")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()

"""