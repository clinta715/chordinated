"""
Plugin Lifecycle Management

Manages the lifecycle of plugins including loading, initialization, and shutdown.
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional, Callable
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
import threading
import time

from .base import PluginState, PluginMetadata, ChordMasterPlugin, PluginContext


class LifecycleEvent(Enum):
    """Events in the plugin lifecycle."""
    LOADING = "loading"
    LOADED = "loaded"
    INITIALIZING = "initializing"
    INITIALIZED = "initialized"
    STARTING = "starting"
    STARTED = "started"
    STOPPING = "stopping"
    STOPPED = "stopped"
    ERROR = "error"


@dataclass
class LifecycleEventData:
    """Data associated with a lifecycle event."""
    plugin_name: str
    event: LifecycleEvent
    timestamp: float
    data: Any = None
    error: Optional[Exception] = None


class LifecycleListener(ABC):
    """Interface for listening to plugin lifecycle events."""

    def on_plugin_event(self, event_data: LifecycleEventData) -> None:
        """Called when a plugin lifecycle event occurs.

        Args:
            event_data: Data about the lifecycle event
        """
        pass

    def on_plugin_error(self, plugin_name: str, error: Exception) -> None:
        """Called when a plugin encounters an error.

        Args:
            plugin_name: Name of the plugin that encountered an error
            error: The error that occurred
        """
        pass


class PluginLifecycleManager:
    """Manages the lifecycle of plugins."""

    def __init__(self):
        self.plugins: Dict[str, ChordMasterPlugin] = {}
        self.listeners: List[LifecycleListener] = []
        self.logger = logging.getLogger('chordmaster.plugin.lifecycle')
        self._lock = threading.RLock()

    def register_plugin(self, plugin: ChordMasterPlugin) -> bool:
        """Register a plugin with the lifecycle manager.

        Args:
            plugin: Plugin to register

        Returns:
            True if registration successful
        """
        with self._lock:
            if plugin.metadata.name in self.plugins:
                self.logger.warning(f"Plugin {plugin.metadata.name} is already registered")
                return False

            self.plugins[plugin.metadata.name] = plugin
            self._emit_event(LifecycleEventData(
                plugin_name=plugin.metadata.name,
                event=LifecycleEvent.LOADED,
                timestamp=time.time()
            ))

            self.logger.info(f"Registered plugin: {plugin.metadata.name}")
            return True

    def unregister_plugin(self, plugin_name: str) -> bool:
        """Unregister a plugin.

        Args:
            plugin_name: Name of the plugin to unregister

        Returns:
            True if unregistration successful
        """
        with self._lock:
            if plugin_name not in self.plugins:
                self.logger.warning(f"Plugin {plugin_name} is not registered")
                return False

            plugin = self.plugins[plugin_name]

            # Stop plugin if it's running
            if plugin.state in [PluginState.RUNNING, PluginState.INITIALIZED]:
                self.stop_plugin(plugin_name)

            del self.plugins[plugin_name]

            self._emit_event(LifecycleEventData(
                plugin_name=plugin_name,
                event=LifecycleEvent.STOPPED,
                timestamp=time.time()
            ))

            self.logger.info(f"Unregistered plugin: {plugin_name}")
            return True

    def initialize_plugin(self, plugin_name: str, context: PluginContext) -> bool:
        """Initialize a plugin.

        Args:
            plugin_name: Name of the plugin to initialize
            context: Context for plugin initialization

        Returns:
            True if initialization successful
        """
        with self._lock:
            if plugin_name not in self.plugins:
                self.logger.error(f"Plugin {plugin_name} is not registered")
                return False

            plugin = self.plugins[plugin_name]

            if plugin.state != PluginState.LOADED:
                self.logger.warning(f"Plugin {plugin_name} is not in LOADED state")
                return False

            try:
                plugin.set_state(PluginState.INITIALIZING)
                self._emit_event(LifecycleEventData(
                    plugin_name=plugin_name,
                    event=LifecycleEvent.INITIALIZING,
                    timestamp=time.time()
                ))

                success = plugin.initialize(context)

                if success:
                    plugin.set_state(PluginState.INITIALIZED)
                    plugin.context = context
                    self._emit_event(LifecycleEventData(
                        plugin_name=plugin_name,
                        event=LifecycleEvent.INITIALIZED,
                        timestamp=time.time()
                    ))
                    self.logger.info(f"Initialized plugin: {plugin_name}")
                    return True
                else:
                    plugin.set_state(PluginState.ERROR)
                    self._emit_event(LifecycleEventData(
                        plugin_name=plugin_name,
                        event=LifecycleEvent.ERROR,
                        timestamp=time.time(),
                        error=Exception("Plugin initialization failed")
                    ))
                    self.logger.error(f"Failed to initialize plugin: {plugin_name}")
                    return False

            except Exception as e:
                plugin.set_state(PluginState.ERROR)
                self._emit_event(LifecycleEventData(
                    plugin_name=plugin_name,
                    event=LifecycleEvent.ERROR,
                    timestamp=time.time(),
                    error=e
                ))
                self.logger.error(f"Exception during plugin initialization {plugin_name}: {e}")
                return False

    def start_plugin(self, plugin_name: str) -> bool:
        """Start a plugin.

        Args:
            plugin_name: Name of the plugin to start

        Returns:
            True if start successful
        """
        with self._lock:
            if plugin_name not in self.plugins:
                self.logger.error(f"Plugin {plugin_name} is not registered")
                return False

            plugin = self.plugins[plugin_name]

            if plugin.state != PluginState.INITIALIZED:
                self.logger.warning(f"Plugin {plugin_name} is not in INITIALIZED state")
                return False

            try:
                plugin.set_state(PluginState.RUNNING)
                self._emit_event(LifecycleEventData(
                    plugin_name=plugin_name,
                    event=LifecycleEvent.STARTED,
                    timestamp=time.time()
                ))

                self.logger.info(f"Started plugin: {plugin_name}")
                return True

            except Exception as e:
                plugin.set_state(PluginState.ERROR)
                self._emit_event(LifecycleEventData(
                    plugin_name=plugin_name,
                    event=LifecycleEvent.ERROR,
                    timestamp=time.time(),
                    error=e
                ))
                self.logger.error(f"Exception during plugin start {plugin_name}: {e}")
                return False

    def stop_plugin(self, plugin_name: str) -> bool:
        """Stop a plugin.

        Args:
            plugin_name: Name of the plugin to stop

        Returns:
            True if stop successful
        """
        with self._lock:
            if plugin_name not in self.plugins:
                self.logger.error(f"Plugin {plugin_name} is not registered")
                return False

            plugin = self.plugins[plugin_name]

            if plugin.state not in [PluginState.RUNNING, PluginState.INITIALIZED]:
                self.logger.warning(f"Plugin {plugin_name} is not in RUNNING or INITIALIZED state")
                return False

            try:
                plugin.set_state(PluginState.STOPPING)
                self._emit_event(LifecycleEventData(
                    plugin_name=plugin_name,
                    event=LifecycleEvent.STOPPING,
                    timestamp=time.time()
                ))

                success = plugin.shutdown()

                if success:
                    plugin.set_state(PluginState.STOPPED)
                    self._emit_event(LifecycleEventData(
                        plugin_name=plugin_name,
                        event=LifecycleEvent.STOPPED,
                        timestamp=time.time()
                    ))
                    self.logger.info(f"Stopped plugin: {plugin_name}")
                    return True
                else:
                    plugin.set_state(PluginState.ERROR)
                    self._emit_event(LifecycleEventData(
                        plugin_name=plugin_name,
                        event=LifecycleEvent.ERROR,
                        timestamp=time.time(),
                        error=Exception("Plugin shutdown failed")
                    ))
                    self.logger.error(f"Failed to shutdown plugin: {plugin_name}")
                    return False

            except Exception as e:
                plugin.set_state(PluginState.ERROR)
                self._emit_event(LifecycleEventData(
                    plugin_name=plugin_name,
                    event=LifecycleEvent.ERROR,
                    timestamp=time.time(),
                    error=e
                ))
                self.logger.error(f"Exception during plugin shutdown {plugin_name}: {e}")
                return False

    def get_plugin_state(self, plugin_name: str) -> Optional[PluginState]:
        """Get the current state of a plugin.

        Args:
            plugin_name: Name of the plugin

        Returns:
            Plugin state or None if plugin not found
        """
        with self._lock:
            plugin = self.plugins.get(plugin_name)
            return plugin.state if plugin else None

    def get_all_plugin_states(self) -> Dict[str, PluginState]:
        """Get states of all plugins.

        Returns:
            Dictionary mapping plugin names to their states
        """
        with self._lock:
            return {name: plugin.state for name, plugin in self.plugins.items()}

    def register_listener(self, listener: LifecycleListener) -> None:
        """Register a lifecycle event listener.

        Args:
            listener: Listener to register
        """
        self.listeners.append(listener)
        self.logger.debug(f"Registered lifecycle listener: {listener.__class__.__name__}")

    def unregister_listener(self, listener: LifecycleListener) -> None:
        """Unregister a lifecycle event listener.

        Args:
            listener: Listener to unregister
        """
        try:
            self.listeners.remove(listener)
            self.logger.debug(f"Unregistered lifecycle listener: {listener.__class__.__name__}")
        except ValueError:
            pass

    def initialize_all_plugins(self, context: PluginContext) -> int:
        """Initialize all registered plugins.

        Args:
            context: Context for plugin initialization

        Returns:
            Number of plugins successfully initialized
        """
        success_count = 0
        with self._lock:
            for plugin_name in list(self.plugins.keys()):
                if self.initialize_plugin(plugin_name, context):
                    success_count += 1

        self.logger.info(f"Initialized {success_count}/{len(self.plugins)} plugins")
        return success_count

    def start_all_plugins(self) -> int:
        """Start all initialized plugins.

        Returns:
            Number of plugins successfully started
        """
        success_count = 0
        with self._lock:
            for plugin_name in list(self.plugins.keys()):
                if self.plugins[plugin_name].state == PluginState.INITIALIZED:
                    if self.start_plugin(plugin_name):
                        success_count += 1

        self.logger.info(f"Started {success_count} plugins")
        return success_count

    def stop_all_plugins(self) -> int:
        """Stop all running plugins.

        Returns:
            Number of plugins successfully stopped
        """
        success_count = 0
        with self._lock:
            for plugin_name in list(self.plugins.keys()):
                if self.plugins[plugin_name].state in [PluginState.RUNNING, PluginState.INITIALIZED]:
                    if self.stop_plugin(plugin_name):
                        success_count += 1

        self.logger.info(f"Stopped {success_count} plugins")
        return success_count

    def _emit_event(self, event_data: LifecycleEventData) -> None:
        """Emit a lifecycle event to all listeners.

        Args:
            event_data: Event data to emit
        """
        for listener in self.listeners:
            try:
                listener.on_plugin_event(event_data)
            except Exception as e:
                self.logger.error(f"Error in lifecycle listener: {e}")


class DefaultLifecycleListener(LifecycleListener):
    """Default lifecycle listener that logs events."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        self.logger = logger or logging.getLogger('chordmaster.plugin.lifecycle')

    def on_plugin_event(self, event_data: LifecycleEventData) -> None:
        """Log plugin lifecycle events."""
        if event_data.error:
            self.logger.error(f"Plugin {event_data.plugin_name}: {event_data.event.value} - Error: {event_data.error}")
        else:
            self.logger.info(f"Plugin {event_data.plugin_name}: {event_data.event.value}")

    def on_plugin_error(self, plugin_name: str, error: Exception) -> None:
        """Log plugin errors."""
        self.logger.error(f"Plugin {plugin_name} error: {error}")


class PluginHealthChecker:
    """Checks the health of plugins."""

    def __init__(self, lifecycle_manager: PluginLifecycleManager):
        self.lifecycle_manager = lifecycle_manager
        self.logger = logging.getLogger('chordmaster.plugin.health')

    def check_plugin_health(self, plugin_name: str) -> Dict[str, Any]:
        """Check the health of a specific plugin.

        Args:
            plugin_name: Name of the plugin to check

        Returns:
            Health status information
        """
        plugin = self.lifecycle_manager.plugins.get(plugin_name)
        if not plugin:
            return {
                'plugin_name': plugin_name,
                'healthy': False,
                'reason': 'Plugin not found'
            }

        status = plugin.get_status()
        healthy = (
            plugin.state in [PluginState.INITIALIZED, PluginState.RUNNING] and
            'error' not in status
        )

        return {
            'plugin_name': plugin_name,
            'healthy': healthy,
            'state': plugin.state.value,
            'status': status,
            'last_check': time.time()
        }

    def check_all_plugins_health(self) -> Dict[str, Dict[str, Any]]:
        """Check the health of all plugins.

        Returns:
            Health status for all plugins
        """
        results = {}
        for plugin_name in self.lifecycle_manager.plugins.keys():
            results[plugin_name] = self.check_plugin_health(plugin_name)
        return results

    def get_unhealthy_plugins(self) -> List[str]:
        """Get list of unhealthy plugins.

        Returns:
            List of unhealthy plugin names
        """
        unhealthy = []
        for plugin_name, health in self.check_all_plugins_health().items():
            if not health['healthy']:
                unhealthy.append(plugin_name)
        return unhealthy