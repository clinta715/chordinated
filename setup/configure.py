#!/usr/bin/env python3
"""
ChordMaster Interactive Configuration Script

Interactive configuration tool for customizing ChordMaster settings.
Provides guided setup for all system components with validation and help.

Usage:
    python setup/configure.py                 # Interactive configuration
    python setup/configure.py --section database  # Configure specific section
    python setup/configure.py --reset         # Reset to defaults
    python setup/configure.py --help          # Show help
"""

import argparse
import json
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
import traceback
from dataclasses import dataclass, field

@dataclass
class ConfigOption:
    """Configuration option with metadata."""
    key: str
    value: Any
    type: str
    description: str
    default: Any
    required: bool = False
    choices: List[Any] = field(default_factory=list)
    min_value: Optional[Any] = None
    max_value: Optional[Any] = None
    help_text: str = ""

class InteractiveConfigurator:
    """Interactive configuration handler."""

    def __init__(self, config_dir: Optional[str] = None):
        """Initialize the configurator."""
        self.install_dir = Path(os.getcwd())
        self.config_dir = Path(config_dir or self.install_dir / 'config')
        self.config_file = self.config_dir / 'chordmaster_config.json'

        # Ensure config directory exists
        self.config_dir.mkdir(exist_ok=True)

        # Load existing configuration
        self.config = self.load_config()

        # Define configuration schema
        self.config_schema = self._define_config_schema()

    def _define_config_schema(self) -> Dict[str, Dict[str, ConfigOption]]:
        """Define the complete configuration schema."""
        return {
            'system': {
                'name': ConfigOption(
                    'name', 'ChordMaster', 'str',
                    'System name', 'ChordMaster',
                    help_text='Name displayed in UI and logs'
                ),
                'version': ConfigOption(
                    'version', '1.0.0', 'str',
                    'System version', '1.0.0',
                    help_text='Version number for tracking'
                ),
                'description': ConfigOption(
                    'description', 'Advanced Chord Progression Generation and Analysis System', 'str',
                    'System description', 'Advanced Chord Progression Generation and Analysis System',
                    help_text='Brief description of the system'
                )
            },
            'database': {
                'persist_directory': ConfigOption(
                    'persist_directory', './data/vectors_db', 'str',
                    'Database storage directory', './data/vectors_db',
                    help_text='Directory where vector database files are stored'
                ),
                'collection_name': ConfigOption(
                    'collection_name', 'chord_progressions', 'str',
                    'Default collection name', 'chord_progressions',
                    help_text='Name of the default vector collection'
                ),
                'embedding_dimension': ConfigOption(
                    'embedding_dimension', 128, 'int',
                    'Vector embedding dimension', 128,
                    min_value=64, max_value=1024,
                    help_text='Dimension of vector embeddings (64-1024)'
                ),
                'similarity_metric': ConfigOption(
                    'similarity_metric', 'cosine', 'str',
                    'Similarity metric', 'cosine',
                    choices=['cosine', 'euclidean', 'manhattan'],
                    help_text='Metric used for similarity calculations'
                )
            },
            'generation': {
                'default_key': ConfigOption(
                    'default_key', 'C', 'str',
                    'Default musical key', 'C',
                    choices=['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'],
                    help_text='Default key for chord generation'
                ),
                'default_mode': ConfigOption(
                    'default_mode', 'major', 'str',
                    'Default musical mode', 'major',
                    choices=['major', 'minor', 'dorian', 'phrygian', 'lydian', 'mixolydian', 'locrian', 'harmonic_minor'],
                    help_text='Default musical mode/scale'
                ),
                'default_length': ConfigOption(
                    'default_length', 8, 'int',
                    'Default progression length', 8,
                    min_value=4, max_value=32,
                    help_text='Default number of chords in progressions (4-32)'
                ),
                'default_complexity': ConfigOption(
                    'default_complexity', 3, 'int',
                    'Default complexity level', 3,
                    min_value=1, max_value=5,
                    help_text='Default harmonic complexity level (1-5)'
                ),
                'default_tempo': ConfigOption(
                    'default_tempo', 120, 'int',
                    'Default tempo (BPM)', 120,
                    min_value=60, max_value=200,
                    help_text='Default tempo for generated MIDI files (60-200 BPM)'
                ),
                'use_extensions': ConfigOption(
                    'use_extensions', False, 'bool',
                    'Use chord extensions', False,
                    help_text='Include 7th, 9th, 11th, 13th chords by default'
                ),
                'randomness_factor': ConfigOption(
                    'randomness_factor', 0.5, 'float',
                    'Randomness factor', 0.5,
                    min_value=0.0, max_value=1.0,
                    help_text='Balance between structure and randomness (0.0-1.0)'
                )
            },
            'gui': {
                'enabled': ConfigOption(
                    'enabled', False, 'bool',
                    'Enable GUI interface', False,
                    help_text='Enable the web-based graphical interface'
                ),
                'host': ConfigOption(
                    'host', 'localhost', 'str',
                    'GUI server host', 'localhost',
                    help_text='Host address for GUI server'
                ),
                'port': ConfigOption(
                    'port', 8000, 'int',
                    'GUI server port', 8000,
                    min_value=1024, max_value=65535,
                    help_text='Port number for GUI server (1024-65535)'
                ),
                'debug': ConfigOption(
                    'debug', False, 'bool',
                    'Enable debug mode', False,
                    help_text='Enable debug logging and development features'
                ),
                'reload': ConfigOption(
                    'reload', True, 'bool',
                    'Enable auto-reload', True,
                    help_text='Automatically reload GUI on code changes (development only)'
                )
            },
            'logging': {
                'level': ConfigOption(
                    'level', 'INFO', 'str',
                    'Logging level', 'INFO',
                    choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
                    help_text='Minimum level for log messages'
                ),
                'file': ConfigOption(
                    'file', './logs/chordmaster.log', 'str',
                    'Log file path', './logs/chordmaster.log',
                    help_text='Path to log file'
                ),
                'console': ConfigOption(
                    'console', True, 'bool',
                    'Enable console logging', True,
                    help_text='Log messages to console output'
                ),
                'max_size': ConfigOption(
                    'max_size', 10485760, 'int',  # 10MB
                    'Maximum log file size', 10485760,
                    min_value=1024, max_value=1073741824,  # 1GB
                    help_text='Maximum size of log file before rotation (bytes)'
                )
            }
        }

    def load_config(self) -> Dict[str, Any]:
        """Load existing configuration or create default."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading config: {e}")
                print("   Using default configuration.")

        # Return default configuration structure
        return {
            'system': {'name': 'ChordMaster', 'version': '1.0.0', 'description': 'Advanced Chord Progression Generation and Analysis System'},
            'paths': {
                'install_dir': str(self.install_dir),
                'config_dir': str(self.config_dir),
                'data_dir': str(self.install_dir / 'data'),
                'logs_dir': str(self.install_dir / 'logs'),
                'output_dir': str(self.install_dir / 'output')
            },
            'features': {
                'core_generation': True,
                'vector_database': True,
                'midi_analysis': True,
                'batch_processing': True,
                'gui_interface': False,
                'cli_tools': True,
                'docker_support': False
            },
            'database': {
                'persist_directory': './data/vectors_db',
                'collection_name': 'chord_progressions',
                'embedding_dimension': 128,
                'similarity_metric': 'cosine'
            },
            'generation': {
                'default_key': 'C',
                'default_mode': 'major',
                'default_length': 8,
                'default_complexity': 3,
                'default_tempo': 120,
                'use_extensions': False,
                'randomness_factor': 0.5
            },
            'gui': {
                'enabled': False,
                'host': 'localhost',
                'port': 8000,
                'debug': False,
                'reload': True
            },
            'logging': {
                'level': 'INFO',
                'file': './logs/chordmaster.log',
                'console': True,
                'max_size': 10485760
            }
        }

    def save_config(self) -> bool:
        """Save configuration to file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            print(f"✅ Configuration saved: {self.config_file}")
            return True
        except Exception as e:
            print(f"❌ Error saving configuration: {e}")
            return False

    def print_header(self):
        """Print configuration header."""
        print("=" * 70)
        print("🎵 ChordMaster Interactive Configuration")
        print("=" * 70)
        print(f"Configuration File: {self.config_file}")
        print("=" * 70)

    def display_menu(self) -> str:
        """Display configuration menu and get user choice."""
        print("\n📋 Configuration Sections:")
        print("1. System Settings")
        print("2. Database Configuration")
        print("3. Generation Settings")
        print("4. GUI Configuration")
        print("5. Logging Configuration")
        print("6. All Settings")
        print("7. Save and Exit")
        print("8. Reset to Defaults")
        print("9. Exit without Saving")

        while True:
            try:
                choice = input("\nSelect section (1-9): ").strip()
                if choice in [str(i) for i in range(1, 10)]:
                    return choice
                print("❌ Please enter a number between 1 and 9.")
            except KeyboardInterrupt:
                return '9'

    def get_input_value(self, option: ConfigOption) -> Any:
        """Get input value for a configuration option with validation."""
        while True:
            try:
                # Display current value and help
                current = self.config
                for key in option.key.split('.'):
                    current = current[key]

                print(f"\n🔧 {option.description}")
                print(f"   Current: {current}")
                print(f"   Default: {option.default}")
                if option.help_text:
                    print(f"   Help: {option.help_text}")

                if option.type == 'bool':
                    # Boolean input
                    while True:
                        value = input(f"Enable {option.description.lower()}? (y/n) [current: {str(current).lower()}]: ").strip().lower()
                        if value in ['', 'y', 'n']:
                            break
                        print("❌ Please enter 'y' for yes or 'n' for no.")

                    result = value in ['y', 'true', '1', 'yes'] if value else current
                    print(f"   New value: {result}")
                    return result

                elif option.type == 'int':
                    # Integer input
                    while True:
                        value = input(f"Enter {option.description.lower()} [{option.default}]: ").strip()
                        if not value:
                            return current

                        try:
                            result = int(value)
                            if option.min_value is not None and result < option.min_value:
                                print(f"❌ Value must be >= {option.min_value}")
                                continue
                            if option.max_value is not None and result > option.max_value:
                                print(f"❌ Value must be <= {option.max_value}")
                                continue
                            break
                        except ValueError:
                            print("❌ Please enter a valid integer.")

                    return result

                elif option.type == 'float':
                    # Float input
                    while True:
                        value = input(f"Enter {option.description.lower()} [{option.default}]: ").strip()
                        if not value:
                            return current

                        try:
                            result = float(value)
                            if option.min_value is not None and result < option.min_value:
                                print(f"❌ Value must be >= {option.min_value}")
                                continue
                            if option.max_value is not None and result > option.max_value:
                                print(f"❌ Value must be <= {option.max_value}")
                                continue
                            break
                        except ValueError:
                            print("❌ Please enter a valid number.")

                    return result

                elif option.type == 'str':
                    # String input
                    if option.choices:
                        print(f"   Available options: {', '.join(option.choices)}")

                    value = input(f"Enter {option.description.lower()} [{option.default}]: ").strip()
                    if not value:
                        return current

                    if option.choices and value not in option.choices:
                        print(f"❌ Value must be one of: {', '.join(option.choices)}")
                        continue

                    return value

            except KeyboardInterrupt:
                print("\n⚠️  Configuration interrupted.")
                return None

    def configure_section(self, section_name: str) -> bool:
        """Configure a specific section."""
        if section_name not in self.config_schema:
            print(f"❌ Unknown section: {section_name}")
            return False

        print(f"\n🔧 Configuring {section_name.upper()} Section")
        print("-" * 50)

        section_schema = self.config_schema[section_name]
        modified = False

        for key, option in section_schema.items():
            current_value = self.get_input_value(option)
            if current_value is None:
                return False

            if current_value != option.default or key not in str(self.config):
                # Update configuration
                keys = key.split('.')
                config_ref = self.config
                for k in keys[:-1]:
                    if k not in config_ref:
                        config_ref[k] = {}
                    config_ref = config_ref[k]
                config_ref[keys[-1]] = current_value
                modified = True
                print(f"✅ Updated {option.description}")

        return modified

    def configure_all_sections(self) -> bool:
        """Configure all sections."""
        print("\n🔧 Configuring All Sections")
        print("-" * 50)

        modified = False
        for section_name in self.config_schema.keys():
            if self.configure_section(section_name):
                modified = True

        return modified

    def reset_to_defaults(self) -> bool:
        """Reset configuration to defaults."""
        print("\n🔄 Resetting to Default Configuration")
        print("-" * 50)

        # Confirm reset
        response = input("This will reset ALL settings to defaults. Continue? (y/n): ").strip().lower()
        if not response.startswith('y'):
            print("Reset cancelled.")
            return False

        # Reset to default configuration
        self.config = self.load_config()
        print("✅ Configuration reset to defaults.")
        return True

    def validate_configuration(self) -> bool:
        """Validate current configuration."""
        print("\n🔍 Validating Configuration")
        print("-" * 50)

        errors = []

        # Check required sections
        required_sections = ['system', 'database', 'generation']
        for section in required_sections:
            if section not in self.config:
                errors.append(f"Missing required section: {section}")

        # Check paths
        if 'paths' in self.config:
            for path_key, path_value in self.config['paths'].items():
                path_obj = Path(path_value)
                if not path_obj.exists():
                    try:
                        path_obj.parent.mkdir(parents=True, exist_ok=True)
                    except Exception:
                        errors.append(f"Cannot create directory: {path_value}")

        # Check GUI configuration if enabled
        if self.config.get('gui', {}).get('enabled', False):
            gui_config = self.config.get('gui', {})
            if not gui_config.get('host'):
                errors.append("GUI host not specified")
            if not (1024 <= gui_config.get('port', 8000) <= 65535):
                errors.append("GUI port must be between 1024 and 65535")

        if errors:
            print("❌ Validation Errors:")
            for error in errors:
                print(f"   • {error}")
            return False

        print("✅ Configuration validation passed!")
        return True

    def run_configuration(self, mode: str = 'interactive') -> bool:
        """Run the configuration process."""
        print(f"\n🚀 Starting {mode} configuration...")

        try:
            if mode == 'interactive':
                while True:
                    choice = self.display_menu()

                    if choice == '1':
                        self.configure_section('system')
                    elif choice == '2':
                        self.configure_section('database')
                    elif choice == '3':
                        self.configure_section('generation')
                    elif choice == '4':
                        self.configure_section('gui')
                    elif choice == '5':
                        self.configure_section('logging')
                    elif choice == '6':
                        self.configure_all_sections()
                    elif choice == '7':
                        if self.validate_configuration() and self.save_config():
                            print("\n✅ Configuration completed and saved!")
                            break
                    elif choice == '8':
                        self.reset_to_defaults()
                    elif choice == '9':
                        print("\n👋 Configuration cancelled.")
                        break

            elif mode == 'validate':
                return self.validate_configuration()

            elif mode == 'reset':
                return self.reset_to_defaults() and self.save_config()

            return True

        except KeyboardInterrupt:
            print("\n\n⚠️  Configuration interrupted by user.")
            return False
        except Exception as e:
            print(f"\n❌ Configuration failed with error: {e}")
            traceback.print_exc()
            return False


def main():
    """Main entry point for configuration script."""
    parser = argparse.ArgumentParser(
        description="ChordMaster Interactive Configuration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Configuration Modes:
  interactive    Interactive configuration (default)
  validate       Validate current configuration
  reset          Reset to default settings

Examples:
  python setup/configure.py                 # Interactive configuration
  python setup/configure.py --section database  # Configure database only
  python setup/configure.py --validate      # Validate configuration
  python setup/configure.py --reset         # Reset to defaults
        """
    )

    parser.add_argument(
        'mode',
        nargs='?',
        choices=['interactive', 'validate', 'reset'],
        default='interactive',
        help='Configuration mode (default: interactive)'
    )

    parser.add_argument(
        '--section',
        choices=['system', 'database', 'generation', 'gui', 'logging'],
        help='Configure specific section only'
    )

    parser.add_argument(
        '--config-file',
        help='Path to configuration file'
    )

    args = parser.parse_args()

    try:
        # Initialize configurator
        configurator = InteractiveConfigurator()

        # Print header
        configurator.print_header()

        # Section-specific configuration
        if args.section:
            success = configurator.configure_section(args.section)
            if success:
                configurator.validate_configuration()
                configurator.save_config()
                print(f"\n✅ {args.section.title()} configuration updated!")
                return 0
            else:
                print(f"\n❌ {args.section.title()} configuration failed!")
                return 1

        # Run configuration
        success = configurator.run_configuration(args.mode)

        if success:
            print("\n✅ ChordMaster configuration completed successfully!")
            return 0
        else:
            print("\n❌ ChordMaster configuration failed!")
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  Configuration cancelled by user.")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())