#!/usr/bin/env python3
"""
Script to build all ChordMaster release formats at once.

This script creates multiple release archives (zip and tar.gz) for distribution.
"""

import subprocess
import sys
import os
from pathlib import Path


def build_all_formats():
    """Build all release formats."""
    print("🎵 Building all ChordMaster release formats...")
    
    formats = ["zip", "tar.gz"]
    
    for fmt in formats:
        print(f"\n📦 Building {fmt} format...")
        
        # Run the build script for each format
        result = subprocess.run([
            sys.executable, "build_release.py",
            "--format", fmt,
            "--output-dir", "dist"
        ])
        
        if result.returncode != 0:
            print(f"❌ Failed to build {fmt} format")
            return False
        else:
            print(f"✅ Successfully built {fmt} format")
    
    print(f"\n🎉 All release formats built successfully!")
    print(f"   Check the 'dist' directory for your archives")
    
    # List all created files
    dist_dir = Path("dist")
    if dist_dir.exists():
        print("\nCreated files:")
        for file in dist_dir.iterdir():
            if file.is_file():
                size_mb = file.stat().st_size / (1024 * 1024)
                print(f"   {file.name} ({size_mb:.2f} MB)")
    
    return True


if __name__ == "__main__":
    success = build_all_formats()
    if not success:
        sys.exit(1)