"""
ChordMaster CLI Main Entry Point

Main entry point for the ChordMaster command-line interface with tool discovery,
routing, global options, and help system.
"""

import sys
import os
from typing import Dict, Any, List, Optional
import argparse

from .base import (
    ChordMasterCLI,
    CLICommand,
    CLIConfig,
    ChordMasterError,
    CLIUtils
)
from .tools.generator_cli import ChordGeneratorCommand
from .tools.vectorizer_cli import VectorizerCommand
from .tools.database_cli import DatabaseCommand
from .tools.batch_cli import BatchCommand
from chordmaster.config.defaults import initialize_default_config_directory
from chordmaster.config import ConfigurationManager, create_default_configuration_manager


class MainCommand(CLICommand):
    """Main command that handles global options and tool routing."""

    def __init__(self):
        super().__init__(
            name="chordmaster",
            description="ChordMaster - Advanced Chord Progression Generation and Analysis"
        )

        # Initialize argument parser for global options
        self.parser = argparse.ArgumentParser(
            prog='chordmaster',
            description=self.description,
            formatter_class=argparse.RawDescriptionHelpFormatter
        )

        # Global configuration
        self.config_manager = None
        self.plugin_manager = None

    def add_argument(self, *args, **kwargs):
        """Add argument to the parser."""
        return self.parser.add_argument(*args, **kwargs)

    def get_parser(self) -> argparse.ArgumentParser:
        """Get the argument parser."""
        return self.parser

    def add_common_arguments(self):
        """Add global arguments."""
        self.add_argument('--version', '-V',
                         action='store_true',
                         default=False,
                         help='Show version information')
        self.add_argument('--list-tools',
                         action='store_true',
                         help='List all available tools')
        self.add_argument('--tool-info',
                         metavar='TOOL',
                         help='Show information about a specific tool')
        self.add_argument('--config-path',
                         help='Path to configuration directory')
        self.add_argument('--create-config',
                         action='store_true',
                         help='Create default configuration files')
        self.add_argument('--validate-config',
                         metavar='CONFIG_FILE',
                         help='Validate configuration file')

    def execute(self, args: argparse.Namespace, config: CLIConfig) -> int:
        """Execute the main command."""
        try:
            # Handle global options first
            if args.version:
                self._show_version()
                return 0

            if args.list_tools:
                self._list_tools()
                return 0

            if args.tool_info:
                self._show_tool_info(args.tool_info)
                return 0

            if args.create_config:
                self._create_config(args.config_path)
                return 0

            if args.validate_config:
                return self._validate_config(args.validate_config)

            # Initialize components
            self._initialize_components(config)

            # Load configuration
            self._load_configuration(config)

            # Load plugins
            self._load_plugins(config)

            # Show help if no specific command
            if not hasattr(args, 'command') or not args.command:
                self._show_main_help()
                return 0

            # Route to appropriate tool
            return self._route_to_tool(args, config)

        except Exception as e:
            return self.handle_error(e, config)

    def _show_version(self) -> None:
        """Show version information."""
        print("ChordMaster CLI v1.0.0")
        print("Advanced Chord Progression Generation and Analysis")
        print("Copyright (c) 2024 ChordMaster")
        print("")
        print("Core Components:")
        print("  - Chord Progression Generator")
        print("  - MIDI Vectorizer")
        print("  - Vector Database")
        print("  - Batch Processor")
        print("")
        print("Plugin System:")
        print("  - Extensible architecture")
        print("  - Inter-plugin communication")
        print("  - Configuration-driven operation")

    def _list_tools(self) -> None:
        """List all available tools."""
        print("Available ChordMaster Tools:")
        print("=" * 50)

        tools = [
            {
                'name': 'generate',
                'description': 'Generate chord progressions using AI',
                'category': 'generation'
            },
            {
                'name': 'vectorize',
                'description': 'Convert MIDI files to vector representations',
                'category': 'analysis'
            },
            {
                'name': 'database',
                'description': 'Manage vector database operations',
                'category': 'database'
            },
            {
                'name': 'batch',
                'description': 'Process multiple files in batch operations',
                'category': 'batch'
            }
        ]

        # Group by category
        categories: Dict[str, List[Dict[str, str]]] = {}
        for tool in tools:
            category = tool['category']
            if category not in categories:
                categories[category] = []
            categories[category].append(tool)

        # Display by category
        for category in sorted(categories.keys()):
            print(f"\n{category.title()} Tools:")
            print("-" * (len(category) + 6))

            for tool in sorted(categories[category], key=lambda x: x['name']):
                print(f"  {tool['name']:<12} - {tool['description']}")

        print("")
        print("Use 'chordmaster <tool> --help' for detailed help on a specific tool.")

    def _show_tool_info(self, tool_name: str) -> None:
        """Show information about a specific tool."""
        tool_info = {
            'generate': {
                'name': 'Chord Progression Generator',
                'description': 'Generate chord progressions using AI with customizable parameters',
                'parameters': [
                    'key: Root key (C, D, E, etc.)',
                    'mode: Musical mode (major, minor, dorian, etc.)',
                    'length: Number of chords (4-32)',
                    'complexity: Harmonic complexity (1-5)',
                    'randomness: Balance between structure and creativity (0.0-1.0)',
                    'tempo: Tempo in BPM',
                    'output_format: Output format (midi, json, text)'
                ],
                'examples': [
                    'chordmaster generate --key C --mode major --length 8',
                    'chordmaster generate --key A --mode minor --complexity 4 --output-format midi'
                ]
            },
            'vectorize': {
                'name': 'MIDI Vectorizer',
                'description': 'Convert MIDI files to vector representations for analysis',
                'parameters': [
                    'input_file: Path to input MIDI file',
                    'output_format: Output format (json, csv, numpy)',
                    'vector_type: Type of vector (chroma, pitch_class, rhythm, full)',
                    'window_size: Analysis window size in beats',
                    'hop_length: Hop length between windows'
                ],
                'examples': [
                    'chordmaster vectorize --input-file song.mid --vector-type chroma',
                    'chordmaster vectorize -i progression.mid -f json -t rhythm'
                ]
            },
            'database': {
                'name': 'Vector Database',
                'description': 'Manage vector database operations for similarity search',
                'parameters': [
                    'database_path: Path to the vector database',
                    'operation: Operation type (search, add, remove, update, rebuild, info)',
                    'query_vector: Query vector for similarity search',
                    'similarity_threshold: Similarity threshold (0.0-1.0)',
                    'max_results: Maximum number of results'
                ],
                'examples': [
                    'chordmaster database --database-path ./vectors --operation search --query-vector 0.1 0.2 0.3',
                    'chordmaster database -d ./vectors --operation info'
                ]
            },
            'batch': {
                'name': 'Batch Processor',
                'description': 'Process multiple files in batch operations',
                'parameters': [
                    'operation: Batch operation (generate, vectorize, analyze, convert)',
                    'input_files: List of input files',
                    'output_directory: Output directory',
                    'parallel_jobs: Number of parallel jobs'
                ],
                'examples': [
                    'chordmaster batch --operation generate --input-files *.mid --output-directory ./output',
                    'chordmaster batch -o vectorize -i *.mid -d ./vectors --parallel-jobs 8'
                ]
            }
        }

        if tool_name not in tool_info:
            print(f"Unknown tool: {tool_name}")
            print(f"Available tools: {', '.join(tool_info.keys())}")
            return

        info = tool_info[tool_name]

        print(f"{info['name']}")
        print("=" * len(info['name']))
        print(f"Description: {info['description']}")
        print()

        print("Parameters:")
        for param in info['parameters']:
            print(f"  {param}")
        print()

        print("Examples:")
        for example in info['examples']:
            print(f"  {example}")

    def _create_config(self, config_path: Optional[str] = None) -> None:
        """Create default configuration files."""
        

        config_dir = config_path or './config'
        print(f"Creating default configuration in: {config_dir}")

        try:
            initialize_default_config_directory(config_dir)
            print("✓ Configuration files created successfully!")
            print(f"Configuration directory: {config_dir}")
            print("Files created:")
            print("  - minimal.json (basic configuration)")
            print("  - advanced.json (comprehensive configuration)")
            print("  - chord_generator_template.json")
            print("  - vectorizer_template.json")
            print("  - database_template.json")
            print("  - README.md (configuration instructions)")
        except Exception as e:
            raise ChordMasterError(f"Failed to create configuration: {e}")

    def _validate_config(self, config_file: str) -> int:
        """Validate configuration file."""
        try:
            

            # Load configuration
            config_data = CLIUtils.load_json_file(config_file)

            # Validate against schema
            config_manager = create_default_configuration_manager()
            errors = config_manager.schema.validate_configuration(config_data)

            if errors:
                print(f"Configuration validation failed for {config_file}:")
                for i, error in enumerate(errors, 1):
                    print(f"  {i}. {error}")
                return 1
            else:
                print(f"✓ Configuration {config_file} is valid")
                return 0

        except Exception as e:
            print(f"Error validating configuration {config_file}: {e}")
            return 1

    def _initialize_components(self, config: CLIConfig) -> None:
        """Initialize core components."""
        try:
            # Initialize configuration manager
            
            self.config_manager = create_default_configuration_manager()

            # Initialize plugin manager
            from .base import PluginManager
            self.plugin_manager = PluginManager()

            self.logger.info("Components initialized successfully")

        except Exception as e:
            raise ChordMasterError(f"Failed to initialize components: {e}")

    def _load_configuration(self, config: CLIConfig) -> None:
        """Load configuration from files."""
        if not self.config_manager:
            return

        try:
            # Load default configuration
            config_data = self.config_manager.load_configuration('default')

            # Override with user-specified config file if provided
            if config.config_file:
                user_config = CLIUtils.load_json_file(config.config_file)
                config_data = self.config_manager.merge_configurations(config_data, user_config)

            self.logger.info("Configuration loaded successfully")

        except Exception as e:
            self.logger.warning(f"Failed to load configuration: {e}")
            # Continue with empty configuration

    def _load_plugins(self, config: CLIConfig) -> None:
        """Load plugins."""
        if not self.plugin_manager:
            return

        try:
            from ..plugins import PluginDiscoveryService
            from ..plugins.registry import PluginRegistry

            # Create plugin registry and discovery service
            registry = PluginRegistry()
            discovery = PluginDiscoveryService(registry)

            # Discover built-in plugins
            discovery.discover_plugins_in_directory('chordmaster/plugins')

            # Discover user plugins
            discovery.discover_user_plugins()

            self.logger.info(f"Loaded {len(registry.list_plugin_classes())} plugin classes")

        except Exception as e:
            self.logger.warning(f"Failed to load plugins: {e}")

    def _route_to_tool(self, args: argparse.Namespace, config: CLIConfig) -> int:
        """Route command to appropriate tool."""
        command_name = args.command

        # Create a simple command registry for routing
        class SimpleCommandRegistry:
            def __init__(self):
                self.commands = {}

            def register_command(self, command):
                self.commands[command.name] = command

            def get_command(self, name):
                return self.commands.get(name)

        registry = SimpleCommandRegistry()

        # Register available commands
        registry.register_command(ChordGeneratorCommand())
        registry.register_command(VectorizerCommand())
        registry.register_command(DatabaseCommand())
        registry.register_command(BatchCommand())

        # Get and execute command
        command = registry.get_command(command_name)
        if not command:
            raise ChordMasterError(f"Unknown command: {command_name}")

        return command.execute(args, config)

    def _show_main_help(self) -> None:
        """Show main help."""
        print("ChordMaster CLI - Advanced Chord Progression Generation and Analysis")
        print("=" * 70)
        print()
        print("Usage:")
        print("  chordmaster [global-options] <tool> [tool-options]")
        print("  chordmaster --list-tools")
        print("  chordmaster --tool-info <tool>")
        print("  chordmaster --help")
        print()
        print("Global Options:")
        print("  --version, -V          Show version information")
        print("  --list-tools           List all available tools")
        print("  --tool-info <tool>     Show information about a specific tool")
        print("  --config-path <path>   Path to configuration directory")
        print("  --create-config        Create default configuration files")
        print("  --validate-config <file>  Validate configuration file")
        print("  --verbose, -v          Enable verbose output")
        print("  --debug, -d            Enable debug mode")
        print("  --output-format <fmt>  Output format (text, json, yaml)")
        print("  --config-file <file>   Configuration file to load")
        print("  --log-level <level>    Logging level (DEBUG, INFO, WARNING, ERROR)")
        print()
        print("Available Tools:")
        print("  generate    Generate chord progressions")
        print("  vectorize   Convert MIDI files to vectors")
        print("  database    Manage vector database operations")
        print("  batch       Process multiple files in batch")
        print()
        print("Examples:")
        print("  chordmaster generate --key C --mode major --length 8")
        print("  chordmaster vectorize --input-file song.mid")
        print("  chordmaster database --database-path ./vectors --operation search")
        print("  chordmaster batch --operation generate --input-files *.mid")
        print()
        print("For detailed help on a specific tool, use:")
        print("  chordmaster <tool> --help")


def main(args: Optional[List[str]] = None) -> int:
    """Main entry point for ChordMaster CLI."""
    # Create main CLI instance
    cli = ChordMasterCLI()

    # Register the main command
    main_cmd = MainCommand()
    cli.register_command(main_cmd)
    # Register tool commands for direct invocation (so "generate", "vectorize", etc. work)
    cli.register_command(ChordGeneratorCommand())
    cli.register_command(VectorizerCommand())
    cli.register_command(DatabaseCommand())
    cli.register_command(BatchCommand())

    # Execute
    return cli.run(args)


if __name__ == '__main__':
    sys.exit(main())