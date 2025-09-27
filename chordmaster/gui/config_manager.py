"""
GUI Configuration Manager
Loads and manages GUI configurations with inheritance and caching
"""

import json
import logging
from typing import Dict, Any, List, Optional, Union
from pathlib import Path
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class ConfigFormat(Enum):
    """Configuration file formats"""
    JSON = "json"
    YAML = "yaml"
    TOML = "toml"
    INI = "ini"


class ConfigScope(Enum):
    """Configuration scope levels"""
    GLOBAL = "global"
    APPLICATION = "application"
    USER = "user"
    SESSION = "session"
    COMPONENT = "component"


@dataclass
class ConfigurationSource:
    """Source of configuration data"""
    path: str
    scope: ConfigScope
    format: ConfigFormat
    priority: int = 0
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConfigurationProfile:
    """Named configuration profile"""
    name: str
    description: Optional[str] = None
    sources: List[ConfigurationSource] = field(default_factory=list)
    parent_profile: Optional[str] = None
    overrides: Dict[str, Any] = field(default_factory=dict)
    is_active: bool = False


class ConfigurationManager:
    """Manages GUI configurations with inheritance and caching"""

    def __init__(self, config_dir: Optional[str] = None):
        self.config_dir = Path(config_dir) if config_dir else Path("chordmaster/gui/config")
        self.config_cache: Dict[str, Dict[str, Any]] = {}
        self.profiles: Dict[str, ConfigurationProfile] = {}
        self.active_profile: Optional[str] = None
        self.config_watchers: Dict[str, List[callable]] = {}

        # Create config directory if it doesn't exist
        self.config_dir.mkdir(parents=True, exist_ok=True)

        # Load built-in profiles
        self._load_builtin_profiles()

    def _load_builtin_profiles(self):
        """Load built-in configuration profiles"""
        # Default profile
        default_profile = ConfigurationProfile(
            name="default",
            description="Default GUI configuration",
            sources=[
                ConfigurationSource(
                    path="ui_schemas.json",
                    scope=ConfigScope.GLOBAL,
                    format=ConfigFormat.JSON,
                    priority=100
                ),
                ConfigurationSource(
                    path="parameter_schemas.json",
                    scope=ConfigScope.APPLICATION,
                    format=ConfigFormat.JSON,
                    priority=90
                ),
                ConfigurationSource(
                    path="layout_schemas.json",
                    scope=ConfigScope.APPLICATION,
                    format=ConfigFormat.JSON,
                    priority=80
                ),
                ConfigurationSource(
                    path="component_schemas.json",
                    scope=ConfigScope.COMPONENT,
                    format=ConfigFormat.JSON,
                    priority=70
                )
            ]
        )
        self.profiles["default"] = default_profile

        # Development profile
        dev_profile = ConfigurationProfile(
            name="development",
            description="Development configuration with debug features",
            parent_profile="default",
            overrides={
                "debug": True,
                "show_grid": True,
                "enable_hot_reload": True
            }
        )
        self.profiles["development"] = dev_profile

        # Production profile
        prod_profile = ConfigurationProfile(
            name="production",
            description="Optimized production configuration",
            parent_profile="default",
            overrides={
                "debug": False,
                "show_grid": False,
                "enable_hot_reload": False,
                "minify": True
            }
        )
        self.profiles["production"] = prod_profile

    def load_configuration(self, name: str, profile: str = "default") -> Dict[str, Any]:
        """Load a configuration by name"""
        cache_key = f"{profile}:{name}"

        if cache_key in self.config_cache:
            logger.debug(f"Loading configuration {name} from cache")
            return self.config_cache[cache_key]

        logger.info(f"Loading configuration {name} for profile {profile}")

        config_data = self._load_configuration_from_profile(name, profile)

        # Cache the configuration
        self.config_cache[cache_key] = config_data

        return config_data

    def _load_configuration_from_profile(self, name: str, profile: str) -> Dict[str, Any]:
        """Load configuration from a specific profile"""
        if profile not in self.profiles:
            raise ValueError(f"Profile {profile} not found")

        current_profile = self.profiles[profile]

        # Start with parent profile if exists
        config_data = {}
        if current_profile.parent_profile:
            config_data = self._load_configuration_from_profile(name, current_profile.parent_profile)

        # Load from sources in priority order
        for source in sorted(current_profile.sources, key=lambda s: s.priority, reverse=True):
            if source.enabled and source.path:
                try:
                    source_data = self._load_config_file(source)
                    if source_data:
                        config_data = self._merge_configurations(config_data, source_data)
                except Exception as e:
                    logger.warning(f"Failed to load config from {source.path}: {e}")

        # Apply profile overrides
        config_data = self._merge_configurations(config_data, current_profile.overrides)

        return config_data

    def _load_config_file(self, source: ConfigurationSource) -> Optional[Dict[str, Any]]:
        """Load configuration from a file"""
        file_path = self.config_dir / source.path

        if not file_path.exists():
            logger.warning(f"Configuration file not found: {file_path}")
            return None

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if source.format == ConfigFormat.JSON:
                    return json.load(f)
                else:
                    logger.warning(f"Unsupported config format: {source.format}")
                    return None
        except Exception as e:
            logger.error(f"Error loading config file {file_path}: {e}")
            return None

    def _merge_configurations(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Merge two configuration dictionaries"""
        merged = base.copy()

        for key, value in override.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self._merge_configurations(merged[key], value)
            else:
                merged[key] = value

        return merged

    def create_profile(self, name: str, description: str = "",
                      parent: Optional[str] = None,
                      overrides: Optional[Dict[str, Any]] = None) -> ConfigurationProfile:
        """Create a new configuration profile"""
        if name in self.profiles:
            raise ValueError(f"Profile {name} already exists")

        profile = ConfigurationProfile(
            name=name,
            description=description,
            parent_profile=parent,
            overrides=overrides or {}
        )

        self.profiles[name] = profile
        logger.info(f"Created configuration profile: {name}")

        return profile

    def delete_profile(self, name: str):
        """Delete a configuration profile"""
        if name not in self.profiles:
            raise ValueError(f"Profile {name} not found")

        if name == "default":
            raise ValueError("Cannot delete default profile")

        if self.active_profile == name:
            self.active_profile = "default"

        del self.profiles[name]
        logger.info(f"Deleted configuration profile: {name}")

    def set_active_profile(self, profile: str):
        """Set the active configuration profile"""
        if profile not in self.profiles:
            raise ValueError(f"Profile {profile} not found")

        self.active_profile = profile

        # Clear cache when switching profiles
        self.config_cache.clear()

        logger.info(f"Set active profile to: {profile}")

    def get_active_profile(self) -> Optional[str]:
        """Get the currently active profile"""
        return self.active_profile

    def add_config_source(self, profile: str, source: ConfigurationSource):
        """Add a configuration source to a profile"""
        if profile not in self.profiles:
            raise ValueError(f"Profile {profile} not found")

        self.profiles[profile].sources.append(source)
        logger.info(f"Added config source {source.path} to profile {profile}")

    def remove_config_source(self, profile: str, source_path: str):
        """Remove a configuration source from a profile"""
        if profile not in self.profiles:
            raise ValueError(f"Profile {profile} not found")

        self.profiles[profile].sources = [
            s for s in self.profiles[profile].sources if s.path != source_path
        ]
        logger.info(f"Removed config source {source_path} from profile {profile}")

    def get_config_value(self, config_name: str, key_path: str,
                        profile: Optional[str] = None) -> Any:
        """Get a specific configuration value"""
        config_data = self.load_configuration(config_name, profile or self.active_profile or "default")
        return self._get_nested_value(config_data, key_path)

    def set_config_value(self, config_name: str, key_path: str, value: Any,
                        profile: Optional[str] = None):
        """Set a specific configuration value"""
        profile_name = profile or self.active_profile or "default"

        # Get current profile and add override
        if profile_name in self.profiles:
            current_overrides = self.profiles[profile_name].overrides.copy()
            self._set_nested_value(current_overrides, key_path, value)
            self.profiles[profile_name].overrides = current_overrides

            # Clear cache
            cache_key = f"{profile_name}:{config_name}"
            if cache_key in self.config_cache:
                del self.config_cache[cache_key]

            logger.info(f"Set config value {key_path} = {value} in profile {profile_name}")

    def _get_nested_value(self, data: Dict[str, Any], key_path: str) -> Any:
        """Get a nested value using dot notation"""
        keys = key_path.split('.')
        current = data

        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return None

        return current

    def _set_nested_value(self, data: Dict[str, Any], key_path: str, value: Any):
        """Set a nested value using dot notation"""
        keys = key_path.split('.')
        current = data

        for i, key in enumerate(keys[:-1]):
            if key not in current:
                current[key] = {}
            current = current[key]

        current[keys[-1]] = value

    def add_config_watcher(self, config_name: str, callback: callable):
        """Add a watcher for configuration changes"""
        if config_name not in self.config_watchers:
            self.config_watchers[config_name] = []
        if callback not in self.config_watchers[config_name]:
            self.config_watchers[config_name].append(callback)

    def remove_config_watcher(self, config_name: str, callback: callable):
        """Remove a configuration watcher"""
        if config_name in self.config_watchers and callback in self.config_watchers[config_name]:
            self.config_watchers[config_name].remove(callback)

    def _notify_watchers(self, config_name: str, config_data: Dict[str, Any]):
        """Notify watchers of configuration changes"""
        if config_name in self.config_watchers:
            for callback in self.config_watchers[config_name]:
                try:
                    callback(config_name, config_data)
                except Exception as e:
                    logger.error(f"Error in config watcher callback: {e}")

    def export_profile(self, profile: str, export_path: str):
        """Export a profile configuration to a file"""
        if profile not in self.profiles:
            raise ValueError(f"Profile {profile} not found")

        profile_data = {
            "name": self.profiles[profile].name,
            "description": self.profiles[profile].description,
            "parent_profile": self.profiles[profile].parent_profile,
            "overrides": self.profiles[profile].overrides,
            "sources": [
                {
                    "path": source.path,
                    "scope": source.scope.value,
                    "format": source.format.value,
                    "priority": source.priority,
                    "enabled": source.enabled
                }
                for source in self.profiles[profile].sources
            ]
        }

        export_path = Path(export_path)
        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(profile_data, f, indent=2)

        logger.info(f"Exported profile {profile} to {export_path}")

    def import_profile(self, profile_name: str, import_path: str):
        """Import a profile configuration from a file"""
        import_path = Path(import_path)
        if not import_path.exists():
            raise FileNotFoundError(f"Profile file not found: {import_path}")

        with open(import_path, 'r', encoding='utf-8') as f:
            profile_data = json.load(f)

        # Create new profile
        profile = ConfigurationProfile(
            name=profile_data.get("name", profile_name),
            description=profile_data.get("description"),
            parent_profile=profile_data.get("parent_profile"),
            overrides=profile_data.get("overrides", {})
        )

        # Add sources
        for source_data in profile_data.get("sources", []):
            source = ConfigurationSource(
                path=source_data["path"],
                scope=ConfigScope(source_data["scope"]),
                format=ConfigFormat(source_data["format"]),
                priority=source_data.get("priority", 0),
                enabled=source_data.get("enabled", True)
            )
            profile.sources.append(source)

        self.profiles[profile_name] = profile
        logger.info(f"Imported profile {profile_name} from {import_path}")

    def validate_configuration(self, config_data: Dict[str, Any]) -> List[str]:
        """Validate configuration data"""
        errors = []

        # Check for required sections
        required_sections = ["components", "layouts", "parameters"]
        for section in required_sections:
            if section not in config_data:
                errors.append(f"Missing required section: {section}")

        # Validate components
        if "components" in config_data:
            for comp_name, comp_data in config_data["components"].items():
                if not isinstance(comp_data, dict):
                    errors.append(f"Component {comp_name} must be a dictionary")
                    continue

                if "type" not in comp_data:
                    errors.append(f"Component {comp_name} missing type")
                if "props" not in comp_data:
                    errors.append(f"Component {comp_name} missing props")

        # Validate layouts
        if "layouts" in config_data:
            for layout_name, layout_data in config_data["layouts"].items():
                if not isinstance(layout_data, dict):
                    errors.append(f"Layout {layout_name} must be a dictionary")
                    continue

                if "sections" not in layout_data:
                    errors.append(f"Layout {layout_name} missing sections")

        return errors

    def get_config_summary(self) -> Dict[str, Any]:
        """Get a summary of current configuration state"""
        return {
            "config_dir": str(self.config_dir),
            "active_profile": self.active_profile,
            "profiles": list(self.profiles.keys()),
            "cached_configs": list(self.config_cache.keys()),
            "watched_configs": list(self.config_watchers.keys())
        }

    def clear_cache(self):
        """Clear configuration cache"""
        self.config_cache.clear()
        logger.info("Cleared configuration cache")

    def reload_configuration(self, config_name: str, profile: Optional[str] = None):
        """Reload a specific configuration"""
        profile_name = profile or self.active_profile or "default"
        cache_key = f"{profile_name}:{config_name}"

        if cache_key in self.config_cache:
            del self.config_cache[cache_key]

        config_data = self.load_configuration(config_name, profile_name)
        self._notify_watchers(config_name, config_data)

        logger.info(f"Reloaded configuration {config_name} for profile {profile_name}")
        return config_data