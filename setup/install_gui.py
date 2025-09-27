#!/usr/bin/env python3
"""
ChordMaster GUI Installation Script

Specialized installation script for the ChordMaster web GUI components.
Handles React application setup, Node.js dependencies, and web server configuration.

Usage:
    python setup/install_gui.py               # Interactive installation
    python setup/install_gui.py --auto        # Automatic installation
    python setup/install_gui.py --help        # Show help
"""

import argparse
import subprocess
import sys
import os
import shutil
import json
from pathlib import Path
from typing import List, Optional
import traceback

class GUIInstaller:
    """GUI-specific installation handler."""

    def __init__(self, install_dir: Optional[str] = None):
        """Initialize the GUI installer."""
        self.install_dir = Path(install_dir or os.getcwd())
        self.gui_web_dir = self.install_dir / 'chordmaster' / 'gui' / 'web'
        self.package_json = self.gui_web_dir / 'package.json'

    def print_header(self):
        """Print GUI installation header."""
        print("=" * 60)
        print("🎨 ChordMaster GUI Installation")
        print("=" * 60)
        print(f"GUI Directory: {self.gui_web_dir}")
        print("=" * 60)

    def check_node_version(self) -> bool:
        """Check if Node.js version is compatible."""
        print("🔍 Checking Node.js version...")

        try:
            # Check if node is available
            result = subprocess.run(['node', '--version'],
                                  capture_output=True, text=True, check=True)
            version = result.stdout.strip()

            # Parse version number
            version_num = version.lstrip('v').split('.')[0]
            if int(version_num) < 16:
                print(f"❌ Node.js 16+ is required, found {version}")
                return False

            print(f"✅ Node.js {version} is compatible.")
            return True

        except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
            print("❌ Node.js not found. Please install Node.js 16+ from https://nodejs.org/")
            return False

    def check_npm_version(self) -> bool:
        """Check if npm version is compatible."""
        print("🔍 Checking npm version...")

        try:
            result = subprocess.run(['npm', '--version'],
                                  capture_output=True, text=True, check=True)
            version = result.stdout.strip()

            # Parse version number
            version_num = version.split('.')[0]
            if int(version_num) < 8:
                print(f"❌ npm 8+ is required, found {version}")
                return False

            print(f"✅ npm {version} is compatible.")
            return True

        except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
            print("❌ npm not found. Please install npm 8+.")
            return False

    def install_gui_dependencies(self) -> bool:
        """Install React and web dependencies."""
        if not self.gui_web_dir.exists():
            print(f"❌ GUI web directory not found: {self.gui_web_dir}")
            return False

        print("📦 Installing Node.js dependencies...")

        try:
            # Install npm dependencies
            subprocess.check_call(['npm', 'install'], cwd=str(self.gui_web_dir))
            print("✅ Node.js dependencies installed successfully!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install Node.js dependencies: {e}")
            return False

    def build_gui_application(self) -> bool:
        """Build the React application."""
        print("🔨 Building React application...")

        try:
            # Build the application
            subprocess.check_call(['npm', 'run', 'build'], cwd=str(self.gui_web_dir))
            print("✅ React application built successfully!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to build React application: {e}")
            return False

    def setup_development_environment(self) -> bool:
        """Setup development environment for GUI."""
        print("🔧 Setting up development environment...")

        try:
            # Install development dependencies if needed
            if os.path.exists(str(self.gui_web_dir / 'package.json')):
                subprocess.check_call(['npm', 'install'], cwd=str(self.gui_web_dir))

            print("✅ Development environment setup complete!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to setup development environment: {e}")
            return False

    def create_gui_config(self) -> bool:
        """Create GUI-specific configuration files."""
        print("⚙️  Creating GUI configuration...")

        try:
            config_dir = self.install_dir / 'config'
            config_dir.mkdir(exist_ok=True)

            gui_config_file = config_dir / 'gui_config.json'

            if not gui_config_file.exists():
                gui_config = {
                    "server": {
                        "host": "localhost",
                        "port": 8000,
                        "debug": False,
                        "reload": True
                    },
                    "api": {
                        "base_url": "http://localhost:8000/api",
                        "timeout": 30
                    },
                    "ui": {
                        "theme": "default",
                        "language": "en",
                        "max_file_size": "50MB"
                    },
                    "features": {
                        "drag_drop": True,
                        "real_time_updates": True,
                        "export_formats": ["MIDI", "JSON", "CSV"],
                        "visualization": True
                    }
                }

                with open(gui_config_file, 'w') as f:
                    json.dump(gui_config, f, indent=2)

                print(f"✅ Created GUI configuration: {gui_config_file}")
            else:
                print(f"⚠️  GUI configuration already exists: {gui_config_file}")

            return True

        except Exception as e:
            print(f"❌ Error creating GUI configuration: {e}")
            return False

    def start_development_server(self) -> bool:
        """Start the development server for testing."""
        print("🚀 Starting development server...")

        try:
            print("   Starting React development server...")
            print("   Press Ctrl+C to stop the server")

            # Start the development server
            subprocess.run(['npm', 'start'], cwd=str(self.gui_web_dir), check=True)

            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to start development server: {e}")
            return False
        except KeyboardInterrupt:
            print("\n✅ Development server stopped.")
            return True

    def run_gui_tests(self) -> bool:
        """Run GUI tests."""
        print("🧪 Running GUI tests...")

        try:
            # Run tests
            subprocess.check_call(['npm', 'test'], cwd=str(self.gui_web_dir))
            print("✅ GUI tests passed!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ GUI tests failed: {e}")
            return False

    def run_installation(self, mode: str = 'interactive') -> bool:
        """Run the GUI installation process."""
        print(f"\n🚀 Starting {mode} GUI installation...")

        try:
            # Step 1: Check prerequisites
            print("\n📋 Checking prerequisites...")
            if not self.check_node_version():
                return False

            if not self.check_npm_version():
                return False

            # Step 2: Install dependencies
            print("\n📦 Installing GUI dependencies...")
            if not self.install_gui_dependencies():
                return False

            # Step 3: Build application
            if mode in ['auto', 'production']:
                print("\n🔨 Building application...")
                if not self.build_gui_application():
                    return False

            # Step 4: Setup development environment
            if mode in ['dev', 'development']:
                print("\n🔧 Setting up development environment...")
                if not self.setup_development_environment():
                    return False

            # Step 5: Create configuration
            print("\n⚙️  Creating configuration...")
            if not self.create_gui_config():
                return False

            # Step 6: Installation summary
            self.print_gui_installation_summary(mode)

            return True

        except KeyboardInterrupt:
            print("\n\n⚠️  Installation interrupted by user.")
            return False
        except Exception as e:
            print(f"\n❌ Installation failed with error: {e}")
            traceback.print_exc()
            return False

    def print_gui_installation_summary(self, mode: str):
        """Print GUI installation summary."""
        print("\n" + "=" * 60)
        print("🎨 GUI Installation Complete!")
        print("=" * 60)

        print(f"Mode: {mode}")
        print(f"GUI Directory: {self.gui_web_dir}")

        print("\n📁 GUI Structure:")
        print("   chordmaster/gui/web/        - React application")
        print("   chordmaster/gui/web/public/ - Static assets")
        print("   chordmaster/gui/web/src/    - Source code")
        print("   config/gui_config.json      - GUI configuration")

        print("\n🚀 Available Commands:")
        if mode == 'development':
            print("   cd chordmaster/gui/web && npm start    # Start development server")
            print("   cd chordmaster/gui/web && npm test     # Run tests")
        else:
            print("   python quickstart/start_gui.py         # Start production server")

        print("\n📖 Documentation:")
        print("   chordmaster/gui/web/README.md          - GUI documentation")
        print("   docs/gui_design.md                     - GUI design guide")

        print("\n💡 Next Steps:")
        print("   1. Configure GUI settings in config/gui_config.json")
        print("   2. Start the GUI server with python quickstart/start_gui.py")
        print("   3. Open your browser and navigate to http://localhost:8000")

        print("\n" + "=" * 60)


def main():
    """Main entry point for GUI installation."""
    parser = argparse.ArgumentParser(
        description="ChordMaster GUI Installation Script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Installation Modes:
  interactive    Interactive installation with prompts
  auto           Automatic installation (default)
  dev            Development installation with test server
  production     Production build only

Examples:
  python setup/install_gui.py               # Interactive installation
  python setup/install_gui.py --auto        # Automatic installation
  python setup/install_gui.py --dev         # Development installation
        """
    )

    parser.add_argument(
        'mode',
        nargs='?',
        choices=['interactive', 'auto', 'dev', 'production'],
        default='auto',
        help='Installation mode (default: auto)'
    )

    parser.add_argument(
        '--skip-build',
        action='store_true',
        help='Skip building the React application'
    )

    parser.add_argument(
        '--start-server',
        action='store_true',
        help='Start development server after installation'
    )

    parser.add_argument(
        '--run-tests',
        action='store_true',
        help='Run tests after installation'
    )

    args = parser.parse_args()

    try:
        # Initialize installer
        installer = GUIInstaller()

        # Print header
        installer.print_header()

        # Run installation
        success = installer.run_gui_installation(args.mode)

        # Additional actions
        if success:
            if args.start_server and args.mode == 'dev':
                print("\n🚀 Starting development server...")
                installer.start_development_server()

            if args.run_tests:
                print("\n🧪 Running tests...")
                installer.run_gui_tests()

        if success:
            print("\n✅ ChordMaster GUI installation completed successfully!")
            return 0
        else:
            print("\n❌ ChordMaster GUI installation failed!")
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