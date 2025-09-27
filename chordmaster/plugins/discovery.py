"""
Plugin Discovery Service

Service for discovering and loading plugins from various sources.
"""

import logging
from typing import Dict, Any, List, Optional, Type
from pathlib import Path
import importlib.util
import sys
import os

from .base import ChordMasterPlugin, PluginMetadata, PluginLoadError
from .registry import PluginRegistry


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

    def discover_built_in_plugins(self) -> List[str]:
        """Discover built-in plugins that come with ChordMaster.

        Returns:
            List of built-in plugin names
        """
        # This would typically scan the chordmaster/plugins directory
        built_in_dir = Path(__file__).parent
        return self.discover_plugins_in_directory(str(built_in_dir))

    def discover_user_plugins(self) -> List[str]:
        """Discover user-installed plugins.

        Returns:
            List of user plugin names
        """
        user_paths = [
            os.path.expanduser("~/.chordmaster/plugins"),
            "./plugins",
            "./chordmaster_plugins"
        ]

        all_discovered = []
        for path in user_paths:
            discovered = self.discover_plugins_in_directory(path)
            all_discovered.extend(discovered)

        return list(set(all_discovered))  # Remove duplicates

    def load_plugin_from_file(self, file_path: str, metadata: Optional[PluginMetadata] = None) -> Optional[ChordMasterPlugin]:
        """Load a specific plugin from a file.

        Args:
            file_path: Path to the plugin file
            metadata: Plugin metadata (if None, will try to extract from file)

        Returns:
            Plugin instance or None if loading failed
        """
        file_path = Path(file_path)

        try:
            plugin_classes = self._load_plugin_classes_from_file(file_path)
            if not plugin_classes:
                self.logger.error(f"No plugin classes found in {file_path}")
                return None

            # Use the first plugin class found
            class_name, plugin_class = plugin_classes[0]

            # Create metadata if not provided
            if metadata is None:
                metadata = PluginMetadata(
                    name=class_name,
                    version="1.0.0",
                    description=f"Plugin loaded from {file_path.name}"
                )

            # Create plugin instance
            instance = self.registry.create_plugin_instance(class_name, metadata)
            return instance

        except Exception as e:
            self.logger.error(f"Failed to load plugin from {file_path}: {e}")
            return None

    def get_plugin_info_from_file(self, file_path: str) -> Dict[str, Any]:
        """Extract plugin information from a file without loading it.

        Args:
            file_path: Path to the plugin file

        Returns:
            Dictionary with plugin information
        """
        file_path = Path(file_path)
        info = {
            'file_path': str(file_path),
            'file_name': file_path.name,
            'directory': str(file_path.parent),
            'plugin_classes': []
        }

        try:
            plugin_classes = self._load_plugin_classes_from_file(file_path)
            for class_name, plugin_class in plugin_classes:
                info['plugin_classes'].append({
                    'name': class_name,
                    'module': plugin_class.__module__,
                    'docstring': plugin_class.__doc__ or ''
                })
        except Exception as e:
            info['error'] = str(e)

        return info