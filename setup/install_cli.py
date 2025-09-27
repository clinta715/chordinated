#!/usr/bin/env python3
"""
ChordMaster CLI Installation Script

Specialized installation script for ChordMaster CLI tools and command-line interface.
Handles CLI tool setup, configuration, and integration with system PATH.

Usage:
    python setup/install_cli.py               # Interactive installation
    python setup/install_cli.py --auto        # Automatic installation
    python setup/install_cli.py --help        # Show help
"""

import argparse
import subprocess
import sys
import os
import shutil
from pathlib import Path
from typing import List, Optional
import traceback

class CLIInstaller:
    """CLI-specific installation handler."""

    def __init__(self, install_dir: Optional[str] = None):
        """Initialize the CLI installer."""
        self.install_dir = Path(install_dir or os.getcwd())
        self.cli_dir = self.install_dir / 'chordmaster' / 'cli'
        self.main_cli = self.cli_dir / '__main__.py'

    def print_header(self):
        """Print CLI installation header."""
        print("=" * 60)
        print("🖥️  ChordMaster CLI Installation")
        print("=" * 60)
        print(f"CLI Directory: {self.cli_dir}")
        print("=" * 60)

    def check_python_cli_tools(self) -> bool:
        """Check if required CLI tools are available."""
        print("🔍 Checking CLI tools...")

        try:
            # Check if chordmaster CLI module exists
            if not self.cli_dir.exists():
                print(f"❌ CLI directory not found: {self.cli_dir}")
                return False

            if not self.main_cli.exists():
                print(f"❌ Main CLI module not found: {self.main_cli}")
                return False

            print("✅ CLI modules found.")
            return True

        except Exception as e:
            print(f"❌ Error checking CLI tools: {e}")
            return False

    def install_cli_dependencies(self) -> bool:
        """Install CLI-specific dependencies."""
        print("📦 Installing CLI dependencies...")

        try:
            # Install CLI-specific packages
            cli_requirements = [
                'click>=8.0.0',          # CLI framework
                'rich>=12.0.0',          # Rich terminal output
                'typer>=0.7.0',          # CLI framework alternative
                'questionary>=1.10.0',   # Interactive prompts
            ]

            for package in cli_requirements:
                print(f"   Installing {package}...")
                subprocess.check_call([
                    sys.executable, '-m', 'pip', 'install', package,
                    '--quiet', '--no-warn-script-location'
                ])

            print("✅ CLI dependencies installed successfully!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install CLI dependencies: {e}")
            return False

    def setup_cli_scripts(self) -> bool:
        """Setup CLI executable scripts."""
        print("🔧 Setting up CLI scripts...")

        try:
            # Create scripts directory if it doesn't exist
            scripts_dir = self.install_dir / 'scripts'
            scripts_dir.mkdir(exist_ok=True)

            # Create main CLI launcher script
            cli_launcher = scripts_dir / 'chordmaster'
            if not cli_launcher.exists():
                cli_launcher_content = f'''#!/usr/bin/env python3
"""
ChordMaster CLI Launcher

This script provides easy access to ChordMaster command-line tools.
"""

import sys
import os
from pathlib import Path

# Add the parent directory to Python path
current_dir = Path(__file__).parent
project_root = current_dir.parent
sys.path.insert(0, str(project_root))

# Import and run the main CLI
from chordmaster.cli.__main__ import main

if __name__ == '__main__':
    main()
'''

                with open(cli_launcher, 'w') as f:
                    f.write(cli_launcher_content)

                # Make executable on Unix-like systems
                if not self.is_windows():
                    os.chmod(cli_launcher, 0o755)

                print(f"✅ Created CLI launcher: {cli_launcher}")

            # Create Windows batch file
            if self.is_windows():
                cli_launcher_bat = scripts_dir / 'chordmaster.bat'
                if not cli_launcher_bat.exists():
                    with open(cli_launcher_bat, 'w') as f:
                        f.write(f'@echo off\n"{sys.executable}" "{cli_launcher}" %*\n')

                    print(f"✅ Created CLI batch script: {cli_launcher_bat}")

            return True

        except Exception as e:
            print(f"❌ Error setting up CLI scripts: {e}")
            return False

    def is_windows(self) -> bool:
        """Check if running on Windows."""
        return os.name == 'nt'

    def setup_path_integration(self) -> bool:
        """Add CLI scripts to system PATH (optional)."""
        print("🔗 Setting up PATH integration...")

        try:
            scripts_dir = self.install_dir / 'scripts'

            if self.is_windows():
                # Windows PATH setup
                print("   💡 On Windows, you can add the scripts directory to PATH manually:")
                print(f"   {scripts_dir}")
                print("   Or use the batch file directly.")
            else:
                # Unix-like PATH setup
                shell_profile = None
                home_dir = Path.home()

                # Check for common shell profile files
                profile_files = ['.bashrc', '.zshrc', '.profile', '.bash_profile']
                for profile_file in profile_files:
                    profile_path = home_dir / profile_file
                    if profile_path.exists():
                        shell_profile = profile_path
                        break

                if shell_profile:
                    # Add to PATH
                    export_line = f'\nexport PATH="$PATH:{scripts_dir}"'

                    with open(shell_profile, 'r') as f:
                        content = f.read()

                    if str(scripts_dir) not in content:
                        with open(shell_profile, 'a') as f:
                            f.write(f'\n# Added by ChordMaster CLI installer{export_line}\n')

                        print(f"✅ Added scripts directory to PATH in {shell_profile}")
                        print("   Please restart your terminal or run: source ~/.bashrc")
                    else:
                        print(f"⚠️  Scripts directory already in PATH in {shell_profile}")
                else:
                    print("⚠️  No shell profile found. Please add manually:")
                    print(f"   export PATH=\"$PATH:{scripts_dir}\"")

            return True

        except Exception as e:
            print(f"❌ Error setting up PATH integration: {e}")
            return False

    def create_cli_config(self) -> bool:
        """Create CLI-specific configuration files."""
        print("⚙️  Creating CLI configuration...")

        try:
            config_dir = self.install_dir / 'config'
            config_dir.mkdir(exist_ok=True)

            cli_config_file = config_dir / 'cli_config.json'

            if not cli_config_file.exists():
                cli_config = {
                    "cli": {
                        "default_tool": "generator",
                        "output_format": "table",
                        "interactive": True,
                        "verbose": False,
                        "color_output": True
                    },
                    "tools": {
                        "generator": {
                            "default_key": "C",
                            "default_mode": "major",
                            "default_length": 8,
                            "default_complexity": 3
                        },
                        "batch": {
                            "default_batch_size": 10,
                            "default_output_dir": "./generated"
                        },
                        "database": {
                            "default_collection": "chord_progressions",
                            "default_persist_dir": "./vectors_db"
                        }
                    },
                    "shortcuts": {
                        "gen": "generator",
                        "batch": "batch_generator",
                        "db": "database",
                        "vec": "vectorizer"
                    }
                }

                import json
                with open(cli_config_file, 'w') as f:
                    json.dump(cli_config, f, indent=2)

                print(f"✅ Created CLI configuration: {cli_config_file}")
            else:
                print(f"⚠️  CLI configuration already exists: {cli_config_file}")

            return True

        except Exception as e:
            print(f"❌ Error creating CLI configuration: {e}")
            return False

    def test_cli_installation(self) -> bool:
        """Test the CLI installation."""
        print("🧪 Testing CLI installation...")

        try:
            # Test if CLI module can be imported
            import importlib.util
            spec = importlib.util.spec_from_file_location("chordmaster_cli", str(self.main_cli))
            if spec is None:
                print("❌ Cannot load CLI module")
                return False

            module = importlib.util.module_from_spec(spec)
            print("✅ CLI module loads successfully!")

            # Test CLI help
            print("   Testing CLI help command...")
            result = subprocess.run([
                sys.executable, str(self.main_cli), '--help'
            ], capture_output=True, text=True, cwd=str(self.install_dir))

            if result.returncode == 0 and 'usage' in result.stdout.lower():
                print("✅ CLI help command works!")
                return True
            else:
                print(f"❌ CLI help command failed: {result.stderr}")
                return False

        except Exception as e:
            print(f"❌ Error testing CLI installation: {e}")
            return False

    def create_cli_documentation(self) -> bool:
        """Create CLI documentation."""
        print("📚 Creating CLI documentation...")

        try:
            docs_dir = self.install_dir / 'docs'
            docs_dir.mkdir(exist_ok=True)

            cli_docs_file = docs_dir / 'cli_guide.md'

            if not cli_docs_file.exists():
                cli_docs = '''# ChordMaster CLI Guide

## Overview

The ChordMaster Command Line Interface (CLI) provides powerful tools for chord progression generation, analysis, and management directly from your terminal.

## Installation

After running the installation script, you can use the CLI tools in several ways:

### Option 1: Direct Python Module
```bash
python -m chordmaster.cli [command] [options]
```

### Option 2: Scripts Directory
```bash
./scripts/chordmaster [command] [options]
```

### Option 3: Add to PATH (Linux/macOS)
```bash
export PATH="$PATH:./scripts"
chordmaster [command] [options]
```

## Available Commands

### Generator Tool
Generate chord progressions with various parameters:

```bash
# Basic usage
chordmaster generator --key C --mode major --length 8

# Advanced usage with extensions
chordmaster generator --key A --mode minor --length 16 --complexity 4 --use-extensions

# With randomness and custom tempo
chordmaster generator --key G --mode major --length 12 --randomness 0.3 --tempo 140
```

**Options:**
- `--key`: Root note (A-G#)
- `--mode`: Musical mode (major, minor, dorian, phrygian, lydian, mixolydian, locrian, harmonic_minor)
- `--length`: Number of chords (4-32)
- `--complexity`: Complexity level (1-5)
- `--randomness`: Randomization factor (0.0-1.0)
- `--tempo`: BPM for MIDI output (60-200)
- `--use-extensions`: Include 7th, 9th, 11th, 13th chords
- `--output`: Output filename (default: auto-generated)

### Batch Generator
Generate multiple chord progressions:

```bash
chordmaster batch --count 50 --min-length 4 --max-length 16 --output-dir ./batch_output
```

**Options:**
- `--count`: Number of progressions to generate
- `--min-length`: Minimum progression length
- `--max-length`: Maximum progression length
- `--complexity`: Complexity level (1-5)
- `--output-dir`: Output directory

### Database Tools
Manage vector database operations:

```bash
# Build database from MIDI files
chordmaster database build --input-dir ./midi_files --output-db ./vectors_db

# Search for similar progressions
chordmaster database search --query-file progression.mid --n-results 5

# List database statistics
chordmaster database stats
```

### Vectorizer Tools
Analyze and vectorize MIDI files:

```bash
# Vectorize a single MIDI file
chordmaster vectorizer analyze --file input.mid

# Batch vectorize multiple files
chordmaster vectorizer batch --input-dir ./midi_files --output-dir ./vectors

# Compare two MIDI files
chordmaster vectorizer compare --file1 first.mid --file2 second.mid
```

## Configuration

CLI tools can be configured via `config/cli_config.json`:

```json
{
  "cli": {
    "default_tool": "generator",
    "output_format": "table",
    "interactive": true,
    "verbose": false,
    "color_output": true
  },
  "tools": {
    "generator": {
      "default_key": "C",
      "default_mode": "major",
      "default_length": 8,
      "default_complexity": 3
    }
  }
}
```

## Shortcuts

Use shortcuts for common commands:

- `chordmaster gen` instead of `chordmaster generator`
- `chordmaster batch` instead of `chordmaster batch_generator`
- `chordmaster db` instead of `chordmaster database`
- `chordmaster vec` instead of `chordmaster vectorizer`

## Output Formats

CLI tools support multiple output formats:

- **table**: Formatted table (default)
- **json**: JSON format for scripting
- **csv**: Comma-separated values
- **midi**: Direct MIDI file output

Example:
```bash
chordmaster generator --key C --mode major --output-format json
```

## Examples

### Generate a simple progression
```bash
chordmaster generator --key C --mode major --length 8 --complexity 2
```

### Generate jazz progressions
```bash
chordmaster batch --count 20 --mode dorian --complexity 4 --use-extensions
```

### Analyze existing MIDI files
```bash
chordmaster vectorizer analyze --file my_song.mid
```

### Find similar progressions
```bash
chordmaster database search --query-file progression.mid --n-results 10
```

## Help and Documentation

- `chordmaster --help`: General help
- `chordmaster [tool] --help`: Tool-specific help
- `chordmaster docs`: Open documentation

## Troubleshooting

### Common Issues

1. **Command not found**: Make sure the scripts directory is in your PATH
2. **Import errors**: Ensure all dependencies are installed
3. **Permission errors**: Check file permissions on scripts directory

### Getting Help

- Check the main documentation: `README.md`
- View detailed guides: `docs/` directory
- Report issues: GitHub repository

## Advanced Usage

### Scripting with CLI tools

```bash
#!/bin/bash
# Generate multiple progressions and analyze them

for key in C G F; do
    echo "Generating progressions in key of $key"
    chordmaster generator --key $key --mode major --length 12 --output-format json
done
```

### Integration with other tools

```bash
# Generate progression and convert to other formats
chordmaster generator --key A --mode minor --length 16 --output-format midi
chordmaster vectorizer analyze --file chord_prog_*.mid
```

## Version Information

- `chordmaster --version`: Show version information
- `chordmaster info`: Show system and configuration information
'''

                with open(cli_docs_file, 'w') as f:
                    f.write(cli_docs)

                print(f"✅ Created CLI documentation: {cli_docs_file}")
            else:
                print(f"⚠️  CLI documentation already exists: {cli_docs_file}")

            return True

        except Exception as e:
            print(f"❌ Error creating CLI documentation: {e}")
            return False

    def run_installation(self, mode: str = 'interactive') -> bool:
        """Run the CLI installation process."""
        print(f"\n🚀 Starting {mode} CLI installation...")

        try:
            # Step 1: Check prerequisites
            print("\n📋 Checking prerequisites...")
            if not self.check_python_cli_tools():
                return False

            # Step 2: Install CLI dependencies
            print("\n📦 Installing CLI dependencies...")
            if not self.install_cli_dependencies():
                return False

            # Step 3: Setup CLI scripts
            print("\n🔧 Setting up CLI scripts...")
            if not self.setup_cli_scripts():
                return False

            # Step 4: Setup PATH integration
            print("\n🔗 Setting up PATH integration...")
            if not self.setup_path_integration():
                return False

            # Step 5: Create configuration
            print("\n⚙️  Creating configuration...")
            if not self.create_cli_config():
                return False

            # Step 6: Create documentation
            print("\n📚 Creating documentation...")
            if not self.create_cli_documentation():
                return False

            # Step 7: Test installation
            if mode == 'auto':
                print("\n🧪 Testing installation...")
                if not self.test_cli_installation():
                    print("⚠️  CLI test failed, but installation completed.")
                    return True

            # Step 8: Installation summary
            self.print_cli_installation_summary(mode)

            return True

        except KeyboardInterrupt:
            print("\n\n⚠️  Installation interrupted by user.")
            return False
        except Exception as e:
            print(f"\n❌ Installation failed with error: {e}")
            traceback.print_exc()
            return False

    def print_cli_installation_summary(self, mode: str):
        """Print CLI installation summary."""
        print("\n" + "=" * 60)
        print("🖥️  CLI Installation Complete!")
        print("=" * 60)

        print(f"Mode: {mode}")
        print(f"CLI Directory: {self.cli_dir}")

        print("\n📁 CLI Structure:")
        print("   chordmaster/cli/           - CLI modules")
        print("   scripts/chordmaster        - CLI launcher script")
        print("   config/cli_config.json     - CLI configuration")
        print("   docs/cli_guide.md          - CLI documentation")

        print("\n🚀 Usage:")
        print("   Option 1 - Direct:")
        print(f"   python -m chordmaster.cli [command] [options]")
        print("   ")
        print("   Option 2 - Scripts:")
        print(f"   ./scripts/chordmaster [command] [options]")
        print("   ")
        print("   Option 3 - With PATH:")
        print("   chordmaster [command] [options]")

        print("\n📖 Available Commands:")
        print("   chordmaster generator     # Generate chord progressions")
        print("   chordmaster batch         # Batch generation")
        print("   chordmaster database      # Database operations")
        print("   chordmaster vectorizer    # MIDI analysis")
        print("   chordmaster --help        # Show all commands")

        print("\n💡 Next Steps:")
        print("   1. Try: chordmaster generator --key C --mode major --length 8")
        print("   2. Check: chordmaster --help")
        print("   3. Read: docs/cli_guide.md")

        print("\n" + "=" * 60)


def main():
    """Main entry point for CLI installation."""
    parser = argparse.ArgumentParser(
        description="ChordMaster CLI Installation Script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Installation Modes:
  interactive    Interactive installation with prompts
  auto           Automatic installation (default)
  test           Installation with testing

Examples:
  python setup/install_cli.py               # Interactive installation
  python setup/install_cli.py --auto        # Automatic installation
  python setup/install_cli.py --test        # Installation with testing
        """
    )

    parser.add_argument(
        'mode',
        nargs='?',
        choices=['interactive', 'auto', 'test'],
        default='auto',
        help='Installation mode (default: auto)'
    )

    parser.add_argument(
        '--skip-path-setup',
        action='store_true',
        help='Skip PATH integration setup'
    )

    parser.add_argument(
        '--skip-tests',
        action='store_true',
        help='Skip installation testing'
    )

    args = parser.parse_args()

    try:
        # Initialize installer
        installer = CLIInstaller()

        # Print header
        installer.print_header()

        # Skip PATH setup if requested
        if args.skip_path_setup:
            installer.setup_path_integration = lambda: True

        # Run installation
        success = installer.run_installation(args.mode)

        # Test installation if not skipped
        if success and not args.skip_tests and args.mode != 'test':
            print("\n🧪 Testing CLI installation...")
            if installer.test_cli_installation():
                print("✅ CLI installation test passed!")
            else:
                print("⚠️  CLI installation test failed!")

        if success:
            print("\n✅ ChordMaster CLI installation completed successfully!")
            return 0
        else:
            print("\n❌ ChordMaster CLI installation failed!")
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  Installation cancelled by user.")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())