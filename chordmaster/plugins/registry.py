"""
Plugin Registry

Manages plugin registration and discovery.
"""

import logging
from typing import Dict, Any, List, Optional, Type
from pathlib import Path
import importlib.util
import sys

from .base import ChordMasterPlugin, PluginMetadata, PluginLoadError


class PluginRegistry:
    """Registry for plugin types and instances."""

    def __init__(self):
        self._plugin_classes: Dict[str, Type[ChordMasterPlugin]] = {}
        self._plugin_instances: Dict[str, ChordMasterPlugin] = {}
        self.logger = logging.getLogger('chordmaster.plugin.registry')

    def register_plugin_class(self, name: str, plugin_class: Type[ChordMasterPlugin]) -> None:
        """Register a plugin class.

        Args:
            name: Name of the plugin class
            plugin_class: Plugin class to register
        """
        self._plugin_classes[name] = plugin_class
        self.logger.debug(f"Registered plugin class: {name}")

    def unregister_plugin_class(self, name: str) -> None:
        """Unregister a plugin class.

        Args:
            name: Name of the plugin class to unregister
        """
        if name in self._plugin_classes:
            del self._plugin_classes[name]
            self.logger.debug(f"Unregistered plugin class: {name}")

    def get_plugin_class(self, name: str) -> Optional[Type[ChordMasterPlugin]]:
        """Get a plugin class by name.

        Args:
            name: Name of the plugin class

        Returns:
            Plugin class or None if not found
        """
        return self._plugin_classes.get(name)

    def list_plugin_classes(self) -> List[str]:
        """Get list of registered plugin class names.

        Returns:
            List of plugin class names
        """
        return list(self._plugin_classes.keys())

    def create_plugin_instance(self, name: str, metadata: PluginMetadata, **kwargs) -> Optional[ChordMasterPlugin]:
        """Create an instance of a plugin.

        Args:
            name: Name of the plugin class
            metadata: Plugin metadata
            **kwargs: Additional arguments for plugin initialization

        Returns:
            Plugin instance or None if creation failed
        """
        plugin_class = self.get_plugin_class(name)
        if not plugin_class:
            self.logger.error(f"Plugin class not found: {name}")
            return None

        try:
            instance = plugin_class(metadata, **kwargs)
            self._plugin_instances[metadata.name] = instance
            self.logger.info(f"Created plugin instance: {metadata.name}")
            return instance
        except Exception as e:
            self.logger.error(f"Failed to create plugin instance {name}: {e}")
            return None

    def get_plugin_instance(self, name: str) -> Optional[ChordMasterPlugin]:
        """Get a plugin instance by name.

        Args:
            name: Name of the plugin instance

        Returns:
            Plugin instance or None if not found
        """
        return self._plugin_instances.get(name)

    def list_plugin_instances(self) -> List[ChordMasterPlugin]:
        """Get list of all plugin instances.

        Returns:
            List of plugin instances
        """
        return list(self._plugin_instances.values())

    def remove_plugin_instance(self, name: str) -> bool:
        """Remove a plugin instance.

        Args:
            name: Name of the plugin instance

        Returns:
            True if removed successfully
        """
        if name in self._plugin_instances:
            del self._plugin_instances[name]
            self.logger.debug(f"Removed plugin instance: {name}")
            return True
        return False


class PluginDiscoveryService:
    """Service for discovering plugins in the filesystem."""

    def __init__(self, registry: PluginRegistry):
        self.registry = registry
        self.logger = logging.getLogger('chordmaster.plugin.discovery')

    def discover_plugins_in_directory(self, directory: str) -> List[str]:
        """Discover plugins in a directory.

        Args:
            directory: Directory to search for plugins

        Returns:
            List of discovered plugin names
        """
        discovered = []
        plugin_dir = Path(directory)

        if not plugin_dir.exists():
            self.logger.debug(f"Plugin directory does not exist: {directory}")
            return discovered

        # Look for Python files that might contain plugins
        for py_file in plugin_dir.rglob("*.py"):
            if py_file.name.startswith(("plugin_", "chordmaster_")):
                try:
                    plugin_classes = self._load_plugin_classes_from_file(py_file)
                    for class_name, plugin_class in plugin_classes:
                        self.registry.register_plugin_class(class_name, plugin_class)
                        discovered.append(class_name)
                except Exception as e:
                    self.logger.error(f"Failed to load plugins from {py_file}: {e}")

        self.logger.info(f"Discovered {len(discovered)} plugins in {directory}")
        return discovered

    def _load_plugin_classes_from_file(self, file_path: Path) -> List[tuple[str, Type[ChordMasterPlugin]]]:
        """Load plugin classes from a Python file.

        Args:
            file_path: Path to the Python file

        Returns:
            List of (class_name, plugin_class) tuples
        """
        plugin_classes = []

        try:
            # Add directory to Python path
            module_dir = str(file_path.parent)
            if module_dir not in sys.path:
                sys.path.insert(0, module_dir)

            # Import the module
            module_name = file_path.stem
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            if spec is None or spec.loader is None:
                return plugin_classes

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Find plugin classes
            for name, obj in module.__dict__.items():
                if (isinstance(obj, type) and
                    issubclass(obj, ChordMasterPlugin) and
                    obj != ChordMasterPlugin):
                    plugin_classes.append((name, obj))

        except Exception as e:
            self.logger.error(f"Error loading plugin classes from {file_path}: {e}")

        return plugin_classes

    def discover_plugins_in_paths(self, paths: List[str]) -> Dict[str, List[str]]:
        """Discover plugins in multiple paths.

        Args:
            paths: List of directories to search

        Returns:
            Dictionary mapping path to list of discovered plugin names
        """
        results = {}
        for path in paths:
            discovered = self.discover_plugins_in_directory(path)
            results[path] = discovered

        return results