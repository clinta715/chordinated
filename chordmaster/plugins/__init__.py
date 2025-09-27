"""
ChordMaster Plugin System

This package provides the plugin architecture for ChordMaster CLI tools.
"""

from .base import (
    ChordMasterPlugin,
    PluginContext,
    PluginMetadata,
    PluginType,
    PluginState
)
from .registry import PluginRegistry, PluginLoadError
from .lifecycle import PluginLifecycleManager
from .communication import PluginCommunicationManager, PluginMessage, MessageType
from .discovery import PluginDiscoveryService

__all__ = [
    'ChordMasterPlugin',
    'PluginContext',
    'PluginMetadata',
    'PluginType',
    'PluginState',
    'PluginRegistry',
    'PluginLoadError',
    'PluginLifecycleManager',
    'PluginCommunicationManager',
    'PluginMessage',
    'MessageType',
    'PluginDiscoveryService'
]