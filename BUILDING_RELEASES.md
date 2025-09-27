# Building ChordMaster Release Archives

This document explains how to create distributable release archives for ChordMaster.

## Build Scripts

### Python Build Script (`build_release.py`)

The main build script is a cross-platform Python script that can create release archives in different formats.

#### Usage

```bash
# Basic usage (creates a zip archive)
python build_release.py

# Create a tar.gz archive
python build_release.py --format tar.gz

# Specify output directory
python build_release.py --output-dir my_dist

# Include development files
python build_release.py --include-dev

# Show version only
python build_release.py --version
```

#### Options

- `--output-dir` or `-o`: Directory to place the release archive (default: `dist`)
- `--format`: Archive format (`zip` or `tar.gz`, default: `zip`)
- `--include-gui`: Include GUI components (default: True)
- `--include-dev`: Include development files (default: False)
- `--version`: Show project version and exit

### Batch Script (`build_release.bat`)

A Windows batch script for creating release archives on Windows systems.

#### Usage

```batch
REM Basic usage (creates a zip archive)
build_release.bat

REM Create a tar.gz archive
build_release.bat tar.gz

REM Include development files
build_release.bat zip --include-dev

REM Specify output directory
build_release.bat zip --output-dir my_dist
```

### Build All Formats Script (`build_all_releases.py`)

A convenience script that builds all supported archive formats at once.

#### Usage

```bash
# Build all formats (zip and tar.gz)
python build_all_releases.py
```

## Release Contents

The release archive includes:

- Core ChordMaster application (`chordmaster/` directory)
- Setup and installation scripts (`setup/` directory)
- Quickstart examples (`quickstart/` directory)
- Documentation (`docs/` directory)
- Main scripts and utilities
- Configuration files
- Requirements files

## Archive Information

Each build creates both the archive file and a JSON metadata file containing:
- Version information
- Build timestamp
- Archive size
- Platform information
- Python version used for building

## Requirements

- Python 3.8 or higher
- For tar.gz format on Windows: Windows 10+ or Git for Windows (which includes tar)

## Distribution

The created archives are placed in the `dist/` directory and are ready for distribution.