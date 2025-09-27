#!/usr/bin/env python3
"""
Build script for creating ChordMaster distributable release archives.

This script creates a distributable archive containing all necessary files
for ChordMaster, including source code, configuration, documentation,
and setup files.
"""

import os
import sys
import shutil
import zipfile
import tarfile
import json
import subprocess
from pathlib import Path
from datetime import datetime


def get_project_version():
    """Extract version from the project if available, otherwise use a default."""
    # Look for version in a potential version file or use a default
    version_file = Path("chordmaster/__init__.py")
    if version_file.exists():
        with open(version_file, 'r', encoding='utf-8') as f:
            content = f.read()
            # Simple version extraction if present
            import re
            version_match = re.search(r"__version__\s+=\s+['\"]([^'\"]*)['\"]", content)
            if version_match:
                return version_match.group(1)
    
    # Default version if not found
    return "1.0"


def create_release_archive(output_dir="dist", archive_format="zip", include_gui=True, include_dev=False):
    """
    Create a distributable release archive for ChordMaster.
    
    Args:
        output_dir (str): Directory to place the release archive
        archive_format (str): Format of the archive ('zip' or 'tar.gz')
        include_gui (bool): Whether to include GUI components
        include_dev (bool): Whether to include development files
    """
    # Create output directory if it doesn't exist
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    # Get current version and timestamp
    version = get_project_version()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"chordmaster-v{version}_{timestamp}.{archive_format}"
    archive_path = output_path / archive_name
    
    # Define files and directories to include in the release
    include_patterns = [
        # Core application
        "chordmaster/",
        
        # Setup and installation
        "setup/",
        "quickstart/",
        
        # Documentation
        "docs/",
        "README.md",
        
        # Main scripts
        "analysis_script.py",
        "batch_generator.py",
        "chord_progression_generator_fixed.py",
        "fix_syntax.py",
        "midi_analysis_script.py",
        "midi_integrity_audit.py",
        "midi_vector_database.py",
        "midi_vectorizer.py",
        "simple_gui_fixed.py",
        "test_midi_vector_database.py",
        "test_vectorizer.py",
        "validate_midi_pipeline.py",
        "vectorization_example.py",
        "architecture_design.md",
        "midi_audit_report.md",
    ]
    
    # Add development files if requested
    if include_dev:
        include_patterns.extend([
            "tests/",
            "chordmaster/__pycache__/",
            "setup/__pycache__/",
        ])
    
    # Create a temporary directory for building the release
    temp_dir = Path("temp_release")
    if temp_dir.exists():
        shutil.rmtree(temp_dir)
    temp_dir.mkdir()
    
    print(f"Building ChordMaster v{version} release archive...")
    
    try:
        # Copy all necessary files to temp directory
        for pattern in include_patterns:
            source_path = Path(pattern.rstrip('/'))
            dest_path = temp_dir / source_path.name
            
            if source_path.exists():
                if source_path.is_dir():
                    print(f"  Copying directory: {source_path}")
                    shutil.copytree(source_path, dest_path, dirs_exist_ok=True)
                else:
                    print(f"  Copying file: {source_path}")
                    shutil.copy2(source_path, dest_path)
            else:
                print(f"  Warning: {source_path} not found, skipping...")
        
        # Create the archive
        print(f"Creating archive: {archive_path}")
        
        if archive_format == "zip":
            with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        file_path = Path(root) / file
                        arc_path = file_path.relative_to(temp_dir)
                        zipf.write(file_path, arc_path)
        elif archive_format == "tar.gz":
            with tarfile.open(archive_path, "w:gz") as tar:
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        file_path = Path(root) / file
                        arc_path = file_path.relative_to(temp_dir)
                        tar.add(file_path, arcname=arc_path)
        else:
            raise ValueError(f"Unsupported archive format: {archive_format}")
        
        print(f"✅ Release archive created successfully: {archive_path}")
        print(f"   Size: {archive_path.stat().st_size} bytes")
        
        # Clean up temp directory
        shutil.rmtree(temp_dir)
        
        return archive_path
        
    except Exception as e:
        # Clean up on error
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
        if archive_path.exists():
            archive_path.unlink()
        raise e


def create_release_info(archive_path, version):
    """Create a release information file."""
    release_info = {
        "version": version,
        "build_timestamp": datetime.now().isoformat(),
        "archive_path": str(archive_path),
        "archive_size": archive_path.stat().st_size,
        "platform": sys.platform,
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "build_command": " ".join(sys.argv)
    }
    
    info_path = archive_path.with_suffix(archive_path.suffix + ".json")
    with open(info_path, 'w', encoding='utf-8') as f:
        json.dump(release_info, f, indent=2)
    
    print(f"📄 Release info saved to: {info_path}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Build ChordMaster release archive")
    parser.add_argument("--output-dir", "-o", default="dist", help="Output directory for the archive")
    parser.add_argument("--format", "-f", choices=["zip", "tar.gz"], default="zip", 
                       help="Archive format (default: zip)")
    parser.add_argument("--include-gui", action="store_true", default=True, 
                       help="Include GUI components (default: True)")
    parser.add_argument("--include-dev", action="store_true", default=False, 
                       help="Include development files")
    parser.add_argument("--version", action="store_true", 
                       help="Show project version and exit")
    
    args = parser.parse_args()
    
    if args.version:
        print(get_project_version())
        return
    
    try:
        archive_path = create_release_archive(
            output_dir=args.output_dir,
            archive_format=args.format,
            include_gui=args.include_gui,
            include_dev=args.include_dev
        )
        
        version = get_project_version()
        create_release_info(archive_path, version)
        
        print(f"\n🎉 ChordMaster release build completed successfully!")
        print(f"   Archive: {archive_path}")
        print(f"   Version: {version}")
        
    except Exception as e:
        print(f"❌ Error building release: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()