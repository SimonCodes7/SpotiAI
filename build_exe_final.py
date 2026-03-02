#!/usr/bin/env python3
"""
Final build script to create a standalone executable for the Spotify Playlist Generator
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
    
    # Working PyInstaller command (based on successful debug build)
    cmd = [
        "pyinstaller",
        "--onefile",                    # Create single executable
        "--windowed",                   # No console window (GUI only)
        "--name=SpotifyPlaylistGenerator",  # Name of executable
        "--add-data=.env;.",           # Include .env file
        "--collect-all=spotipy",        # Collect all spotipy modules
        "--collect-all=openai",         # Collect all openai modules
        "--collect-all=requests",       # Collect all requests modules
        "--collect-all=dotenv",         # Collect all dotenv modules
        "--collect-all=tkinter",        # Collect all tkinter modules
        "--clean",                      # Clean cache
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
            
            print(f"\n📋 To use:")
            print(f"   1. Copy {exe_path.absolute()} to the other computer")
            print(f"   2. Double-click to run!")
            print(f"   3. The .env credentials are now embedded in the exe")
            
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
    print("🧠 Spotify Playlist Generator - Final Build Script")
    print("=" * 50)
    
    success = create_exe()
    
    if success:
        cleanup()
        print("\n🎵 Your Spotify Playlist Generator is ready!")
        print("\n📝 Instructions:")
        print("   1. The new exe contains your updated Spotify credentials")
        print("   2. Copy the exe from the 'dist' folder to the other computer")
        print("   3. No need to copy .env file - credentials are embedded")
        print("   4. Double-click the exe to run!")
    else:
        print("\n❌ Build failed. Check the errors above.")
        sys.exit(1)
