#!/usr/bin/env python3
"""
ChordMaster Installation Script

Comprehensive installation script for the ChordMaster system with support for:
- Core Python dependencies
- Optional components (GUI, CLI tools)
- Cross-platform compatibility
- Environment management
- Error handling and rollback

Usage:
    python setup/install.py                    # Basic installation
    python setup/install.py --gui             # With GUI support
    python setup/install.py --dev             # Development installation
    python setup/install.py --all             # Full installation
    python setup/install.py --help            # Show help
"""

import argparse
import subprocess
import sys
import os
import platform
import shutil
from pathlib import Path
from typing import List, Optional
import traceback

# Define installation modes
INSTALL_MODES = {
    'basic': 'Core functionality only',
    'gui': 'With web GUI support',
    'dev': 'Development dependencies',
    'all': 'Complete installation with all features'
}

class InstallationError(Exception):
    """Custom exception for installation errors."""
    pass

class ChordMasterInstaller:
    """Main installation class for ChordMaster."""

    def __init__(self, install_dir: Optional[str] = None):
        """Initialize the installer."""
        self.install_dir = Path(install_dir or os.getcwd())
        self.setup_dir = self.install_dir / 'setup'
        self.requirements_basic = self.setup_dir / 'requirements.txt'
        self.requirements_gui = self.setup_dir / 'requirements-gui.txt'

        # Check if we're in the right directory
        if not self.setup_dir.exists():
            raise InstallationError(
                f"Setup directory not found at {self.setup_dir}. "
                "Please run this script from the ChordMaster root directory."
            )

        # Detect platform
        self.platform = platform.system().lower()
        self.is_windows = self.platform == 'windows'
        self.is_linux = self.platform == 'linux'
        self.is_macos = self.platform == 'darwin'

    def print_header(self):
        """Print installation header."""
        print("=" * 60)
        print("🎵 ChordMaster Installation Script")
        print("=" * 60)
        print(f"Installation Directory: {self.install_dir}")
        print(f"Platform: {platform.system()} {platform.machine()}")
        print(f"Python: {sys.version}")
        print("=" * 60)

    def check_python_version(self) -> bool:
        """Check if Python version is compatible."""
        print("🔍 Checking Python version...")

        if sys.version_info < (3, 8):
            print("❌ Python 3.8 or higher is required.")
            return False

        print(f"✅ Python {sys.version.split()[0]} is compatible.")
        return True

    def check_dependencies(self, packages: List[str]) -> bool:
        """Check if required packages are installed."""
        print("🔍 Checking existing dependencies...")

        missing = []
        for package in packages:
            try:
                __import__(package.replace('-', '_').split('>=')[0])
                print(f"✅ {package}")
            except ImportError:
                missing.append(package)
                print(f"❌ {package}")

        if missing:
            print(f"\n⚠️  Missing dependencies: {', '.join(missing)}")
            return False

        print("✅ All dependencies are already installed!")
        return True

    def install_python_package(self, package: str) -> bool:
        """Install a Python package using pip."""
        try:
            print(f"📦 Installing {package}...")
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', package,
                '--quiet', '--no-warn-script-location'
            ])
            print(f"✅ Successfully installed {package}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {package}: {e}")
            return False

    def install_requirements_file(self, requirements_file: Path, description: str) -> bool:
        """Install packages from a requirements file."""
        if not requirements_file.exists():
            print(f"⚠️  Requirements file not found: {requirements_file}")
            return False

        print(f"\n📋 Installing {description}...")
        print(f"   From: {requirements_file}")

        try:
            # Read requirements
            with open(requirements_file, 'r') as f:
                packages = [line.strip() for line in f if line.strip() and not line.startswith('#')]

            print(f"   Packages to install: {len(packages)}")

            # Install each package
            success_count = 0
            for package in packages:
                if self.install_python_package(package):
                    success_count += 1
                else:
                    print(f"⚠️  Failed to install {package}, continuing...")

            print(f"✅ {description} installation: {success_count}/{len(packages)} successful")
            return success_count > 0

        except Exception as e:
            print(f"❌ Error installing {description}: {e}")
            return False

    def setup_virtual_environment(self, env_name: str = 'chordmaster-env') -> Optional[str]:
        """Create and setup a virtual environment."""
        print("🏗️  Setting up virtual environment...")

        try:
            # Check if venv module is available
            try:
                import venv
            except ImportError:
                print("❌ Virtual environment module not available.")
                print("   Please install Python venv or use conda.")
                return None

            env_path = self.install_dir / env_name

            # Create virtual environment
            print(f"   Creating environment at: {env_path}")
            venv.create(env_path, with_pip=True)

            # Get the activation script path based on platform
            if self.is_windows:
                activate_script = env_path / 'Scripts' / 'activate.bat'
                python_exe = env_path / 'Scripts' / 'python.exe'
            else:
                activate_script = env_path / 'bin' / 'activate'
                python_exe = env_path / 'bin' / 'python'

            if not activate_script.exists():
                print(f"⚠️  Activation script not found at {activate_script}")
                return str(python_exe)

            print("✅ Virtual environment created successfully!")
            print(f"   To activate: {activate_script}")
            return str(python_exe)

        except Exception as e:
            print(f"❌ Error creating virtual environment: {e}")
            return None

    def install_core_dependencies(self) -> bool:
        """Install core ChordMaster dependencies."""
        return self.install_requirements_file(
            self.requirements_basic,
            "core dependencies"
        )

    def install_gui_dependencies(self) -> bool:
        """Install GUI-specific dependencies."""
        success = self.install_requirements_file(
            self.requirements_gui,
            "GUI dependencies"
        )

        if success:
            # Install GUI components
            success = self.install_gui_components()

        return success

    def install_gui_components(self) -> bool:
        """Install GUI web application components."""
        print("🎨 Installing GUI components...")

        gui_web_dir = self.install_dir / 'chordmaster' / 'gui' / 'web'
        if not gui_web_dir.exists():
            print(f"⚠️  GUI directory not found: {gui_web_dir}")
            return False

        try:
            # Check if npm is available
            npm_available = shutil.which('npm') is not None
            if not npm_available:
                print("⚠️  npm not found. GUI installation requires Node.js and npm.")
                print("   Please install Node.js from https://nodejs.org/")
                return False

            # Install npm dependencies
            print("   Installing Node.js dependencies...")
            subprocess.check_call(['npm', 'install'], cwd=str(gui_web_dir))

            # Build the web application
            print("   Building web application...")
            subprocess.check_call(['npm', 'run', 'build'], cwd=str(gui_web_dir))

            print("✅ GUI components installed successfully!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Error installing GUI components: {e}")
            return False
        except Exception as e:
            print(f"❌ Unexpected error during GUI installation: {e}")
            return False

    def install_development_tools(self) -> bool:
        """Install development and testing tools."""
        print("🔧 Installing development tools...")

        # Development requirements would be in a separate file
        dev_requirements = self.setup_dir / 'requirements-dev.txt'

        if dev_requirements.exists():
            return self.install_requirements_file(dev_requirements, "development dependencies")
        else:
            print("⚠️  Development requirements file not found.")
            return True  # Not an error if dev requirements don't exist

    def create_config_files(self) -> bool:
        """Create default configuration files."""
        print("⚙️  Creating configuration files...")

        try:
            # Create main config directory if it doesn't exist
            config_dir = self.install_dir / 'config'
            config_dir.mkdir(exist_ok=True)

            # Create default config file
            config_file = config_dir / 'chordmaster_config.json'

            if not config_file.exists():
                default_config = {
                    "database": {
                        "persist_directory": "./midi_vectors_db",
                        "collection_name": "chord_progressions"
                    },
                    "generation": {
                        "default_length": 8,
                        "default_complexity": 3,
                        "default_key": "C",
                        "default_mode": "major",
                        "default_tempo": 120,
                        "use_extensions": False
                    },
                    "gui": {
                        "host": "localhost",
                        "port": 8000,
                        "debug": False
                    },
                    "logging": {
                        "level": "INFO",
                        "file": "./logs/chordmaster.log"
                    }
                }

                import json
                with open(config_file, 'w') as f:
                    json.dump(default_config, f, indent=2)

                print(f"✅ Created default configuration: {config_file}")
            else:
                print(f"⚠️  Configuration file already exists: {config_file}")

            return True

        except Exception as e:
            print(f"❌ Error creating configuration files: {e}")
            return False

    def run_installation(self, mode: str = 'basic') -> bool:
        """Run the complete installation process."""
        print(f"\n🚀 Starting {mode} installation...")

        try:
            # Step 1: Check Python version
            if not self.check_python_version():
                return False

            # Step 2: Install core dependencies (always required)
            print("\n📦 Installing core dependencies...")
            if not self.install_core_dependencies():
                print("❌ Core installation failed!")
                return False

            # Step 3: Mode-specific installations
            if mode in ['gui', 'all']:
                if not self.install_gui_dependencies():
                    print("⚠️  GUI installation failed, but core installation succeeded.")
                    if mode == 'all':
                        print("   Continuing with remaining components...")

            if mode in ['dev', 'all']:
                if not self.install_development_tools():
                    print("⚠️  Development tools installation failed.")

            # Step 4: Create configuration files
            if not self.create_config_files():
                print("⚠️  Configuration creation failed.")

            # Step 5: Installation summary
            self.print_installation_summary(mode)

            return True

        except KeyboardInterrupt:
            print("\n\n⚠️  Installation interrupted by user.")
            return False
        except Exception as e:
            print(f"\n❌ Installation failed with error: {e}")
            traceback.print_exc()
            return False

    def print_installation_summary(self, mode: str):
        """Print installation summary and next steps."""
        print("\n" + "=" * 60)
        print("🎉 Installation Complete!")
        print("=" * 60)

        print(f"Mode: {mode}")
        print(f"Installation Directory: {self.install_dir}")

        print("\n📁 Project Structure:")
        print("   setup/          - Installation and setup scripts")
        print("   chordmaster/    - Main Python modules")
        print("   docs/           - Documentation")
        print("   config/         - Configuration files")

        print("\n🚀 Next Steps:")
        print("   1. Create a virtual environment (recommended):")
        print("      python setup/create_env.py")
        print("   2. Run the quick start demo:")
        print("      python quickstart/demo.py")
        print("   3. Try the CLI tools:")
        print("      python -m chordmaster.cli --help")
        print("   4. Start the web GUI:")
        print("      python quickstart/start_gui.py")

        print("\n📖 Documentation:")
        print("   README.md       - Main documentation")
        print("   docs/           - Detailed guides")
        print("   setup/README.md - Installation guide")

        print("\n💡 Tips:")
        print("   - Use virtual environments to avoid dependency conflicts")
        print("   - Check the logs directory for troubleshooting")
        print("   - Visit the documentation for detailed usage instructions")

        print("\n" + "=" * 60)


def main():
    """Main entry point for the installation script."""
    parser = argparse.ArgumentParser(
        description="ChordMaster Installation Script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Installation Modes:
  basic    {INSTALL_MODES['basic']}
  gui      {INSTALL_MODES['gui']}
  dev      {INSTALL_MODES['dev']}
  all      {INSTALL_MODES['all']}

Examples:
  python setup/install.py                    # Basic installation
  python setup/install.py --gui             # With GUI support
  python setup/install.py --all             # Full installation
  python setup/install.py --create-env      # Create virtual environment
        """
    )

    parser.add_argument(
        'mode',
        nargs='?',
        choices=['basic', 'gui', 'dev', 'all'],
        default='basic',
        help='Installation mode (default: basic)'
    )

    parser.add_argument(
        '--create-env',
        action='store_true',
        help='Create virtual environment after installation'
    )

    parser.add_argument(
        '--skip-checks',
        action='store_true',
        help='Skip dependency checks'
    )

    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Verbose output'
    )

    args = parser.parse_args()

    try:
        # Initialize installer
        installer = ChordMasterInstaller()

        # Print header
        installer.print_header()

        # Check if we're running with sufficient privileges
        if installer.is_linux and os.geteuid() == 0:
            print("⚠️  Warning: Running as root may cause permission issues.")

        # Run installation
        success = installer.run_installation(args.mode)

        # Create virtual environment if requested
        if success and args.create_env:
            print("\n🏗️  Creating virtual environment...")
            python_exe = installer.setup_virtual_environment()
            if python_exe:
                print("✅ Virtual environment created!")
                print(f"   Activate with: source {installer.install_dir}/chordmaster-env/bin/activate")

        if success:
            print("\n✅ ChordMaster installation completed successfully!")
            return 0
        else:
            print("\n❌ ChordMaster installation failed!")
            return 1

    except InstallationError as e:
        print(f"\n❌ Installation Error: {e}")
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