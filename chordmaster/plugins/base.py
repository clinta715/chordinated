"""
Plugin Base Classes

Defines the base classes and interfaces for ChordMaster plugins.
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Any, List, Optional, Union, Callable
from datetime import datetime
import threading
import queue
import json


class PluginState(Enum):
    """Plugin lifecycle states."""
    UNLOADED = "unloaded"
    LOADING = "loading"
    LOADED = "loaded"
    INITIALIZING = "initializing"
    INITIALIZED = "initialized"
    RUNNING = "running"
    STOPPING = "stopping"
    STOPPED = "stopped"
    ERROR = "error"


class PluginType(Enum):
    """Types of plugins."""
    GENERATION = "generation"
    ANALYSIS = "analysis"
    VECTORIZATION = "vectorization"
    DATABASE = "database"
    BATCH = "batch"
    UI = "ui"
    COMMUNICATION = "communication"
    CUSTOM = "custom"


@dataclass
class PluginMetadata:
    """Metadata for plugin identification and capabilities."""
    name: str
    version: str
    description: str
    author: str = ""
    license: str = ""
    homepage: str = ""
    tags: List[str] = field(default_factory=list)
    supported_platforms: List[str] = field(default_factory=list)
    requires: List[str] = field(default_factory=list)
    conflicts_with: List[str] = field(default_factory=list)
    capabilities: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PluginContext:
    """Context provided to plugins during initialization and execution."""
    plugin_manager: 'PluginManager'
    config: Dict[str, Any] = field(default_factory=dict)
    global_state: Dict[str, Any] = field(default_factory=dict)
    event_bus: 'EventBus' = None
    logger: logging.Logger = None
    communication_manager: 'PluginCommunicationManager' = None

    def __post_init__(self):
        if self.logger is None:
            self.logger = logging.getLogger(f'chordmaster.plugin.{self.plugin_manager.name if self.plugin_manager else "unknown"}')


class ChordMasterPlugin(ABC):
    """Base class for all ChordMaster plugins."""

    def __init__(self, metadata: PluginMetadata):
        self.metadata = metadata
        self.state = PluginState.UNLOADED
        self.context: Optional[PluginContext] = None
        self.logger = logging.getLogger(f'chordmaster.plugin.{metadata.name}')
        self._lock = threading.RLock()
        self._event_handlers: Dict[str, List[Callable]] = {}
        self._configuration: Dict[str, Any] = {}

    @abstractmethod
    def initialize(self, context: PluginContext) -> bool:
        """Initialize the plugin with the given context.

        Args:
            context: Plugin context containing configuration and services

        Returns:
            True if initialization successful, False otherwise
        """
        pass

    @abstractmethod
    def shutdown(self) -> bool:
        """Shutdown the plugin and clean up resources.

        Returns:
            True if shutdown successful, False otherwise
        """
        pass

    def configure(self, config: Dict[str, Any]) -> bool:
        """Configure the plugin with the provided settings.

        Args:
            config: Configuration dictionary

        Returns:
            True if configuration successful, False otherwise
        """
        try:
            self._configuration.update(config)
            return True
        except Exception as e:
            self.logger.error(f"Failed to configure plugin: {e}")
            return False

    def get_configuration(self) -> Dict[str, Any]:
        """Get current plugin configuration."""
        return self._configuration.copy()

    def validate_configuration(self, config: Dict[str, Any]) -> List[str]:
        """Validate configuration against plugin requirements.

        Args:
            config: Configuration to validate

        Returns:
            List of validation error messages (empty if valid)
        """
        return []  # Default implementation accepts any config

    def get_status(self) -> Dict[str, Any]:
        """Get current plugin status information."""
        return {
            'name': self.metadata.name,
            'version': self.metadata.version,
            'state': self.state.value,
            'initialized': self.context is not None,
            'configuration': self.get_configuration(),
            'last_error': getattr(self, '_last_error', None)
        }

    def set_state(self, state: PluginState) -> None:
        """Set plugin state (thread-safe)."""
        with self._lock:
            old_state = self.state
            self.state = state
            self.logger.debug(f"Plugin state changed: {old_state.value} -> {state.value}")

    def register_event_handler(self, event_type: str, handler: Callable) -> None:
        """Register an event handler for the specified event type."""
        if event_type not in self._event_handlers:
            self._event_handlers[event_type] = []
        self._event_handlers[event_type].append(handler)
        self.logger.debug(f"Registered event handler for {event_type}")

    def unregister_event_handler(self, event_type: str, handler: Callable) -> None:
        """Unregister an event handler."""
        if event_type in self._event_handlers:
            try:
                self._event_handlers[event_type].remove(handler)
                self.logger.debug(f"Unregistered event handler for {event_type}")
            except ValueError:
                pass

    def emit_event(self, event_type: str, data: Any = None) -> None:
        """Emit an event to registered handlers."""
        if event_type in self._event_handlers:
            for handler in self._event_handlers[event_type]:
                try:
                    if asyncio.iscoroutinefunction(handler):
                        asyncio.create_task(handler(data))
                    else:
                        handler(data)
                except Exception as e:
                    self.logger.error(f"Error in event handler for {event_type}: {e}")

    def send_message(self, target_plugin: str, message_type: str, data: Any) -> bool:
        """Send a message to another plugin.

        Args:
            target_plugin: Name of the target plugin
            message_type: Type of message
            data: Message data

        Returns:
            True if message was sent successfully
        """
        if self.context and self.context.communication_manager:
            try:
                self.context.communication_manager.send_message(
                    self.metadata.name,
                    target_plugin,
                    message_type,
                    data
                )
                return True
            except Exception as e:
                self.logger.error(f"Failed to send message to {target_plugin}: {e}")
        return False

    def handle_message(self, sender: str, message_type: str, data: Any) -> None:
        """Handle a message from another plugin.

        Args:
            sender: Name of the sending plugin
            message_type: Type of message
            data: Message data
        """
        self.logger.debug(f"Received message from {sender}: {message_type}")

    def get_capabilities(self) -> Dict[str, Any]:
        """Get plugin capabilities."""
        return self.metadata.capabilities.copy()

    def is_compatible_with(self, other_plugin: 'ChordMasterPlugin') -> bool:
        """Check if this plugin is compatible with another plugin."""
        # Check conflicts
        if other_plugin.metadata.name in self.metadata.conflicts_with:
            return False

        # Check requirements
        for requirement in self.metadata.requires:
            if not self._meets_requirement(requirement, other_plugin):
                return False

        return True

    def _meets_requirement(self, requirement: str, other_plugin: 'ChordMasterPlugin') -> bool:
        """Check if this plugin meets a requirement for another plugin."""
        # Simple requirement parsing (could be extended)
        if requirement.startswith("plugin:"):
            required_plugin = requirement.split(":", 1)[1]
            return other_plugin.metadata.name == required_plugin
        elif requirement.startswith("capability:"):
            capability = requirement.split(":", 1)[1]
            return capability in other_plugin.get_capabilities()
        elif requirement.startswith("version:"):
            version_req = requirement.split(":", 1)[1]
            return self._check_version_compatibility(version_req, other_plugin.metadata.version)
        else:
            return True

    def _check_version_compatibility(self, requirement: str, version: str) -> bool:
        """Check version compatibility based on requirement string."""
        # Simple version checking (could be extended with semantic versioning)
        try:
            req_parts = requirement.split(".")
            ver_parts = version.split(".")

            for i in range(min(len(req_parts), len(ver_parts))):
                if req_parts[i] != "*" and req_parts[i] != ver_parts[i]:
                    return False
            return True
        except Exception:
            return False


class EventBus:
    """Event bus for plugin communication."""

    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}
        self._lock = threading.RLock()

    def subscribe(self, event_type: str, handler: Callable) -> None:
        """Subscribe to an event type."""
        with self._lock:
            if event_type not in self._handlers:
                self._handlers[event_type] = []
            self._handlers[event_type].append(handler)

    def unsubscribe(self, event_type: str, handler: Callable) -> None:
        """Unsubscribe from an event type."""
        with self._lock:
            if event_type in self._handlers:
                try:
                    self._handlers[event_type].remove(handler)
                except ValueError:
                    pass

    def publish(self, event_type: str, data: Any = None) -> None:
        """Publish an event to all subscribers."""
        with self._lock:
            if event_type in self._handlers:
                for handler in self._handlers[event_type]:
                    try:
                        if asyncio.iscoroutinefunction(handler):
                            asyncio.create_task(handler(data))
                        else:
                            handler(data)
                    except Exception as e:
                        print(f"Error in event handler for {event_type}: {e}")


class PluginManager:
    """Manages plugin lifecycle and interactions."""

    def __init__(self):
        self.plugins: Dict[str, ChordMasterPlugin] = {}
        self.event_bus = EventBus()
        self.state = PluginState.INITIALIZED
        self.logger = logging.getLogger('chordmaster.plugin_manager')

    def register_plugin(self, plugin: ChordMasterPlugin) -> bool:
        """Register a plugin with the manager."""
        try:
            if plugin.metadata.name in self.plugins:
                self.logger.warning(f"Plugin {plugin.metadata.name} is already registered")
                return False

            self.plugins[plugin.metadata.name] = plugin
            self.logger.info(f"Registered plugin: {plugin.metadata.name} v{plugin.metadata.version}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to register plugin {plugin.metadata.name}: {e}")
            return False

    def unregister_plugin(self, plugin_name: str) -> bool:
        """Unregister a plugin."""
        try:
            if plugin_name not in self.plugins:
                self.logger.warning(f"Plugin {plugin_name} is not registered")
                return False

            plugin = self.plugins[plugin_name]
            if plugin.state != PluginState.STOPPED:
                self.logger.warning(f"Plugin {plugin_name} is not stopped, forcing shutdown")
                plugin.shutdown()

            del self.plugins[plugin_name]
            self.logger.info(f"Unregistered plugin: {plugin_name}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to unregister plugin {plugin_name}: {e}")
            return False

    def get_plugin(self, plugin_name: str) -> Optional[ChordMasterPlugin]:
        """Get a registered plugin by name."""
        return self.plugins.get(plugin_name)

    def list_plugins(self) -> List[ChordMasterPlugin]:
        """Get list of all registered plugins."""
        return list(self.plugins.values())

    def get_plugins_by_type(self, plugin_type: PluginType) -> List[ChordMasterPlugin]:
        """Get plugins by type."""
        return [plugin for plugin in self.plugins.values()
                if plugin.metadata.tags and plugin_type.value in plugin.metadata.tags]

    def get_plugins_with_capability(self, capability: str) -> List[ChordMasterPlugin]:
        """Get plugins that have a specific capability."""
        return [plugin for plugin in self.plugins.values()
                if capability in plugin.get_capabilities()]

    def initialize_all_plugins(self, context: PluginContext) -> bool:
        """Initialize all registered plugins."""
        success_count = 0
        total_count = len(self.plugins)

        for plugin in self.plugins.values():
            try:
                if plugin.initialize(context):
                    success_count += 1
                else:
                    self.logger.error(f"Failed to initialize plugin: {plugin.metadata.name}")
            except Exception as e:
                self.logger.error(f"Exception during plugin initialization {plugin.metadata.name}: {e}")

        self.logger.info(f"Initialized {success_count}/{total_count} plugins")
        return success_count == total_count

    def shutdown_all_plugins(self) -> bool:
        """Shutdown all registered plugins."""
        success_count = 0
        total_count = len(self.plugins)

        for plugin in self.plugins.values():
            try:
                if plugin.shutdown():
                    success_count += 1
                else:
                    self.logger.error(f"Failed to shutdown plugin: {plugin.metadata.name}")
            except Exception as e:
                self.logger.error(f"Exception during plugin shutdown {plugin.metadata.name}: {e}")

        self.logger.info(f"Shutdown {success_count}/{total_count} plugins")
        return success_count == total_count

    def broadcast_message(self, sender: str, message_type: str, data: Any) -> int:
        """Broadcast a message to all plugins except sender."""
        recipient_count = 0
        for plugin in self.plugins.values():
            if plugin.metadata.name != sender:
                try:
                    plugin.handle_message(sender, message_type, data)
                    recipient_count += 1
                except Exception as e:
                    self.logger.error(f"Error delivering message to {plugin.metadata.name}: {e}")
        return recipient_count

    def get_plugin_status(self, plugin_name: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific plugin."""
        plugin = self.get_plugin(plugin_name)
        if plugin:
            return plugin.get_status()
        return None

    def get_all_plugin_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all plugins."""
        return {name: plugin.get_status() for name, plugin in self.plugins.items()}


class PluginFactory:
    """Factory for creating plugin instances."""

    @staticmethod
    def create_plugin(plugin_class: type, metadata: PluginMetadata, **kwargs) -> ChordMasterPlugin:
        """Create a plugin instance."""
        try:
            return plugin_class(metadata, **kwargs)
        except Exception as e:
            raise PluginLoadError(f"Failed to create plugin instance: {e}")


class PluginLoadError(Exception):
    """Exception raised when plugin loading fails."""
    pass


# Specialized plugin base classes
class GenerationPlugin(ChordMasterPlugin):
    """Base class for generation plugins."""

    def __init__(self, metadata: PluginMetadata):
        super().__init__(metadata)
        self.metadata.tags.append(PluginType.GENERATION.value)

    @abstractmethod
    def generate_chord_progression(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a chord progression."""
        pass

    @abstractmethod
    def validate_generation_parameters(self, parameters: Dict[str, Any]) -> List[str]:
        """Validate parameters for chord generation."""
        pass


class AnalysisPlugin(ChordMasterPlugin):
    """Base class for analysis plugins."""

    def __init__(self, metadata: PluginMetadata):
        super().__init__(metadata)
        self.metadata.tags.append(PluginType.ANALYSIS.value)

    @abstractmethod
    def analyze_progression(self, progression: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a chord progression."""
        pass

    @abstractmethod
    def validate_analysis_parameters(self, parameters: Dict[str, Any]) -> List[str]:
        """Validate parameters for analysis."""
        pass


class VectorizationPlugin(ChordMasterPlugin):
    """Base class for vectorization plugins."""

    def __init__(self, metadata: PluginMetadata):
        super().__init__(metadata)
        self.metadata.tags.append(PluginType.VECTORIZATION.value)

    @abstractmethod
    def vectorize_midi(self, midi_data: bytes, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Vectorize MIDI data."""
        pass

    @abstractmethod
    def validate_vectorization_parameters(self, parameters: Dict[str, Any]) -> List[str]:
        """Validate parameters for vectorization."""
        pass


class DatabasePlugin(ChordMasterPlugin):
    """Base class for database plugins."""

    def __init__(self, metadata: PluginMetadata):
        super().__init__(metadata)
        self.metadata.tags.append(PluginType.DATABASE.value)

    @abstractmethod
    def search_similar(self, query_vector: List[float], parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search for similar vectors."""
        pass

    @abstractmethod
    def add_vectors(self, vectors: List[Dict[str, Any]], parameters: Dict[str, Any]) -> bool:
        """Add vectors to the database."""
        pass

    @abstractmethod
    def validate_database_parameters(self, parameters: Dict[str, Any]) -> List[str]:
        """Validate parameters for database operations."""
        pass


class BatchPlugin(ChordMasterPlugin):
    """Base class for batch processing plugins."""

    def __init__(self, metadata: PluginMetadata):
        super().__init__(metadata)
        self.metadata.tags.append(PluginType.BATCH.value)

    @abstractmethod
    def process_batch(self, items: List[Dict[str, Any]], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Process a batch of items."""
        pass

    @abstractmethod
    def validate_batch_parameters(self, parameters: Dict[str, Any]) -> List[str]:
        """Validate parameters for batch processing."""
        pass