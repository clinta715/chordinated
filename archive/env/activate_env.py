#!/usr/bin/env python3
"""
ChordMaster Environment Activation Script

Activates and manages ChordMaster virtual environments.
Provides cross-platform environment activation and verification.

Usage:
    python env/activate_env.py                # Activate default environment
    python env/activate_env.py --list         # List available environments
    python env/activate_env.py --info         # Show environment information
    python env/activate_env.py --name myenv   # Activate specific environment
    python env/activate_env.py --help         # Show help
"""

import argparse
import json
import os
import sys
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any, List
import traceback
import time

class EnvironmentActivator:
    """Environment activation and management handler."""

    def __init__(self, env_dir: Optional[str] = None):
        """Initialize environment activator."""
        self.install_dir = Path(os.getcwd())
        self.env_dir = Path(env_dir or self.install_dir / 'env')
        self.current_env = None

    def print_header(self):
        """Print activation header."""
        print("=" * 60)
        print("🔄 ChordMaster Environment Activation")
        print("=" * 60)
        print(f"Installation Directory: {self.install_dir}")
        print(f"Environment Directory: {self.env_dir}")
        print("=" * 60)

    def list_environments(self) -> List[Dict[str, Any]]:
        """List all available environments."""
        environments = []

        if not self.env_dir.exists():
            return environments

        # Look for environment directories
        for item in self.env_dir.iterdir():
            if item.is_dir():
                env_info = self.get_environment_info(item.name)
                if env_info:
                    environments.append(env_info)

        # Also check for conda environments
        try:
            result = subprocess.run(['conda', 'env', 'list', '--json'],
                                  capture_output=True, text=True)
            if result.returncode == 0:
                conda_envs = json.loads(result.stdout)
                for env in conda_envs.get('envs', []):
                    env_path = Path(env)
                    env_name = env_path.name
                    env_info = self.get_environment_info(env_name)
                    if env_info:
                        environments.append(env_info)
        except (subprocess.CalledProcessError, FileNotFoundError, json.JSONDecodeError):
            pass

        return environments

    def get_environment_info(self, env_name: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific environment."""
        # Check for environment info file
        info_file = self.env_dir / env_name / 'environment_info.json'
        if info_file.exists():
            try:
                with open(info_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass

        # Check for conda environment
        try:
            result = subprocess.run(['conda', 'env', 'list', '--json'],
                                  capture_output=True, text=True)
            if result.returncode == 0:
                conda_envs = json.loads(result.stdout)
                for env in conda_envs.get('envs', []):
                    env_path = Path(env)
                    if env_path.name == env_name:
                        return {
                            'environment_name': env_name,
                            'tool': 'conda',
                            'path': env,
                            'python_executable': 'python',
                            'chordmaster_path': str(self.install_dir)
                        }
        except (subprocess.CalledProcessError, FileNotFoundError, json.JSONDecodeError):
            pass

        return None

    def detect_current_environment(self) -> Optional[str]:
        """Detect currently active environment."""
        # Check for conda environment
        try:
            result = subprocess.run(['conda', 'info', '--json'],
                                  capture_output=True, text=True)
            if result.returncode == 0:
                conda_info = json.loads(result.stdout)
                active_env = conda_info.get('active_environment')
                if active_env:
                    env_path = Path(active_env)
                    env_name = env_path.name
                    if 'chordmaster' in env_name.lower():
                        return env_name
        except (subprocess.CalledProcessError, FileNotFoundError, json.JSONDecodeError):
            pass

        # Check for virtual environment
        if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
            # We're in a virtual environment
            env_path = Path(sys.prefix)
            if self.env_dir in env_path.parents or env_path.parent == self.env_dir:
                return env_path.name

        return None

    def activate_conda_environment(self, env_name: str) -> bool:
        """Activate conda environment."""
        print(f"🐍 Activating conda environment: {env_name}")

        try:
            # Check if environment exists
            result = subprocess.run(['conda', 'env', 'list'],
                                  capture_output=True, text=True)
            if env_name not in result.stdout:
                print(f"❌ Conda environment '{env_name}' not found!")
                return False

            # Activate environment
            subprocess.check_call(['conda', 'activate', env_name])

            print(f"✅ Conda environment '{env_name}' activated!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Error activating conda environment: {e}")
            return False

    def activate_virtual_environment(self, env_name: str) -> bool:
        """Activate virtual environment."""
        print(f"📦 Activating virtual environment: {env_name}")

        try:
            env_path = self.env_dir / env_name

            if not env_path.exists():
                print(f"❌ Environment '{env_name}' not found at {env_path}")
                return False

            # Get activation script
            if os.name == 'nt':
                activate_script = env_path / 'Scripts' / 'activate.bat'
                python_exe = env_path / 'Scripts' / 'python.exe'
            else:
                activate_script = env_path / 'bin' / 'activate'
                python_exe = env_path / 'bin' / 'python'

            if not activate_script.exists():
                print(f"❌ Activation script not found: {activate_script}")
                return False

            # Source activation script
            if os.name == 'nt':
                # Windows batch activation
                subprocess.check_call([str(activate_script)], shell=True)
            else:
                # Unix shell activation
                subprocess.check_call([str(activate_script)], shell=True)

            print(f"✅ Virtual environment '{env_name}' activated!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Error activating virtual environment: {e}")
            return False

    def activate_pipenv_environment(self, env_name: str) -> bool:
        """Activate pipenv environment."""
        print(f"📦 Activating pipenv environment: {env_name}")

        try:
            env_path = self.env_dir / env_name

            if not env_path.exists():
                print(f"❌ Pipenv environment '{env_name}' not found!")
                return False

            # Use pipenv shell
            subprocess.check_call(['pipenv', 'shell'], cwd=str(env_path))

            print(f"✅ Pipenv environment '{env_name}' activated!")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Error activating pipenv environment: {e}")
            return False

    def activate_environment(self, env_name: str) -> bool:
        """Activate specified environment."""
        print(f"\n🔄 Activating environment: {env_name}")

        # Get environment info
        env_info = self.get_environment_info(env_name)
        if not env_info:
            print(f"❌ Environment '{env_name}' not found!")
            return False

        tool = env_info.get('tool', 'unknown')

        # Activate based on tool
        if tool == 'conda':
            return self.activate_conda_environment(env_name)
        elif tool == 'pipenv':
            return self.activate_pipenv_environment(env_name)
        else:
            return self.activate_virtual_environment(env_name)

    def verify_environment(self, env_name: str) -> bool:
        """Verify environment is properly set up."""
        print(f"\n🔍 Verifying environment: {env_name}")

        env_info = self.get_environment_info(env_name)
        if not env_info:
            print("❌ Environment not found!")
            return False

        print(f"   Environment: {env_name}")
        print(f"   Tool: {env_info.get('tool', 'unknown')}")
        print(f"   Path: {env_info.get('path', 'unknown')}")

        # Test Python executable
        python_exe = env_info.get('python_executable', 'python')
        try:
            result = subprocess.run([python_exe, '--version'],
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"   Python: {result.stdout.strip()}")
            else:
                print(f"   Python: ❌ Not working")
                return False
        except Exception:
            print(f"   Python: ❌ Not accessible")
            return False

        # Test ChordMaster modules
        try:
            if os.name == 'nt':
                activate_cmd = f'"{python_exe}" -c "import music21, chromadb, numpy; print(\'✅ Dependencies OK\')"'
            else:
                activate_cmd = f'{python_exe} -c "import music21, chromadb, numpy; print(\'✅ Dependencies OK\')"'

            result = subprocess.run(activate_cmd, shell=True,
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"   Dependencies: ✅ OK")
            else:
                print(f"   Dependencies: ❌ Missing ({result.stderr.strip()})")
                return False
        except Exception:
            print(f"   Dependencies: ❌ Cannot test")
            return False

        # Test ChordMaster path
        chordmaster_path = env_info.get('chordmaster_path', str(self.install_dir))
        if Path(chordmaster_path).exists():
            print(f"   ChordMaster Path: ✅ {chordmaster_path}")
        else:
            print(f"   ChordMaster Path: ❌ {chordmaster_path}")
            return False

        print("✅ Environment verification passed!")
        return True

    def create_activation_shortcuts(self, env_name: str) -> bool:
        """Create activation shortcuts."""
        print(f"\n🔗 Creating activation shortcuts for: {env_name}")

        try:
            # Create desktop shortcuts or activation scripts
            if os.name == 'nt':
                # Windows shortcuts
                shortcut_content = f'''@echo off
REM ChordMaster Environment Activation
echo Activating ChordMaster environment: {env_name}
call conda activate {env_name}
echo Environment activated!
'''

                shortcut_file = self.env_dir / f'activate_{env_name}.bat'
                with open(shortcut_file, 'w') as f:
                    f.write(shortcut_content)

                print(f"   ✅ Created Windows shortcut: {shortcut_file}")
            else:
                # Unix shortcuts
                shortcut_content = f'''#!/bin/bash
# ChordMaster Environment Activation
echo "Activating ChordMaster environment: {env_name}"
source $(conda info --base)/etc/profile.d/conda.sh
conda activate {env_name}
echo "Environment activated!"
'''

                shortcut_file = self.env_dir / f'activate_{env_name}.sh'
                with open(shortcut_file, 'w') as f:
                    f.write(shortcut_content)

                os.chmod(shortcut_file, 0o755)
                print(f"   ✅ Created Unix shortcut: {shortcut_file}")

            return True

        except Exception as e:
            print(f"❌ Error creating shortcuts: {e}")
            return False

    def show_environment_status(self):
        """Show current environment status."""
        print("\n📊 Environment Status")
        print("-" * 40)

        current_env = self.detect_current_environment()
        if current_env:
            print(f"   Active Environment: ✅ {current_env}")
            self.verify_environment(current_env)
        else:
            print("   Active Environment: ❌ None")

        print("\n   Available Environments:")
        environments = self.list_environments()
        if environments:
            for env in environments:
                env_name = env.get('environment_name', 'Unknown')
                tool = env.get('tool', 'Unknown')
                print(f"     📦 {env_name} ({tool})")
        else:
            print("     ❌ No environments found")

    def run_activation(self, env_name: Optional[str] = None) -> bool:
        """Run environment activation process."""
        print("\n🚀 Starting environment activation...")

        # List environments if none specified
        if not env_name:
            environments = self.list_environments()
            if not environments:
                print("❌ No environments found!")
                print("   Please create an environment first:")
                print("   python env/create_env.py")
                return False

            print("Available environments:")
            for i, env in enumerate(environments, 1):
                env_name = env.get('environment_name', 'Unknown')
                tool = env.get('tool', 'Unknown')
                print(f"   {i}. {env_name} ({tool})")

            try:
                choice = input("Select environment (1-" + str(len(environments)) + "): ").strip()
                if not choice.isdigit() or not (1 <= int(choice) <= len(environments)):
                    print("❌ Invalid choice!")
                    return False
                env_name = environments[int(choice) - 1]['environment_name']
            except (ValueError, KeyboardInterrupt):
                print("❌ Invalid input!")
                return False

        # Ensure env_name is non-None for subsequent calls
        if env_name is None:
            print("❌ No environment selected!")
            return False
        env_name_str: str = env_name

        # Activate environment
        success = self.activate_environment(env_name_str)
        if not success:
            return False

        # Verify activation
        time.sleep(1)  # Wait for activation to complete
        if self.verify_environment(env_name_str):
            print("\n✅ Environment activated successfully!")
            print("\n💡 You can now use ChordMaster:")
            print("   python quickstart/demo.py")
            print("   python quickstart/start_cli.py")
            print("   python quickstart/start_gui.py")
        # Create shortcuts
        self.create_activation_shortcuts(env_name_str)

        return True

    def run_list_environments(self) -> bool:
        """List all available environments."""
        print("\n📋 Available Environments")
        print("-" * 40)

        environments = self.list_environments()
        if not environments:
            print("❌ No environments found!")
            print("   Create one with: python env/create_env.py")
            return False

        for env in environments:
            env_name = env.get('environment_name', 'Unknown')
            tool = env.get('tool', 'Unknown')
            path = env.get('path', 'Unknown')

            print(f"\n📦 {env_name}")
            print(f"   Tool: {tool}")
            print(f"   Path: {path}")

            # Show activation command
            if tool == 'conda':
                print(f"   Activate: conda activate {env_name}")
            else:
                print(f"   Activate: source {self.env_dir}/activate_{env_name}.sh")

        return True

    def run_environment_info(self, env_name: Optional[str] = None) -> bool:
        """Show detailed environment information."""
        print("\n📊 Environment Information")
        print("-" * 40)

        if not env_name:
            # Show current environment info
            current_env = self.detect_current_environment()
            if current_env:
                env_name = current_env
            else:
                print("❌ No active environment detected!")
                return False

        env_info = self.get_environment_info(env_name)
        if not env_info:
            print(f"❌ Environment '{env_name}' not found!")
            return False

        print(f"Name: {env_info.get('environment_name', 'Unknown')}")
        print(f"Tool: {env_info.get('tool', 'Unknown')}")
        print(f"Path: {env_info.get('path', 'Unknown')}")
        print(f"Python: {env_info.get('python_executable', 'Unknown')}")
        print(f"ChordMaster: {env_info.get('chordmaster_path', 'Unknown')}")

        # Test environment
        self.verify_environment(env_name)

        return True


def main():
    """Main entry point for environment activation."""
    parser = argparse.ArgumentParser(
        description="ChordMaster Environment Activation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Environment Commands:
  activate      Activate environment (default)
  list          List available environments
  info          Show environment information
  status        Show current environment status

Examples:
  python env/activate_env.py                # Activate default environment
  python env/activate_env.py --list         # List environments
  python env/activate_env.py --name myenv   # Activate specific environment
  python env/activate_env.py --info         # Show environment info
        """
    )

    parser.add_argument(
        'command',
        nargs='?',
        choices=['activate', 'list', 'info', 'status'],
        default='activate',
        help='Environment command to run (default: activate)'
    )

    parser.add_argument(
        '--name',
        help='Environment name to activate'
    )

    parser.add_argument(
        '--verify',
        action='store_true',
        help='Verify environment after activation'
    )

    args = parser.parse_args()

    try:
        # Initialize activator
        activator = EnvironmentActivator()

        # Print header
        activator.print_header()

        # Run requested command
        if args.command == 'activate':
            success = activator.run_activation(args.name)
        elif args.command == 'list':
            success = activator.run_list_environments()
        elif args.command == 'info':
            success = activator.run_environment_info(args.name)
        elif args.command == 'status':
            activator.show_environment_status()
            success = True

        if success:
            print("\n✅ Environment operation completed successfully!")
            return 0
        else:
            print("\n❌ Environment operation failed!")
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  Environment activation cancelled by user.")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())