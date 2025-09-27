"""
ChordMaster CLI Base Framework

This module provides the foundation for all ChordMaster CLI tools with:
- Standardized argument parsing with JSON schema validation
- Parameter serialization/deserialization
- Plugin loading and discovery
- Common CLI utilities and error handling
- Inter-process communication support
"""

import argparse
import json
import sys
import os
from typing import Dict, Any, List, Optional, Type, Callable
from pathlib import Path
from abc import ABC, abstractmethod
import logging
from dataclasses import dataclass, asdict
from datetime import datetime
import traceback

# Third-party imports
try:
    import jsonschema
    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


@dataclass
class CLIConfig:
    """Configuration for CLI behavior."""
    verbose: bool = False
    debug: bool = False
    output_format: str = 'text'
    config_file: Optional[str] = None
    log_level: str = 'INFO'
    ipc_protocol: str = 'json'  # json, yaml
    batch_mode: bool = False


@dataclass
class ParameterSchema:
    """Schema definition for parameters."""
    type: str
    required: bool = False
    default: Any = None
    description: str = ""
    choices: Optional[List[Any]] = None
    min_value: Optional[Any] = None
    max_value: Optional[Any] = None
    validation_rules: Optional[Dict[str, Any]] = None
    items: Optional['ParameterSchema'] = None


@dataclass
class ToolMetadata:
    """Metadata for CLI tools."""
    name: str
    version: str
    description: str
    author: str = ""
    category: str = ""
    supported_formats: List[str] = None
    dependencies: List[str] = None

    def __post_init__(self):
        if self.supported_formats is None:
            self.supported_formats = []
        if self.dependencies is None:
            self.dependencies = []


class ChordMasterError(Exception):
    """Base exception for ChordMaster CLI errors."""

    def __init__(self, message: str, exit_code: int = 1, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.exit_code = exit_code
        self.details = details or {}


class ValidationError(ChordMasterError):
    """Parameter validation error."""
    pass


class ConfigurationError(ChordMasterError):
    """Configuration-related error."""
    pass


class PluginError(ChordMasterError):
    """Plugin-related error."""
    pass


class CLIUtils:
    """Utility functions for CLI operations."""

    @staticmethod
    def setup_logging(config: CLIConfig) -> logging.Logger:
        """Set up logging configuration."""
        logger = logging.getLogger('chordmaster.cli')
        logger.setLevel(getattr(logging, config.log_level))

        # Remove existing handlers
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout if config.log_level != 'DEBUG' else sys.stderr)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        if config.debug:
            # Add debug handler for stderr
            debug_handler = logging.StreamHandler(sys.stderr)
            debug_handler.setLevel(logging.DEBUG)
            debug_handler.setFormatter(formatter)
            logger.addHandler(debug_handler)

        return logger

    @staticmethod
    def load_json_file(file_path: str) -> Dict[str, Any]:
        """Load and parse JSON file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            raise ConfigurationError(f"Configuration file not found: {file_path}")
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Invalid JSON in configuration file {file_path}: {e}")

    @staticmethod
    def save_json_file(data: Dict[str, Any], file_path: str, indent: int = 2) -> None:
        """Save data to JSON file."""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=indent, ensure_ascii=False)
        except Exception as e:
            raise ConfigurationError(f"Failed to save configuration file {file_path}: {e}")

    @staticmethod
    def load_yaml_file(file_path: str) -> Dict[str, Any]:
        """Load and parse YAML file."""
        if not HAS_YAML:
            raise ConfigurationError("PyYAML not installed. Install with: pip install PyYAML")

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            raise ConfigurationError(f"Configuration file not found: {file_path}")
        except Exception as e:
            raise ConfigurationError(f"Invalid YAML in configuration file {file_path}: {e}")

    @staticmethod
    def save_yaml_file(data: Dict[str, Any], file_path: str) -> None:
        """Save data to YAML file."""
        if not HAS_YAML:
            raise ConfigurationError("PyYAML not installed. Install with: pip install PyYAML")

        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
        except Exception as e:
            raise ConfigurationError(f"Failed to save configuration file {file_path}: {e}")

    @staticmethod
    def serialize_parameters(parameters: Dict[str, Any], protocol: str = 'json') -> str:
        """Serialize parameters using specified protocol."""
        if protocol == 'json':
            return json.dumps(parameters, indent=2, ensure_ascii=False)
        elif protocol == 'yaml':
            if not HAS_YAML:
                raise ConfigurationError("YAML serialization requires PyYAML")
            return yaml.dump(parameters, default_flow_style=False, allow_unicode=True)
        else:
            raise ValueError(f"Unsupported serialization protocol: {protocol}")

    @staticmethod
    def deserialize_parameters(data: str, protocol: str = 'json') -> Dict[str, Any]:
        """Deserialize parameters using specified protocol."""
        if protocol == 'json':
            return json.loads(data)
        elif protocol == 'yaml':
            if not HAS_YAML:
                raise ConfigurationError("YAML deserialization requires PyYAML")
            return yaml.safe_load(data)
        else:
            raise ValueError(f"Unsupported serialization protocol: {protocol}")

    @staticmethod
    def format_output(data: Any, output_format: str, **kwargs) -> str:
        """Format output data according to specified format."""
        if output_format == 'json':
            return json.dumps(data, indent=2, ensure_ascii=False)
        elif output_format == 'yaml':
            if not HAS_YAML:
                raise ConfigurationError("YAML output requires PyYAML")
            return yaml.dump(data, default_flow_style=False, allow_unicode=True)
        elif output_format == 'text':
            return str(data)
        else:
            raise ValueError(f"Unsupported output format: {output_format}")


class ParameterValidator:
    """Validates parameters against schemas."""

    @staticmethod
    def validate_parameter_value(name: str, value: Any, schema: ParameterSchema) -> None:
        """Validate a single parameter value against its schema."""
        # Check required
        if schema.required and value is None:
            raise ValidationError(f"Parameter '{name}' is required but not provided")

        # Allow None for optional parameters
        if value is None:
            return
        # Check type
        expected_type = schema.type
        if expected_type == 'int' and not isinstance(value, int):
            raise ValidationError(f"Parameter '{name}' must be an integer")
        elif expected_type == 'float' and not isinstance(value, (int, float)):
            raise ValidationError(f"Parameter '{name}' must be a number")
        elif expected_type == 'bool' and not isinstance(value, bool):
            raise ValidationError(f"Parameter '{name}' must be a boolean")
        elif expected_type == 'str' and not isinstance(value, str):
            raise ValidationError(f"Parameter '{name}' must be a string")
        elif expected_type == 'list' and not isinstance(value, list):
            raise ValidationError(f"Parameter '{name}' must be a list")

        # Check choices
        if schema.choices and value not in schema.choices:
            raise ValidationError(f"Parameter '{name}' must be one of: {schema.choices}")

        # Check numeric ranges
        if expected_type in ['int', 'float']:
            if schema.min_value is not None and value < schema.min_value:
                raise ValidationError(f"Parameter '{name}' must be >= {schema.min_value}")
            if schema.max_value is not None and value > schema.max_value:
                raise ValidationError(f"Parameter '{name}' must be <= {schema.max_value}")

        # Check custom validation rules
        if schema.validation_rules:
            for rule_name, rule_value in schema.validation_rules.items():
                if rule_name == 'min_length' and len(str(value)) < rule_value:
                    raise ValidationError(f"Parameter '{name}' must be at least {rule_value} characters long")
                elif rule_name == 'max_length' and len(str(value)) > rule_value:
                    raise ValidationError(f"Parameter '{name}' must be at most {rule_value} characters long")

    @staticmethod
    def validate_parameters(parameters: Dict[str, Any], schemas: Dict[str, ParameterSchema]) -> None:
        """Validate all parameters against their schemas."""
        for name, schema in schemas.items():
            value = parameters.get(name, schema.default)
            ParameterValidator.validate_parameter_value(name, value, schema)

    @staticmethod
    def generate_json_schema(schemas: Dict[str, ParameterSchema]) -> Dict[str, Any]:
        """Generate JSON schema from parameter schemas."""
        properties = {}
        required = []

        for name, schema in schemas.items():
            prop_schema = {'type': schema.type}

            if schema.description:
                prop_schema['description'] = schema.description

            if schema.choices:
                prop_schema['enum'] = schema.choices

            if schema.min_value is not None or schema.max_value is not None:
                if schema.type in ['int', 'float']:
                    if schema.min_value is not None:
                        prop_schema['minimum'] = schema.min_value
                    if schema.max_value is not None:
                        prop_schema['maximum'] = schema.max_value

            if schema.default is not None:
                prop_schema['default'] = schema.default

            if schema.validation_rules:
                for rule_name, rule_value in schema.validation_rules.items():
                    if rule_name == 'min_length':
                        prop_schema['minLength'] = rule_value
                    elif rule_name == 'max_length':
                        prop_schema['maxLength'] = rule_value

            properties[name] = prop_schema

            if schema.required:
                required.append(name)

        return {
            'type': 'object',
            'properties': properties,
            'required': required,
            'additionalProperties': False
        }


class CLICommand(ABC):
    """Base class for CLI commands."""

    def __init__(self, name: str, description: str, metadata: Optional[ToolMetadata] = None):
        self.name = name
        self.description = description
        self.metadata = metadata or ToolMetadata(name=name, version="1.0.0", description=description)
        self.logger = logging.getLogger(f'chordmaster.cli.{name}')

        # Parameter schemas for validation
        self.parameter_schemas: Dict[str, ParameterSchema] = {}

        # Common arguments
        pass  # add_common_arguments is called during command registration

    def add_common_arguments(self):
        """Add common arguments to the parser."""
        pass  # Subclasses should override this

    def add_argument(self, *args, **kwargs):
        """Add argument to parser. This should be implemented by subclasses."""
        raise NotImplementedError("Subclasses must implement add_argument")

    @abstractmethod
    def execute(self, args: argparse.Namespace, config: CLIConfig) -> int:
        """Execute the command. Returns exit code."""
        pass

    def validate_parameters(self, parameters: Dict[str, Any]) -> None:
        """Validate command parameters."""
        if self.parameter_schemas:
            ParameterValidator.validate_parameters(parameters, self.parameter_schemas)

    def get_parameter_schemas(self) -> Dict[str, ParameterSchema]:
        """Get parameter schemas for this command."""
        return self.parameter_schemas

    def format_error(self, error: Exception) -> str:
        """Format error for display."""
        if isinstance(error, ChordMasterError):
            return f"Error: {error}"
        else:
            return f"Unexpected error: {error}"

    def handle_error(self, error: Exception, config: CLIConfig) -> int:
        """Handle error and return appropriate exit code."""
        error_msg = self.format_error(error)

        if config.verbose or config.debug:
            self.logger.error(error_msg)
            if config.debug:
                self.logger.debug(traceback.format_exc())
        else:
            print(error_msg, file=sys.stderr)

        return getattr(error, 'exit_code', 1) if isinstance(error, ChordMasterError) else 1


class CLIArgumentParser:
    """Enhanced argument parser with schema validation."""

    def __init__(self, prog: Optional[str] = None, description: Optional[str] = None):
        self.parser = argparse.ArgumentParser(
            prog=prog,
            description=description,
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        self.subparsers: Optional[argparse._SubParsersAction] = None
        self.commands: Dict[str, CLICommand] = {}

        # Add global options
        self.add_global_arguments()

    def add_global_arguments(self):
        """Add global CLI arguments."""
        self.parser.add_argument(
            '--verbose', '-v',
            action='store_true',
            help='Enable verbose output'
        )
        self.parser.add_argument(
            '--debug', '-d',
            action='store_true',
            help='Enable debug mode with detailed logging'
        )
        self.parser.add_argument(
            '--output-format',
            choices=['text', 'json', 'yaml'],
            default='text',
            help='Output format (default: text)'
        )
        self.parser.add_argument(
            '--config-file', '-c',
            help='Configuration file to load'
        )
        self.parser.add_argument(
            '--log-level',
            choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
            default='INFO',
            help='Set logging level (default: INFO)'
        )
        self.parser.add_argument(
            '--ipc-protocol',
            choices=['json', 'yaml'],
            default='json',
            help='IPC protocol for parameter passing (default: json)'
        )

    def add_subparser(self, name: str, **kwargs) -> argparse.ArgumentParser:
        """Add subparser for a command."""
        if self.subparsers is None:
            self.subparsers = self.parser.add_subparsers(
                dest='command',
                help='Available commands'
            )

        return self.subparsers.add_parser(name, **kwargs)

    def register_command(self, command: CLICommand) -> None:
        """Register a CLI command."""
        self.commands[command.name] = command

        # Create subparser for the command
        subparser = self.add_subparser(
            command.name,
            help=command.description,
            description=command.description
        )

        # Add command-specific arguments
        command.add_argument = lambda *args, **kwargs: subparser.add_argument(*args, **kwargs)
        command.add_common_arguments()

    def parse_args(self, args: Optional[List[str]] = None) -> argparse.Namespace:
        """Parse command line arguments."""
        return self.parser.parse_args(args)

    def get_command(self, name: str) -> Optional[CLICommand]:
        """Get registered command by name."""
        return self.commands.get(name)

    def list_commands(self) -> List[str]:
        """List all registered commands."""
        return list(self.commands.keys())


class IPCManager:
    """Manager for inter-process communication."""

    def __init__(self, protocol: str = 'json'):
        self.protocol = protocol

    def serialize_parameters(self, parameters: Dict[str, Any]) -> str:
        """Serialize parameters for IPC."""
        return CLIUtils.serialize_parameters(parameters, self.protocol)

    def deserialize_parameters(self, data: str) -> Dict[str, Any]:
        """Deserialize parameters from IPC."""
        return CLIUtils.deserialize_parameters(data, self.protocol)

    def call_tool(self, tool_name: str, parameters: Dict[str, Any], timeout: Optional[int] = None) -> Dict[str, Any]:
        """Call another ChordMaster tool via IPC."""
        import subprocess

        serialized_params = self.serialize_parameters(parameters)

        try:
            result = subprocess.run([
                sys.executable, '-m', 'chordmaster.cli', tool_name,
                '--input-from-stdin', '--output-to-stdout'
            ], input=serialized_params, text=True, capture_output=True, timeout=timeout)

            if result.returncode != 0:
                raise ChordMasterError(f"Tool {tool_name} failed: {result.stderr}")

            return self.deserialize_parameters(result.stdout)

        except subprocess.TimeoutExpired:
            raise ChordMasterError(f"Tool {tool_name} timed out")
        except FileNotFoundError:
            raise ChordMasterError(f"ChordMaster CLI not found. Make sure it's installed and in PATH")


class PluginManager:
    """Manager for loading and managing plugins."""

    def __init__(self, plugin_directories: Optional[List[str]] = None):
        self.plugin_directories = plugin_directories or ['chordmaster/plugins']
        self.loaded_plugins: Dict[str, 'ChordMasterPlugin'] = {}
        self.logger = logging.getLogger('chordmaster.cli.plugins')

    def load_plugins(self) -> None:
        """Load all available plugins."""
        for directory in self.plugin_directories:
            plugin_dir = Path(directory)
            if not plugin_dir.exists():
                continue

            for plugin_path in plugin_dir.rglob("plugin_*.py"):
                if plugin_path.name.startswith("plugin_"):
                    self._load_plugin_from_file(plugin_path)

    def _load_plugin_from_file(self, plugin_path: Path) -> None:
        """Load plugin from Python file."""
        try:
            # Add directory to Python path
            import sys
            plugin_dir = str(plugin_path.parent)
            if plugin_dir not in sys.path:
                sys.path.insert(0, plugin_dir)

            # Import plugin module
            module_name = plugin_path.stem
            import importlib.util

            spec = importlib.util.spec_from_file_location(module_name, plugin_path)
            if spec is None or spec.loader is None:
                self.logger.warning(f"Could not load plugin {plugin_path}")
                return

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Find plugin class
            plugin_class = None
            for name, obj in module.__dict__.items():
                if (isinstance(obj, type) and
                    issubclass(obj, ChordMasterPlugin) and
                    obj != ChordMasterPlugin):
                    plugin_class = obj
                    break

            if plugin_class:
                plugin = plugin_class()
                self.loaded_plugins[plugin.name] = plugin
                self.logger.info(f"Loaded plugin: {plugin.name} v{plugin.version}")

        except Exception as e:
            self.logger.error(f"Error loading plugin {plugin_path}: {e}")

    def get_plugin(self, name: str) -> Optional['ChordMasterPlugin']:
        """Get loaded plugin by name."""
        return self.loaded_plugins.get(name)

    def list_plugins(self) -> List[str]:
        """List all loaded plugins."""
        return list(self.loaded_plugins.keys())


class ChordMasterPlugin(ABC):
    """Base class for ChordMaster plugins."""

    def __init__(self, name: str, version: str, description: str):
        self.name = name
        self.version = version
        self.description = description
        self.logger = logging.getLogger(f'chordmaster.plugin.{name}')

    def initialize(self, context: Dict[str, Any]) -> None:
        """Initialize plugin with context."""
        pass

    def shutdown(self) -> None:
        """Shutdown plugin."""
        pass

    @abstractmethod
    def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute plugin functionality."""
        pass


class ChordMasterCLI:
    """Main CLI application class."""

    def __init__(self):
        self.parser = CLIArgumentParser(
            prog='chordmaster',
            description='ChordMaster - Advanced Chord Progression Generation and Analysis'
        )
        self.plugin_manager = PluginManager()
        self.ipc_manager = IPCManager()
        self.logger = logging.getLogger('chordmaster.cli')

    def register_command(self, command: CLICommand) -> None:
        """Register a CLI command."""
        self.parser.register_command(command)

    def load_plugins(self) -> None:
        """Load all plugins."""
        self.plugin_manager.load_plugins()

    def run(self, args: Optional[List[str]] = None) -> int:
        """Run the CLI application."""
        try:
            # Parse arguments
            parsed_args = self.parser.parse_args(args)

            # Create CLI configuration
            config = CLIConfig(
                verbose=parsed_args.verbose,
                debug=parsed_args.debug,
                output_format=parsed_args.output_format,
                config_file=parsed_args.config_file,
                log_level=parsed_args.log_level,
                ipc_protocol=parsed_args.ipc_protocol
            )

            # Setup logging
            CLIUtils.setup_logging(config)

            # Load plugins
            self.load_plugins()

            # Load configuration if specified
            if config.config_file:
                config_data = CLIUtils.load_json_file(config.config_file)
                # Merge config from file (implementation would update config object)

            # Get command
            command_name = parsed_args.command
            if not command_name:
                self.parser.parser.print_help()
                return 0

            command = self.parser.get_command(command_name)
            if not command:
                self.logger.error(f"Unknown command: {command_name}")
                return 1

            # Execute command
            return command.execute(parsed_args, config)

        except KeyboardInterrupt:
            self.logger.info("Operation cancelled by user")
            return 130
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            if self.logger.isEnabledFor(logging.DEBUG):
                self.logger.debug(traceback.format_exc())
            return 1


# Global CLI instance
cli = ChordMasterCLI()


def main(args: Optional[List[str]] = None) -> int:
    """Main entry point for ChordMaster CLI."""
    return cli.run(args)


if __name__ == '__main__':
    sys.exit(main())