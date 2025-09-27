#!/usr/bin/env python3
"""
ChordMaster Main Setup Script

Comprehensive setup configuration for the ChordMaster system.
Handles initial configuration, environment setup, and system validation.

Usage:
    python setup/setup.py                     # Interactive setup
    python setup/setup.py --auto              # Automatic setup
    python setup/setup.py --help              # Show help
"""

import argparse
import json
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional
import traceback

class ChordMasterSetup:
    """Main setup class for ChordMaster configuration."""

    def __init__(self, setup_dir: Optional[str] = None):
        """Initialize the setup handler."""
        self.setup_dir = Path(setup_dir or os.getcwd()) / 'setup'
        self.install_dir = self.setup_dir.parent
        self.config_dir = self.install_dir / 'config'

        # Ensure config directory exists
        self.config_dir.mkdir(exist_ok=True)

        # Configuration templates
        self.config_templates = {
            'main': self._get_main_config_template(),
            'database': self._get_database_config_template(),
            'generation': self._get_generation_config_template(),
            'gui': self._get_gui_config_template(),
            'cli': self._get_cli_config_template()
        }

    def _get_main_config_template(self) -> Dict[str, Any]:
        """Get main configuration template."""
        return {
            "system": {
                "name": "ChordMaster",
                "version": "1.0.0",
                "description": "Advanced Chord Progression Generation and Analysis System"
            },
            "paths": {
                "install_dir": str(self.install_dir),
                "config_dir": str(self.config_dir),
                "data_dir": str(self.install_dir / "data"),
                "logs_dir": str(self.install_dir / "logs"),
                "output_dir": str(self.install_dir / "output")
            },
            "features": {
                "core_generation": True,
                "vector_database": True,
                "midi_analysis": True,
                "batch_processing": True,
                "gui_interface": False,
                "cli_tools": True,
                "docker_support": False
            },
            "logging": {
                "level": "INFO",
                "file": "logs/chordmaster.log",
                "console": True,
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            }
        }

    def _get_database_config_template(self) -> Dict[str, Any]:
        """Get database configuration template."""
        return {
            "vector_database": {
                "provider": "chromadb",
                "persist_directory": "data/vectors_db",
                "collection_name": "chord_progressions",
                "embedding_dimension": 128,
                "similarity_metric": "cosine",
                "batch_size": 100
            },
            "backup": {
                "enabled": True,
                "directory": "data/backups",
                "frequency": "daily",
                "retention_days": 30
            }
        }

    def _get_generation_config_template(self) -> Dict[str, Any]:
        """Get generation configuration template."""
        return {
            "generation": {
                "default_key": "C",
                "default_mode": "major",
                "default_length": 8,
                "default_complexity": 3,
                "default_tempo": 120,
                "max_length": 32,
                "max_complexity": 5,
                "use_extensions": False,
                "randomness_factor": 0.5
            },
            "modes": {
                "major": {"enabled": True, "description": "Standard major scale"},
                "minor": {"enabled": True, "description": "Natural minor scale"},
                "dorian": {"enabled": True, "description": "Dorian mode"},
                "phrygian": {"enabled": True, "description": "Phrygian mode"},
                "lydian": {"enabled": True, "description": "Lydian mode"},
                "mixolydian": {"enabled": True, "description": "Mixolydian mode"},
                "locrian": {"enabled": True, "description": "Locrian mode"},
                "harmonic_minor": {"enabled": True, "description": "Harmonic minor scale"}
            },
            "constraints": {
                "circle_of_fifths": True,
                "voice_leading": True,
                "cadence_enforcement": True,
                "secondary_dominants": False,
                "modulation": False
            }
        }

    def _get_gui_config_template(self) -> Dict[str, Any]:
        """Get GUI configuration template."""
        return {
            "gui": {
                "enabled": False,
                "host": "localhost",
                "port": 8000,
                "debug": False,
                "reload": True,
                "workers": 1
            },
            "web_interface": {
                "title": "ChordMaster",
                "theme": "default",
                "language": "en",
                "max_file_size": "50MB",
                "upload_formats": ["mid", "midi", "json", "csv"]
            },
            "api": {
                "base_url": "http://localhost:8000/api",
                "timeout": 30,
                "rate_limit": 100
            }
        }

    def _get_cli_config_template(self) -> Dict[str, Any]:
        """Get CLI configuration template."""
        return {
            "cli": {
                "enabled": True,
                "interactive": True,
                "verbose": False,
                "color_output": True,
                "output_format": "table",
                "default_tool": "generator"
            },
            "tools": {
                "generator": {
                    "default_key": "C",
                    "default_mode": "major",
                    "default_length": 8,
                    "default_complexity": 3
                },
                "batch": {
                    "default_count": 10,
                    "default_output_dir": "output/batch"
                },
                "database": {
                    "default_collection": "chord_progressions",
                    "default_persist_dir": "data/vectors_db"
                }
            }
        }

    def print_header(self):
        """Print setup header."""
        print("=" * 70)
        print("🎵 ChordMaster Setup Configuration")
        print("=" * 70)
        print(f"Setup Directory: {self.setup_dir}")
        print(f"Install Directory: {self.install_dir}")
        print(f"Config Directory: {self.config_dir}")
        print("=" * 70)

    def check_existing_config(self) -> bool:
        """Check if configuration already exists."""
        config_file = self.config_dir / 'chordmaster_config.json'
        return config_file.exists()

    def load_existing_config(self) -> Optional[Dict[str, Any]]:
        """Load existing configuration."""
        config_file = self.config_dir / 'chordmaster_config.json'

        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading existing config: {e}")
                return None
        return None

    def save_config(self, config: Dict[str, Any]) -> bool:
        """Save configuration to file."""
        config_file = self.config_dir / 'chordmaster_config.json'

        try:
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            print(f"✅ Configuration saved: {config_file}")
            return True
        except Exception as e:
            print(f"❌ Error saving configuration: {e}")
            return False

    def merge_configs(self, base_config: Dict[str, Any], updates: Dict[str, Any]) -> Dict[str, Any]:
        """Merge configuration dictionaries."""
        def merge_dicts(base: Dict, update: Dict) -> Dict:
            result = base.copy()
            for key, value in update.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = merge_dicts(result[key], value)
                else:
                    result[key] = value
            return result

        return merge_dicts(base_config, updates)

    def interactive_config_setup(self) -> Dict[str, Any]:
        """Interactive configuration setup."""
        print("\n🔧 Interactive Configuration Setup")
        print("-" * 40)

        config = self.config_templates['main'].copy()

        # System configuration
        print("\n📋 System Configuration:")
        config['system']['name'] = input("System name [ChordMaster]: ").strip() or "ChordMaster"
        config['system']['version'] = input("Version [1.0.0]: ").strip() or "1.0.0"

        # Feature selection
        print("\n🎛️  Feature Selection:")
        features = config['features']
        features['gui_interface'] = input("Enable GUI interface? (y/n) [n]: ").lower().startswith('y')
        features['docker_support'] = input("Enable Docker support? (y/n) [n]: ").lower().startswith('y')

        # Database configuration
        print("\n💾 Database Configuration:")
        db_config = self.config_templates['database']
        db_dir = input("Vector database directory [data/vectors_db]: ").strip()
        if db_dir:
            db_config['vector_database']['persist_directory'] = db_dir
        config['database'] = db_config

        # Generation configuration
        print("\n🎼 Generation Configuration:")
        gen_config = self.config_templates['generation']
        gen_config['generation']['default_key'] = input("Default key [C]: ").strip().upper() or "C"
        gen_config['generation']['default_mode'] = input("Default mode [major]: ").strip() or "major"
        config['generation'] = gen_config

        # GUI configuration
        if features['gui_interface']:
            gui_config = self.config_templates['gui']
            gui_port = input("GUI port [8000]: ").strip()
            if gui_port:
                gui_config['gui']['port'] = int(gui_port)
            config['gui'] = gui_config

        return config

    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate configuration structure."""
        print("🔍 Validating configuration...")

        required_sections = ['system', 'paths', 'features', 'database', 'generation']

        for section in required_sections:
            if section not in config:
                print(f"❌ Missing required section: {section}")
                return False

        # Validate paths
        for path_key, path_value in config['paths'].items():
            path_obj = Path(path_value)
            try:
                path_obj.parent.mkdir(parents=True, exist_ok=True)
                if not path_obj.parent.exists():
                    print(f"❌ Cannot create directory: {path_obj.parent}")
                    return False
            except Exception as e:
                print(f"❌ Invalid path {path_key}: {e}")
                return False

        print("✅ Configuration validation passed!")
        return True

    def create_directories(self, config: Dict[str, Any]) -> bool:
        """Create necessary directories."""
        print("📁 Creating directories...")

        try:
            for path_key, path_value in config['paths'].items():
                path_obj = Path(path_value)
                path_obj.mkdir(parents=True, exist_ok=True)
                print(f"   ✅ {path_key}: {path_obj}")

            # Create additional data directories
            data_dirs = [
                config['database']['vector_database']['persist_directory'],
                config['database']['backup']['directory'],
                config['generation'].get('output_directory', 'output/generation'),
                config['cli'].get('output_directory', 'output/cli') if 'cli' in config else 'output/cli'
            ]

            for data_dir in data_dirs:
                if data_dir:
                    Path(data_dir).mkdir(parents=True, exist_ok=True)
                    print(f"   ✅ {data_dir}")

            print("✅ All directories created successfully!")
            return True

        except Exception as e:
            print(f"❌ Error creating directories: {e}")
            return False

    def create_sample_data(self) -> bool:
        """Create sample data and configurations."""
        print("📊 Creating sample data...")

        try:
            # Create sample MIDI files directory
            sample_dir = self.install_dir / 'data' / 'samples'
            sample_dir.mkdir(parents=True, exist_ok=True)

            # Create sample configuration files
            sample_configs = {
                'generation_presets.json': {
                    "presets": {
                        "pop_progression": {
                            "key": "C",
                            "mode": "major",
                            "length": 8,
                            "complexity": 2,
                            "use_extensions": False
                        },
                        "jazz_progression": {
                            "key": "Bb",
                            "mode": "dorian",
                            "length": 16,
                            "complexity": 4,
                            "use_extensions": True
                        },
                        "classical_progression": {
                            "key": "A",
                            "mode": "harmonic_minor",
                            "length": 12,
                            "complexity": 3,
                            "use_extensions": False
                        }
                    }
                }
            }

            for filename, content in sample_configs.items():
                config_file = self.config_dir / filename
                if not config_file.exists():
                    with open(config_file, 'w') as f:
                        json.dump(content, f, indent=2)
                    print(f"   ✅ {filename}")

            print("✅ Sample data created successfully!")
            return True

        except Exception as e:
            print(f"❌ Error creating sample data: {e}")
            return False

    def run_system_checks(self) -> bool:
        """Run system compatibility checks."""
        print("🔍 Running system checks...")

        checks = []

        # Check Python version
        python_version = sys.version_info
        checks.append((
            python_version >= (3, 8),
            f"Python {python_version.major}.{python_version.minor} >= 3.8",
            "Python 3.8+ is required"
        ))

        # Check required directories
        required_dirs = ['config', 'data', 'logs', 'output']
        for dir_name in required_dirs:
            dir_path = self.install_dir / dir_name
            checks.append((
                dir_path.exists() or dir_path.mkdir(parents=True, exist_ok=True),
                f"Directory {dir_name} exists",
                f"Cannot create {dir_name} directory"
            ))

        # Check write permissions
        test_file = self.config_dir / 'write_test.tmp'
        try:
            test_file.write_text('test')
            test_file.unlink()
            checks.append((
                True,
                "Write permissions OK",
                "Cannot write to config directory"
            ))
        except Exception:
            checks.append((
                False,
                "Write permissions OK",
                "Cannot write to config directory"
            ))

        # Report results
        all_passed = True
        for passed, success_msg, error_msg in checks:
            if passed:
                print(f"   ✅ {success_msg}")
            else:
                print(f"   ❌ {error_msg}")
                all_passed = False

        return all_passed

    def print_setup_summary(self, config: Dict[str, Any]):
        """Print setup summary."""
        print("\n" + "=" * 70)
        print("🎉 ChordMaster Setup Complete!")
        print("=" * 70)

        print(f"System: {config['system']['name']} v{config['system']['version']}")
        print(f"Installation: {config['paths']['install_dir']}")
        print(f"Configuration: {config['paths']['config_dir']}")

        print("\n📁 Directory Structure:")
        for path_key, path_value in config['paths'].items():
            print(f"   {path_key}: {path_value}")

        print("\n🎛️  Enabled Features:")
        for feature, enabled in config['features'].items():
            if enabled:
                print(f"   ✅ {feature}")

        print("\n🚀 Next Steps:")
        print("   1. Run installation: python setup/install.py")
        print("   2. Try quick start: python quickstart/demo.py")
        print("   3. Start CLI: python -m chordmaster.cli --help")
        if config['features']['gui_interface']:
            print("   4. Launch GUI: python quickstart/start_gui.py")

        print("\n📖 Documentation:")
        print("   README.md              - Main documentation")
        print("   docs/                  - Detailed guides")
        print("   config/chordmaster_config.json - Configuration")

        print("\n" + "=" * 70)

    def run_setup(self, mode: str = 'interactive') -> bool:
        """Run the complete setup process."""
        print(f"\n🚀 Starting {mode} setup...")

        try:
            # Step 1: System checks
            print("\n📋 System Checks:")
            if not self.run_system_checks():
                print("❌ System checks failed!")
                return False

            # Step 2: Configuration setup
            if mode == 'interactive':
                config = self.interactive_config_setup()
            else:
                # Use default configuration
                config = self.config_templates['main'].copy()
                config['database'] = self.config_templates['database']
                config['generation'] = self.config_templates['generation']
                config['cli'] = self.config_templates['cli']
                if config['features']['gui_interface']:
                    config['gui'] = self.config_templates['gui']

            # Step 3: Validate configuration
            print("\n🔍 Validating configuration...")
            if not self.validate_config(config):
                return False

            # Step 4: Create directories
            print("\n📁 Creating directories...")
            if not self.create_directories(config):
                return False

            # Step 5: Create sample data
            print("\n📊 Creating sample data...")
            if not self.create_sample_data():
                return False

            # Step 6: Save configuration
            print("\n💾 Saving configuration...")
            if not self.save_config(config):
                return False

            # Step 7: Setup summary
            self.print_setup_summary(config)

            return True

        except KeyboardInterrupt:
            print("\n\n⚠️  Setup interrupted by user.")
            return False
        except Exception as e:
            print(f"\n❌ Setup failed with error: {e}")
            traceback.print_exc()
            return False


def main():
    """Main entry point for setup script."""
    parser = argparse.ArgumentParser(
        description="ChordMaster Setup Configuration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Setup Modes:
  interactive    Interactive setup with prompts (default)
  auto           Automatic setup with defaults
  validate       Validate existing configuration

Examples:
  python setup/setup.py                     # Interactive setup
  python setup/setup.py --auto              # Automatic setup
  python setup/setup.py --validate          # Validate configuration
        """
    )

    parser.add_argument(
        'mode',
        nargs='?',
        choices=['interactive', 'auto', 'validate'],
        default='interactive',
        help='Setup mode (default: interactive)'
    )

    parser.add_argument(
        '--config-file',
        help='Custom configuration file path'
    )

    parser.add_argument(
        '--skip-validation',
        action='store_true',
        help='Skip configuration validation'
    )

    args = parser.parse_args()

    try:
        # Initialize setup
        setup = ChordMasterSetup()

        # Print header
        setup.print_header()

        # Check existing configuration
        if setup.check_existing_config():
            print("⚠️  Existing configuration found!")
            existing = setup.load_existing_config()
            if existing:
                print(f"   System: {existing.get('system', {}).get('name', 'Unknown')}")

            response = input("Do you want to continue and overwrite? (y/n) [n]: ").lower()
            if not response.startswith('y'):
                print("Setup cancelled.")
                return 0

        # Run setup
        if args.mode == 'validate':
            # Validation mode
            if setup.check_existing_config():
                config = setup.load_existing_config()
                if config and setup.validate_config(config):
                    print("✅ Configuration is valid!")
                    return 0
                else:
                    print("❌ Configuration validation failed!")
                    return 1
            else:
                print("❌ No configuration file found!")
                return 1

        success = setup.run_setup(args.mode)

        if success:
            print("\n✅ ChordMaster setup completed successfully!")
            return 0
        else:
            print("\n❌ ChordMaster setup failed!")
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  Setup cancelled by user.")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())