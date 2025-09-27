#!/usr/bin/env python3
"""
ChordMaster Virtual Environment Creation Script

Creates and configures isolated Python environments for ChordMaster.
Supports virtualenv, venv, conda, and pipenv environments.

Usage:
    python env/create_env.py                  # Create default environment
    python env/create_env.py --type venv      # Use venv
    python env/create_env.py --type conda     # Use conda
    python env/create_env.py --name myenv     # Custom environment name
    python env/create_env.py --help           # Show help
"""

import argparse
import subprocess
import sys
import os
import shutil
from pathlib import Path
from typing import Optional, Dict, Any
import traceback
import platform

class EnvironmentManager:
    """Environment creation and management handler."""

    def __init__(self, env_dir: Optional[str] = None):
        """Initialize environment manager."""
        self.install_dir = Path(os.getcwd())
        self.env_dir = Path(env_dir or self.install_dir / 'env')
        self.env_name = 'chordmaster-env'

        # Detect available environment tools
        self.tools = self._detect_environment_tools()

    def _detect_environment_tools(self) -> Dict[str, bool]:
        """Detect available environment creation tools."""
        tools = {}

        # Check for venv (built-in)
        try:
            import venv
            tools['venv'] = True
        except ImportError:
            tools['venv'] = False

        # Check for virtualenv
        tools['virtualenv'] = shutil.which('virtualenv') is not None

        # Check for conda
        tools['conda'] = shutil.which('conda') is not None

        # Check for pipenv
        tools['pipenv'] = shutil.which('pipenv') is not None

        return tools

    def print_header(self):
        """Print environment creation header."""
        print("=" * 60)
        print("🏗️  ChordMaster Environment Creation")
        print("=" * 60)
        print(f"Installation Directory: {self.install_dir}")
        print(f"Environment Directory: {self.env_dir}")
        print("=" * 60)

        print("Available Environment Tools:")
        for tool, available in self.tools.items():
            status = "✅" if available else "❌"
            print(f"   {status} {tool}")

        print("=" * 60)

    def choose_environment_tool(self) -> Optional[str]:
        """Choose the best available environment tool."""
        # Priority order: conda > virtualenv > venv
        if self.tools.get('conda'):
            return 'conda'
        elif self.tools.get('virtualenv'):
            return 'virtualenv'
        elif self.tools.get('venv'):
            return 'venv'
        else:
            return None

    def create_venv_environment(self, env_path: Path) -> bool:
        """Create environment using Python venv."""
        print("📦 Creating venv environment...")

        try:
            import venv

            # Create virtual environment
            print(f"   Creating environment at: {env_path}")
            venv.create(env_path, with_pip=True)

            print("✅ venv environment created successfully!")
            return True

        except Exception as e:
            print(f"❌ Error creating venv environment: {e}")
            return False

    def create_virtualenv_environment(self, env_path: Path) -> bool:
        """Create environment using virtualenv."""
        print("📦 Creating virtualenv environment...")

        try:
            # Create virtual environment
            print(f"   Creating environment at: {env_path}")
            subprocess.check_call([
                'virtualenv', str(env_path)
            ])

            print("✅ virtualenv environment created successfully!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Error creating virtualenv environment: {e}")
            return False

    def create_conda_environment(self, env_path: Path, env_name: str) -> bool:
        """Create environment using conda."""
        print("📦 Creating conda environment...")

        try:
            # Create conda environment
            print(f"   Creating environment: {env_name}")
            subprocess.check_call([
                'conda', 'create', '-n', env_name, '-y', 'python=3.8'
            ])

            # Export environment file
            env_file = self.env_dir / 'environment.yml'
            subprocess.check_call([
                'conda', 'env', 'export', '-n', env_name, '-f', str(env_file)
            ])

            print("✅ conda environment created successfully!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Error creating conda environment: {e}")
            return False

    def create_pipenv_environment(self, env_path: Path) -> bool:
        """Create environment using pipenv."""
        print("📦 Creating pipenv environment...")

        try:
            # Create Pipfile
            pipfile_path = env_path / 'Pipfile'
            pipfile_content = '''[[source]]
url = "https://pypi.org/simple"
verify_ssl = true
name = "pypi"

[packages]
music21 = ">=8.0.0"
chromadb = ">=0.4.0"
numpy = ">=1.21.0"

[dev-packages]
pytest = "*"
black = "*"
flake8 = "*"

[requires]
python_version = "3.8"
'''

            with open(pipfile_path, 'w') as f:
                f.write(pipfile_content)

            # Install dependencies
            subprocess.check_call(['pipenv', 'install'], cwd=str(env_path))

            print("✅ pipenv environment created successfully!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Error creating pipenv environment: {e}")
            return False

    def install_dependencies(self, env_path: Path, tool: str) -> bool:
        """Install ChordMaster dependencies in environment."""
        print("📋 Installing ChordMaster dependencies...")

        try:
            if tool == 'conda':
                # Use conda/mamba for installation
                try:
                    # Try mamba first (faster)
                    subprocess.check_call([
                        'mamba', 'install', '-n', self.env_name, '-y',
                        'music21', 'chromadb', 'numpy', 'matplotlib', 'seaborn'
                    ])
                except (subprocess.CalledProcessError, FileNotFoundError):
                    # Fall back to conda
                    subprocess.check_call([
                        'conda', 'install', '-n', self.env_name, '-y',
                        'music21', 'chromadb', 'numpy', 'matplotlib', 'seaborn'
                    ])

            elif tool in ['venv', 'virtualenv']:
                # Get Python executable
                if tool == 'venv':
                    python_exe = env_path / 'bin' / 'python'
                else:  # virtualenv
                    python_exe = env_path / 'Scripts' / 'python.exe' if os.name == 'nt' else env_path / 'bin' / 'python'

                # Upgrade pip
                subprocess.check_call([str(python_exe), '-m', 'pip', 'install', '--upgrade', 'pip'])

                # Install requirements
                requirements_file = self.install_dir / 'setup' / 'requirements.txt'
                if requirements_file.exists():
                    subprocess.check_call([str(python_exe), '-m', 'pip', 'install', '-r', str(requirements_file)])

            elif tool == 'pipenv':
                # pipenv install already handled dependencies
                pass

            print("✅ Dependencies installed successfully!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Error installing dependencies: {e}")
            return False

    def create_activation_scripts(self, env_path: Path, tool: str) -> bool:
        """Create activation scripts for easy environment activation."""
        print("🔧 Creating activation scripts...")

        try:
            # Create activation script
            if tool == 'conda':
                # Conda activation is handled by conda itself
                activation_content = f'''#!/bin/bash
# ChordMaster Conda Environment Activation
echo "Activating ChordMaster conda environment: {self.env_name}"
conda activate {self.env_name}
'''
            elif tool in ['venv', 'virtualenv']:
                # Shell activation scripts
                if os.name == 'nt':
                    activate_script = env_path / 'Scripts' / 'activate.bat'
                    python_exe = env_path / 'Scripts' / 'python.exe'
                else:
                    activate_script = env_path / 'bin' / 'activate'
                    python_exe = env_path / 'bin' / 'python'

                if os.name == 'nt':
                    activation_content = f'''@echo off
REM ChordMaster Environment Activation
echo Activating ChordMaster environment...
call "{activate_script}"
echo Environment activated! Python: {python_exe}
'''
                else:
                    activation_content = f'''#!/bin/bash
# ChordMaster Environment Activation
echo "Activating ChordMaster environment..."
source "{activate_script}"
echo "Environment activated! Python: {python_exe}"
'''

            # Save activation script
            activation_script = self.env_dir / 'activate_chordmaster.sh'
            with open(activation_script, 'w') as f:
                f.write(activation_content)

            if not os.name == 'nt':
                os.chmod(activation_script, 0o755)

            print(f"✅ Activation script created: {activation_script}")
            return True

        except Exception as e:
            print(f"❌ Error creating activation scripts: {e}")
            return False

    def create_environment_info(self, env_path: Path, tool: str) -> bool:
        """Create environment information file."""
        print("📝 Creating environment information...")

        try:
            # Get environment details
            if tool in ['venv', 'virtualenv']:
                if os.name == 'nt':
                    python_exe = env_path / 'Scripts' / 'python.exe'
                else:
                    python_exe = env_path / 'bin' / 'python'
            elif tool == 'conda':
                python_exe = 'python'  # Uses conda python
            else:
                python_exe = 'python'

            env_info = {
                'environment_name': self.env_name,
                'tool': tool,
                'path': str(env_path),
                'python_executable': str(python_exe),
                'created_at': str(Path.cwd()),
                'chordmaster_path': str(self.install_dir),
                'activation_command': f'source {self.env_dir}/activate_chordmaster.sh' if not os.name == 'nt' else f'{self.env_dir}\\activate_chordmaster.bat'
            }

            # Save environment info
            info_file = self.env_dir / 'environment_info.json'
            import json
            with open(info_file, 'w') as f:
                json.dump(env_info, f, indent=2)

            print(f"✅ Environment info created: {info_file}")
            return True

        except Exception as e:
            print(f"❌ Error creating environment info: {e}")
            return False

    def create_requirements_lock(self, env_path: Path, tool: str) -> bool:
        """Create locked requirements file."""
        print("🔒 Creating requirements lock...")

        try:
            if tool in ['venv', 'virtualenv']:
                if os.name == 'nt':
                    python_exe = env_path / 'Scripts' / 'python.exe'
                else:
                    python_exe = env_path / 'bin' / 'python'

                # Generate requirements.txt
                result = subprocess.run([
                    str(python_exe), '-m', 'pip', 'freeze'
                ], capture_output=True, text=True, cwd=str(env_path))

                if result.returncode == 0:
                    lock_file = self.env_dir / 'requirements.lock'
                    with open(lock_file, 'w') as f:
                        f.write(result.stdout)
                    print(f"✅ Requirements lock created: {lock_file}")
                    return True
                else:
                    print("⚠️  Could not generate requirements lock")
                    return True  # Not critical

            elif tool == 'conda':
                # Export conda environment
                lock_file = self.env_dir / 'environment.lock.yml'
                try:
                    subprocess.check_call([
                        'conda', 'env', 'export', '-n', self.env_name, '-f', str(lock_file)
                    ])
                    print(f"✅ Conda environment lock created: {lock_file}")
                    return True
                except subprocess.CalledProcessError:
                    print("⚠️  Could not create conda environment lock")
                    return True

            return True

        except Exception as e:
            print(f"❌ Error creating requirements lock: {e}")
            return False

    def run_environment_creation(self, env_type: str, env_name: Optional[str] = None) -> bool:
        """Run complete environment creation process."""
        print(f"\n🚀 Creating {env_type} environment...")

        try:
            # Set environment name
            if env_name:
                self.env_name = env_name

            # Determine environment path
            if env_type == 'conda':
                env_path = self.env_dir / self.env_name  # Use directory for info and scripts
            else:
                env_path = self.env_dir / self.env_name

            # Create environment
            if env_type == 'venv':
                if not self.create_venv_environment(env_path):
                    return False
            elif env_type == 'virtualenv':
                if not self.create_virtualenv_environment(env_path):
                    return False
            elif env_type == 'conda':
                if not self.create_conda_environment(env_path, self.env_name):
                    return False
            elif env_type == 'pipenv':
                if not self.create_pipenv_environment(env_path):
                    return False
            else:
                print(f"❌ Unsupported environment type: {env_type}")
                return False

            # Install dependencies
            if not self.install_dependencies(env_path, env_type):
                return False

            # Create activation scripts
            if not self.create_activation_scripts(env_path, env_type):
                return False

            # Create environment info
            if not self.create_environment_info(env_path, env_type):
                return False

            # Create requirements lock
            if not self.create_requirements_lock(env_path, env_type):
                return False

            return True

        except Exception as e:
            print(f"❌ Environment creation failed: {e}")
            traceback.print_exc()
            return False

    def print_environment_summary(self, env_type: str):
        """Print environment creation summary."""
        print("\n" + "=" * 60)
        print("🎉 ChordMaster Environment Created!")
        print("=" * 60)

        print(f"Environment Type: {env_type}")
        print(f"Environment Name: {self.env_name}")
        print(f"Environment Path: {self.env_dir / self.env_name}")

        print("\n📁 Environment Contents:")
        env_path = self.env_dir / self.env_name
        if env_path.exists():
            for item in env_path.iterdir():
                if item.is_dir():
                    print(f"   📁 {item.name}/")
                else:
                    print(f"   📄 {item.name}")

        print("\n🚀 Activation:")
        if env_type == 'conda':
            print(f"   conda activate {self.env_name}")
        else:
            activation_script = self.env_dir / 'activate_chordmaster.sh'
            if activation_script.exists():
                if os.name == 'nt':
                    print(f"   {self.env_dir}\\activate_chordmaster.bat")
                else:
                    print(f"   source {activation_script}")

        print("\n💡 Next Steps:")
        print("   1. Activate the environment:")
        if env_type == 'conda':
            print(f"      conda activate {self.env_name}")
        else:
            if os.name == 'nt':
                print(f"      {self.env_dir}\\activate_chordmaster.bat")
            else:
                print("      source env/activate_chordmaster.sh")
        print("   2. Verify installation:")
        print("      python quickstart/test_setup.py")
        print("   3. Try the demo:")
        print("      python quickstart/demo.py")

        print("\n📖 Documentation:")
        print("   env/environment_info.json  - Environment details")
        print("   env/requirements.lock      - Locked dependencies")

        print("\n" + "=" * 60)


def main():
    """Main entry point for environment creation."""
    parser = argparse.ArgumentParser(
        description="ChordMaster Virtual Environment Creation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Environment Types:
  auto          Automatically choose best available tool
  venv          Use Python venv (default)
  virtualenv    Use virtualenv package
  conda         Use conda/miniconda
  pipenv        Use pipenv

Examples:
  python env/create_env.py                  # Create default environment
  python env/create_env.py --type conda     # Use conda
  python env/create_env.py --name myenv     # Custom environment name
  python env/create_env.py --type pipenv    # Use pipenv
        """
    )

    parser.add_argument(
        'env_type',
        nargs='?',
        choices=['auto', 'venv', 'virtualenv', 'conda', 'pipenv'],
        default='auto',
        help='Environment type to create (default: auto)'
    )

    parser.add_argument(
        '--name',
        help='Custom environment name'
    )

    parser.add_argument(
        '--output-dir',
        help='Output directory for environment'
    )

    parser.add_argument(
        '--force',
        action='store_true',
        help='Overwrite existing environment'
    )

    args = parser.parse_args()

    try:
        # Initialize environment manager
        manager = EnvironmentManager(args.output_dir)

        # Print header
        manager.print_header()

        # Check for existing environment
        env_path = manager.env_dir / (args.name or manager.env_name)
        if env_path.exists() and not args.force:
            print(f"⚠️  Environment already exists: {env_path}")
            response = input("Overwrite existing environment? (y/n): ").strip().lower()
            if not response.startswith('y'):
                print("Environment creation cancelled.")
                return 0

        # Determine environment type
        env_type = args.env_type
        if env_type == 'auto':
            env_type = manager.choose_environment_tool()
            if not env_type:
                print("❌ No environment creation tools available!")
                print("Please install one of:")
                print("  - conda/miniconda")
                print("  - virtualenv (pip install virtualenv)")
                print("  - Python 3.8+ (for venv)")
                return 1

        print(f"Using environment type: {env_type}")

        # Create environment
        success = manager.run_environment_creation(env_type, args.name)

        if success:
            manager.print_environment_summary(env_type)
            print("\n✅ Environment creation completed successfully!")
            return 0
        else:
            print("\n❌ Environment creation failed!")
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  Environment creation cancelled by user.")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())