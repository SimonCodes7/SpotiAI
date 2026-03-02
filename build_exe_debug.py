#!/usr/bin/env python3
"""
Debug build script to create a standalone executable for the Spotify Playlist Generator
This version shows console output for debugging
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
    
    print("🔨 Building Spotify Playlist Generator executable (DEBUG VERSION)...")
    print("This may take a few minutes...")
    
    # Simplified PyInstaller command for debugging
    cmd = [
        "pyinstaller",
        "--onefile",                    # Create single executable
        "--console",                    # Show console for debugging
        "--name=SpotifyPlaylistGenerator_Debug",  # Name of executable
        "--add-data=.env;.",           # Include .env file
        "--collect-all=spotipy",        # Collect all spotipy modules
        "--collect-all=openai",         # Collect all openai modules
        "--collect-all=requests",       # Collect all requests modules
        "--collect-all=dotenv",         # Collect all dotenv modules
        "--clean",                      # Clean cache
        "--noconfirm",
        main_script
    ]
    
    try:
        # Run PyInstaller
        print("Running command:", " ".join(cmd))
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Build successful!")
        print("PyInstaller output:", result.stdout)
        
        # Check if exe was created
        exe_path = Path("dist/SpotifyPlaylistGenerator_Debug.exe")
        if exe_path.exists():
            print(f"🎉 Executable created: {exe_path.absolute()}")
            print(f"📁 Size: {exe_path.stat().st_size / (1024*1024):.1f} MB")
            
            print(f"\n📋 To test:")
            print(f"   1. Run: {exe_path.absolute()}")
            print(f"   2. Check console output for errors")
            
            return True
        else:
            print("❌ Executable not found in dist folder!")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed!")
        print(f"Stdout: {e.stdout}")
        print(f"Stderr: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("🧠 Spotify Playlist Generator - Debug Build Script")
    print("=" * 50)
    
    success = create_exe()
    
    if success:
        print("\n🎵 Debug executable is ready!")
    else:
        print("\n❌ Build failed. Check the errors above.")
        sys.exit(1)
