"""
ChordMaster Configuration System

This package provides configuration management for ChordMaster CLI tools.
"""

from .schema import ConfigurationSchema, ToolConfiguration
from .manager import ConfigurationManager, create_default_configuration_manager, get_default_manager
from .defaults import get_default_config, get_tool_defaults
from ..cli.base import ParameterSchema

__all__ = [
    'ConfigurationSchema',
    'ParameterSchema',
    'ToolConfiguration',
    'ConfigurationManager',
    'get_default_config',
    'get_tool_defaults'
]