#!/usr/bin/env python3
"""
Build script to create a standalone executable for the Spotify Playlist Generator
"""

import os
import sys
import subprocess
from pathlib import Path

def create_exe():
    """Create the executable using PyInstaller"""
    
    # Define the main script
    main_script = "smart_playlist_generator.py"
    
    # Check if main script exists
    if not os.path.exists(main_script):
        print(f"❌ Error: {main_script} not found!")
        return False
    
    # Check if .env file exists
    if not os.path.exists(".env"):
        print("⚠️  Warning: .env file not found! Make sure to have your Spotify credentials.")
    
    print("🔨 Building Spotify Playlist Generator executable...")
    print("This may take a few minutes...")
    
    # PyInstaller command with comprehensive dependency collection
    cmd = [
        "pyinstaller",
        "--onefile",                    # Create single executable
        "--windowed",                   # No console window (GUI only)
        "--name=SpotifyPlaylistGenerator",  # Name of executable
        "--icon=NONE",                  # No icon for now
        "--add-data=.env;.",           # Include .env file
        
        # Core Python modules
        "--hidden-import=tkinter",
        "--hidden-import=tkinter.ttk",
        "--hidden-import=json",
        "--hidden-import=threading",
        "--hidden-import=typing",
        "--hidden-import=re",
        "--hidden-import=time",
        "--hidden-import=os",
        "--hidden-import=sys",
        
        # Spotipy and related
        "--hidden-import=spotipy",
        "--hidden-import=spotipy.oauth2",
        "--hidden-import=spotipy.client",
        "--hidden-import=spotipy.util",
        "--collect-all=spotipy",
        
        # OpenAI
        "--hidden-import=openai", 
        "--collect-all=openai",
        
        # HTTP/Network libraries
        "--hidden-import=requests",
        "--hidden-import=urllib3",
        "--hidden-import=urllib",
        "--hidden-import=http",
        "--hidden-import=ssl",
        "--collect-all=requests",
        "--collect-all=urllib3",
        
        # Environment and configuration
        "--hidden-import=dotenv",
        "--hidden-import=python_dotenv",
        "--collect-all=dotenv",
        
        # Common dependencies
        "--hidden-import=six",
        "--hidden-import=certifi",
        "--hidden-import=charset_normalizer",
        "--hidden-import=idna",
        
        # Local modules
        "--hidden-import=spotify_client",
        "--hidden-import=ai_generator",
        "--hidden-import=chatbot",
        "--hidden-import=main",
        
        # Clean and build
        "--clean",
        "--noconfirm",
        main_script
    ]
    
    try:
        # Run PyInstaller
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Build successful!")
        
        # Check if exe was created
        exe_path = Path("dist/SpotifyPlaylistGenerator.exe")
        if exe_path.exists():
            print(f"🎉 Executable created: {exe_path.absolute()}")
            print(f"📁 Size: {exe_path.stat().st_size / (1024*1024):.1f} MB")
            
            # Create desktop shortcut info
            desktop_path = Path.home() / "Desktop"
            print(f"\n📋 To use:")
            print(f"   1. Copy {exe_path.absolute()} to your Desktop")
            print(f"   2. Double-click to run!")
            print(f"   3. Make sure your .env file is in the same folder as the .exe")
            
            return True
        else:
            print("❌ Executable not found in dist folder!")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed!")
        print(f"Error: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def cleanup():
    """Clean up build artifacts"""
    import shutil
    
    print("\n🧹 Cleaning up build files...")
    
    # Remove build directory
    if os.path.exists("build"):
        shutil.rmtree("build")
        print("   Removed build/ directory")
    
    # Remove spec file
    spec_file = "SpotifyPlaylistGenerator.spec"
    if os.path.exists(spec_file):
        os.remove(spec_file)
        print(f"   Removed {spec_file}")
    
    print("✅ Cleanup complete!")

if __name__ == "__main__":
    print("🧠 Spotify Playlist Generator - Build Script")
    print("=" * 50)
    
    success = create_exe()
    
    if success:
        cleanup()
        print("\n🎵 Your Spotify Playlist Generator is ready!")
    else:
        print("\n❌ Build failed. Check the errors above.")
        sys.exit(1)
