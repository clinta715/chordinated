#!/usr/bin/env python3
"""
ChordMaster Centralized Error Handler

Provides comprehensive error handling with helpful command-line suggestions
for all common issues that users might encounter.
"""

import json
import logging
import os
import sys
import traceback
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from enum import Enum

logger = logging.getLogger(__name__)


class ErrorCode(str, Enum):
    """Standardized error codes for consistent error handling."""
    PORT_IN_USE = "port_in_use"
    MISSING_DEPENDENCIES = "missing_dependencies"
    CONFIG_NOT_FOUND = "config_not_found"
    DATABASE_ERROR = "database_error"
    PERMISSION_DENIED = "permission_denied"
    FILE_NOT_FOUND = "file_not_found"
    INVALID_CONFIGURATION = "invalid_configuration"
    NETWORK_ERROR = "network_error"
    MEMORY_ERROR = "memory_error"
    UNKNOWN_ERROR = "unknown_error"


class ErrorSuggestion:
    """Represents a single error with suggestions and command-line solutions."""

    def __init__(self, error_code: ErrorCode, title: str, description: str,
                 suggestions: List[str], commands: List[str], context_vars: Dict[str, Any] = None):
        self.error_code = error_code
        self.title = title
        self.description = description
        self.suggestions = suggestions
        self.commands = commands
        self.context_vars = context_vars or {}

    def format_message(self, **context) -> str:
        """Format the error message with context variables."""
        message = f"❌ {self.title}\n"
        message += f"   {self.description}\n"

        if self.suggestions:
            message += "\n💡 Suggestions:\n"
            for suggestion in self.suggestions:
                message += f"   • {suggestion}\n"

        if self.commands:
            message += "\n🔧 Command solutions:\n"
            for cmd in self.commands[:5]:  # Limit to 5 commands to avoid spam
                try:
                    formatted_cmd = cmd.format(**self.context_vars, **context)
                    message += f"   {formatted_cmd}\n"
                except KeyError:
                    message += f"   {cmd}\n"

            if len(self.commands) > 5:
                message += f"   ... and {len(self.commands) - 5} more options\n"

        return message


class ChordMasterErrorHandler:
    """Centralized error handling system for ChordMaster."""

    # Comprehensive error catalog with solutions
    ERROR_CATALOG = {
        ErrorCode.PORT_IN_USE: ErrorSuggestion(
            ErrorCode.PORT_IN_USE,
            "Port Already in Use",
            "The specified port is already being used by another application",
            [
                "The port you specified is occupied by another process",
                "Try using a different port or stop the conflicting application",
                "You can check what's using the port and stop it if appropriate"
            ],
            [
                "python quickstart/start_gui.py --port {next_port}",
                "python quickstart/start_gui.py --port 3000",
                "python quickstart/start_gui.py --port 8081",
                "lsof -ti:{port} | xargs kill -9  # Kill process (Linux/Mac)",
                "netstat -ano | findstr :{port}  # Find process (Windows)",
                "taskkill /PID {pid} /F  # Kill by PID (Windows)"
            ],
            {"next_port": 8001}
        ),

        ErrorCode.MISSING_DEPENDENCIES: ErrorSuggestion(
            ErrorCode.MISSING_DEPENDENCIES,
            "Missing Dependencies",
            "Required Python packages or system dependencies are not installed",
            [
                "Some required packages are missing from your Python environment",
                "Install the missing dependencies to continue",
                "Make sure you have Python 3.8+ and pip installed"
            ],
            [
                "python setup/install.py --gui",
                "pip install -r setup/requirements-gui.txt",
                "pip install fastapi uvicorn websockets",
                "python setup/install_gui.py",
                "python --version  # Check Python version"
            ]
        ),

        ErrorCode.CONFIG_NOT_FOUND: ErrorSuggestion(
            ErrorCode.CONFIG_NOT_FOUND,
            "Configuration Not Found",
            "Application configuration file is missing or corrupted",
            [
                "No valid configuration file was found",
                "The application needs configuration to know how to run",
                "Create a new configuration file with appropriate settings"
            ],
            [
                "python setup/create_config.py --type dev",
                "python setup/create_config.py --type prod",
                "python setup/create_config.py --type minimal",
                "python setup/create_config.py --list",
                "python setup/install.py --config"
            ]
        ),

        ErrorCode.DATABASE_ERROR: ErrorSuggestion(
            ErrorCode.DATABASE_ERROR,
            "Database Error",
            "There was an issue with the vector database or data storage",
            [
                "Database connection or configuration problem detected",
                "Check database settings and recreate if necessary",
                "Ensure you have sufficient disk space and permissions"
            ],
            [
                "python quickstart/start_cli.py database --operation rebuild",
                "python setup/create_config.py --type dev",
                "python setup/init_databases.py",
                "python quickstart/start_gui.py --help",
                "chmod -R 755 data/  # Fix permissions"
            ]
        ),

        ErrorCode.PERMISSION_DENIED: ErrorSuggestion(
            ErrorCode.PERMISSION_DENIED,
            "Permission Denied",
            "Insufficient permissions to access required resources",
            [
                "The application doesn't have permission to access files or directories",
                "Check file permissions and run with appropriate privileges",
                "Some operations require elevated permissions"
            ],
            [
                "chmod -R 755 chordmaster/",
                "sudo python quickstart/start_gui.py",
                "python setup/create_config.py --type dev",
                "ls -la chordmaster/  # Check permissions",
                "whoami  # Check current user"
            ]
        ),

        ErrorCode.FILE_NOT_FOUND: ErrorSuggestion(
            ErrorCode.FILE_NOT_FOUND,
            "Required Files Missing",
            "Some required application files are missing or corrupted",
            [
                "Essential application files are not found",
                "The installation may be incomplete or files were moved/deleted",
                "Reinstall or rebuild the missing components"
            ],
            [
                "python setup/install.py --gui",
                "python setup/install_gui.py",
                "python setup/create_config.py --type dev",
                "npm install  # in chordmaster/gui/web/",
                "python setup/validate_installation.py"
            ]
        ),

        ErrorCode.INVALID_CONFIGURATION: ErrorSuggestion(
            ErrorCode.INVALID_CONFIGURATION,
            "Invalid Configuration",
            "The configuration file contains invalid or incompatible settings",
            [
                "Configuration file has invalid syntax or incompatible values",
                "Some settings may be missing or have wrong data types",
                "Reset configuration to default values"
            ],
            [
                "python setup/create_config.py --type dev",
                "python setup/create_config.py --type minimal",
                "rm config/gui_config.json  # Remove invalid config",
                "python setup/install.py --config",
                "python quickstart/start_gui.py --help"
            ]
        ),

        ErrorCode.NETWORK_ERROR: ErrorSuggestion(
            ErrorCode.NETWORK_ERROR,
            "Network Error",
            "Network connectivity or configuration issue",
            [
                "Unable to establish network connection or bind to interface",
                "Check network settings and firewall configuration",
                "Ensure the host and port are accessible"
            ],
            [
                "python quickstart/start_gui.py --host localhost --port 8000",
                "python quickstart/start_gui.py --host 0.0.0.0 --port 8000",
                "netstat -tlnp | grep :8000  # Check port usage",
                "ping localhost  # Test local connectivity",
                "sudo ufw status  # Check firewall (Linux)"
            ]
        ),

        ErrorCode.MEMORY_ERROR: ErrorSuggestion(
            ErrorCode.MEMORY_ERROR,
            "Insufficient Memory",
            "The system doesn't have enough memory to run the application",
            [
                "Not enough RAM available for the requested operation",
                "Try reducing memory usage or freeing up system resources",
                "Large operations may require more system memory"
            ],
            [
                "python quickstart/start_gui.py --help",
                "free -h  # Check memory usage (Linux)",
                "ps aux --sort=-%mem | head -10  # Top memory users",
                "python setup/create_config.py --type minimal",
                "sync && echo 3 > /proc/sys/vm/drop_caches  # Clear cache (Linux)"
            ]
        )
    }

    @classmethod
    def get_error_suggestion(cls, error_code: ErrorCode, **context) -> ErrorSuggestion:
        """Get error suggestion for the given error code."""
        return cls.ERROR_CATALOG.get(error_code, cls._get_unknown_error_suggestion(error_code, context))

    @classmethod
    def _get_unknown_error_suggestion(cls, error_code: ErrorCode, context: Dict[str, Any]) -> ErrorSuggestion:
        """Create suggestion for unknown error types."""
        return ErrorSuggestion(
            ErrorCode.UNKNOWN_ERROR,
            "Unknown Error",
            f"An unexpected error occurred: {error_code}",
            [
                "An error occurred that wasn't anticipated",
                "This may be due to system configuration or environment issues",
                "Check the logs for more detailed information"
            ],
            [
                "python quickstart/start_gui.py --help",
                "python setup/create_config.py --type dev",
                "python setup/install.py --gui",
                "python quickstart/start_gui.py --debug"
            ]
        )

    @classmethod
    def detect_error_type(cls, error: Exception, context: Dict[str, Any] = None) -> ErrorCode:
        """Automatically detect the error type from the exception."""
        context = context or {}
        error_msg = str(error).lower()
        error_type = type(error).__name__.lower()

        # Port-related errors
        if any(keyword in error_msg for keyword in ["address already in use", "port", "bind"]):
            return ErrorCode.PORT_IN_USE

        # Dependency errors
        if any(keyword in error_msg for keyword in ["no module named", "import error", "module not found"]):
            return ErrorCode.MISSING_DEPENDENCIES

        # Configuration errors
        if any(keyword in error_msg for keyword in ["config", "configuration", "json", "yaml", "invalid"]):
            return ErrorCode.INVALID_CONFIGURATION

        # Database errors
        if any(keyword in error_msg for keyword in ["database", "db", "sqlite", "chroma", "vector"]):
            return ErrorCode.DATABASE_ERROR

        # Permission errors
        if any(keyword in error_msg for keyword in ["permission", "access denied", "forbidden"]):
            return ErrorCode.PERMISSION_DENIED

        # File not found errors
        if any(keyword in error_msg for keyword in ["no such file", "not found", "missing"]):
            return ErrorCode.FILE_NOT_FOUND

        # Network errors
        if any(keyword in error_msg for keyword in ["network", "connection", "host", "interface"]):
            return ErrorCode.NETWORK_ERROR

        # Memory errors
        if any(keyword in error_msg for keyword in ["memory", "out of memory", "cannot allocate"]):
            return ErrorCode.MEMORY_ERROR

        return ErrorCode.UNKNOWN_ERROR

    @classmethod
    def handle_error(cls, error: Exception, context: Dict[str, Any] = None,
                    show_traceback: bool = False) -> int:
        """Handle an error and provide helpful suggestions."""
        context = context or {}

        # Detect error type
        error_code = cls.detect_error_type(error, context)

        # Get appropriate suggestion
        suggestion = cls.get_error_suggestion(error_code, **context)

        # Format and display error message
        error_message = suggestion.format_message(**context)
        print(error_message)

        # Log the error
        logger.error(f"Error [{error_code}]: {error}")
        if show_traceback:
            logger.error(traceback.format_exc())

        # Return appropriate exit code
        return 1

    @classmethod
    def create_helpful_error_message(cls, error: Exception, context: Dict[str, Any] = None) -> str:
        """Create a helpful error message without printing."""
        context = context or {}
        error_code = cls.detect_error_type(error, context)
        suggestion = cls.get_error_suggestion(error_code, **context)
        return suggestion.format_message(**context)


def handle_common_errors(func):
    """Decorator to add comprehensive error handling to functions."""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyboardInterrupt:
            print("\n⚠️  Operation cancelled by user.")
            return 130
        except Exception as e:
            return ChordMasterErrorHandler.handle_error(e, show_traceback=True)

    return wrapper


def suggest_solution(error: Exception, context: Dict[str, Any] = None) -> str:
    """Get a solution suggestion for an error."""
    return ChordMasterErrorHandler.create_helpful_error_message(error, context)


if __name__ == "__main__":
    # Example usage and testing
    print("ChordMaster Error Handler - Example Usage")
    print("=" * 50)

    # Test different error types
    test_errors = [
        (Exception("Address already in use: port 8000"), {"port": 8000}),
        (Exception("No module named 'fastapi'"), {}),
        (Exception("Configuration file not found"), {}),
        (Exception("Permission denied: access to /data"), {}),
        (ModuleNotFoundError("No module named 'missing_package'"), {})
    ]

    for i, (error, context) in enumerate(test_errors, 1):
        print(f"\n{i}. Testing: {error}")
        print("-" * 30)
        ChordMasterErrorHandler.handle_error(error, context)
        print()