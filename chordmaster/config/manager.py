"""
Configuration Manager

Manages loading, validation, and management of ChordMaster configurations.
"""

import json
import os
from typing import Dict, Any, List, Optional, Union
from pathlib import Path
from dataclasses import dataclass, field

from .schema import (
    ConfigurationSchema,
    ToolConfiguration,
    ConfigurationParameter,
    ConfigurationValidator,
    create_chord_generator_schema,
    create_vectorizer_schema,
    create_database_schema
)
from ..cli.base import CLIUtils, ValidationError, ConfigurationError


@dataclass
class ConfigurationManager:
    """Manages ChordMaster configuration loading and validation."""

    config_paths: List[str]
    schema: ConfigurationSchema
    current_config: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if self.current_config is None:
            self.current_config = {}

    def load_configuration(self, config_name: str = 'default') -> Dict[str, Any]:
        """Load configuration from file or create default."""
        config_data: Dict[str, Any] = {}
        loaded_from_file = False

        # Debug: Show search paths
        search_paths = [str(Path(os.path.expanduser(p)) / f"{config_name}.json") for p in self.config_paths]
        print(f"[ConfigManager] Searching for config '{config_name}.json' in: {search_paths}")

        # Try to load from specified paths
        for config_path in self.config_paths:
            path = Path(os.path.expanduser(config_path)) / f"{config_name}.json"
            if path.exists():
                try:
                    print(f"[ConfigManager] Loading configuration from {path}")
                    with open(path, 'r', encoding='utf-8') as f:
                        config_data = json.load(f)
                    loaded_from_file = True
                    break
                except Exception as e:
                    raise ConfigurationError(f"Failed to load configuration from {path}: {e}")

        # If no config found, create from schema defaults
        if not config_data:
            print("[ConfigManager] No existing configuration found. Creating defaults from schema.")
            config_data = self._create_default_config()

        # Validate configuration
        validation_errors = self.schema.validate_configuration(config_data)
        if validation_errors:
            print(f"[ConfigManager] Validation errors: {validation_errors}")
            raise ValidationError(f"Configuration validation failed: {'; '.join(validation_errors)}")

        self.current_config = config_data

        # Auto-persist generated default configuration if it wasn't loaded from file
        if not loaded_from_file:
            try:
                print("[ConfigManager] Persisting generated default configuration to disk...")
                self.save_configuration(config_data, config_name=config_name)
                print("[ConfigManager] Default configuration saved successfully.")
            except Exception as e:
                # Non-fatal warning; keep using in-memory config
                print(f"[ConfigManager] Warning: Failed to save default configuration: {e}")

        return config_data

    def save_configuration(self, config_data: Dict[str, Any], config_name: str = 'default') -> None:
        """Save configuration to file."""
        # Validate before saving
        validation_errors = self.schema.validate_configuration(config_data)
        if validation_errors:
            raise ValidationError(f"Cannot save invalid configuration: {'; '.join(validation_errors)}")

        # Save to first writable path
        saved = False
        for config_path in self.config_paths:
            path = Path(config_path)
            path.mkdir(parents=True, exist_ok=True)

            config_file = path / f"{config_name}.json"
            try:
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(config_data, f, indent=2, ensure_ascii=False)
                saved = True
                break
            except Exception as e:
                continue

        if not saved:
            raise ConfigurationError(f"Could not save configuration to any of: {self.config_paths}")

        self.current_config = config_data

    def get_tool_config(self, tool_name: str) -> Dict[str, Any]:
        """Get configuration for a specific tool."""
        if 'tools' not in self.current_config:
            return {}

        return self.current_config['tools'].get(tool_name, {})

    def set_tool_config(self, tool_name: str, config: Dict[str, Any]) -> None:
        """Set configuration for a specific tool."""
        if 'tools' not in self.current_config:
            self.current_config['tools'] = {}

        self.current_config['tools'][tool_name] = config

    def get_global_config(self) -> Dict[str, Any]:
        """Get global configuration."""
        return self.current_config.get('global', {})

    def set_global_config(self, config: Dict[str, Any]) -> None:
        """Set global configuration."""
        self.current_config['global'] = config

    def get_parameter_value(self, tool_name: str, param_name: str, default: Any = None) -> Any:
        """Get parameter value for a tool, with fallback to default."""
        # Try tool-specific config first
        tool_config = self.get_tool_config(tool_name)
        if param_name in tool_config:
            return tool_config[param_name]

        # Try global config
        global_config = self.get_global_config()
        if param_name in global_config:
            return global_config[param_name]

        return default

    def validate_tool_parameters(self, tool_name: str, parameters: Dict[str, Any]) -> List[str]:
        """Validate parameters for a specific tool."""
        try:
            tool_schema = self.schema.get_tool(tool_name)
            return tool_schema.validate_parameters(parameters)
        except KeyError:
            return [f"Unknown tool: {tool_name}"]

    def _create_default_config(self) -> Dict[str, Any]:
        """Create default configuration from schema."""
        config = {
            'global': {},
            'tools': {}
        }

        # Add default values for global parameters
        for param_name, param_schema in self.schema.global_parameters.items():
            if param_schema.default is not None:
                config['global'][param_name] = param_schema.default

        # Add default configurations for all tools
        for tool_name, tool_schema in self.schema.tools.items():
            tool_config = {}
            for param_name, param_schema in tool_schema.parameters.items():
                if param_schema.default is not None:
                    tool_config[param_name] = param_schema.default
            if tool_config:  # Only add if there are defaults
                config['tools'][tool_name] = tool_config

        return config

    def merge_configurations(self, base_config: Dict[str, Any], override_config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge two configurations, with override taking precedence."""
        merged = base_config.copy()

        for key, value in override_config.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self.merge_configurations(merged[key], value)
            else:
                merged[key] = value

        return merged

    def create_config_from_parameters(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Create configuration for a tool from parameter dictionary."""
        try:
            tool_schema = self.schema.get_tool(tool_name)
            validation_errors = tool_schema.validate_parameters(parameters)

            if validation_errors:
                raise ValidationError(f"Invalid parameters for {tool_name}: {'; '.join(validation_errors)}")

            return {
                'tools': {
                    tool_name: parameters
                }
            }
        except KeyError:
            raise ConfigurationError(f"Unknown tool: {tool_name}")


class ConfigurationManagerBuilder:
    """Builder for creating ConfigurationManager instances."""

    def __init__(self):
        self.config_paths = []
        self.tools = {}

    def add_config_path(self, path: str) -> 'ConfigurationManagerBuilder':
        """Add a configuration file search path."""
        self.config_paths.append(path)
        return self

    def add_tool(self, tool_config: ToolConfiguration) -> 'ConfigurationManagerBuilder':
        """Add a tool configuration."""
        self.tools[tool_config.tool_name] = tool_config
        return self

    def add_chord_generator_tool(self) -> 'ConfigurationManagerBuilder':
        """Add chord generator tool configuration."""
        self.add_tool(create_chord_generator_schema())
        return self

    def add_vectorizer_tool(self) -> 'ConfigurationManagerBuilder':
        """Add vectorizer tool configuration."""
        self.add_tool(create_vectorizer_schema())
        return self

    def add_database_tool(self) -> 'ConfigurationManagerBuilder':
        """Add database tool configuration."""
        self.add_tool(create_database_schema())
        return self

    def build(self) -> ConfigurationManager:
        """Build the ConfigurationManager."""
        schema = ConfigurationSchema(
            version="1.0.0",
            description="ChordMaster Configuration Schema",
            tools=self.tools
        )

        return ConfigurationManager(
            config_paths=self.config_paths or ['~/.chordmaster', './config'],
            schema=schema
        )


def create_default_configuration_manager() -> ConfigurationManager:
    """Create a ConfigurationManager with default tool configurations."""
    return (ConfigurationManagerBuilder()
            .add_config_path('./config')
            .add_config_path('~/.chordmaster/config')
            .add_chord_generator_tool()
            .add_vectorizer_tool()
            .add_database_tool()
            .build())


def get_default_config_paths() -> List[str]:
    """Get default configuration search paths."""
    home_dir = os.path.expanduser('~')
    return [
        './config',
        os.path.join(home_dir, '.chordmaster', 'config'),
        os.path.join(home_dir, '.config', 'chordmaster'),
        '/etc/chordmaster'
    ]


def load_config_from_file(config_file: str) -> Dict[str, Any]:
    """Load configuration from a specific file."""
    try:
        return CLIUtils.load_json_file(config_file)
    except Exception as e:
        raise ConfigurationError(f"Failed to load configuration from {config_file}: {e}")


def save_config_to_file(config_data: Dict[str, Any], config_file: str) -> None:
    """Save configuration to a specific file."""
    try:
        CLIUtils.save_json_file(config_data, config_file)
    except Exception as e:
        raise ConfigurationError(f"Failed to save configuration to {config_file}: {e}")


def validate_config_against_schema(config_data: Dict[str, Any], schema: ConfigurationSchema) -> bool:
    """Validate configuration data against schema."""
    errors = schema.validate_configuration(config_data)
    if errors:
        raise ValidationError(f"Configuration validation failed: {'; '.join(errors)}")
    return True


def merge_configs(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Merge two configuration dictionaries."""
    manager = create_default_configuration_manager()
    return manager.merge_configurations(base, override)


# Global configuration manager instance
_default_manager = None

def get_default_manager() -> ConfigurationManager:
    """Get the default configuration manager."""
    global _default_manager
    if _default_manager is None:
        _default_manager = create_default_configuration_manager()
    return _default_manager