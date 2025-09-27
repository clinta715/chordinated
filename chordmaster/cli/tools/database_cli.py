"""
Vector Database CLI Tool

Command-line interface for vector database operations.
"""

import argparse
import sys
import json
from typing import Dict, Any, List, Optional
from pathlib import Path

from ...cli.base import CLICommand, CLIConfig, ToolMetadata, ParameterSchema
from ...config import ConfigurationManager, get_default_manager
from ..base import ChordMasterError


class DatabaseCommand(CLICommand):
    """CLI command for vector database operations."""

    def __init__(self):
        metadata = ToolMetadata(
            name="database",
            version="1.0.0",
            description="Manage vector database operations for similarity search",
            author="ChordMaster",
            category="database",
            supported_formats=["json"]
        )

        super().__init__("database", "Manage vector database operations", metadata)

        # Define parameter schemas
        self.parameter_schemas = {
            'database_path': ParameterSchema(
                type='str',
                required=True,
                description='Path to the vector database'
            ),
            'operation': ParameterSchema(
                type='str',
                required=True,
                default='search',
                description='Database operation to perform',
                choices=['search', 'add', 'remove', 'update', 'rebuild', 'info']
            ),
            'query_vector': ParameterSchema(
                type='list',
                required=False,
                description='Query vector for similarity search',
                
            ),
            'similarity_threshold': ParameterSchema(
                type='float',
                required=False,
                default=0.7,
                description='Similarity threshold for search results',
                min_value=0.0,
                max_value=1.0
            ),
            'max_results': ParameterSchema(
                type='int',
                required=False,
                default=10,
                description='Maximum number of results to return',
                min_value=1,
                max_value=1000
            ),
            'output_file': ParameterSchema(
                type='str',
                required=False,
                description='Output file path for results'
            ),
            'include_metadata': ParameterSchema(
                type='bool',
                required=False,
                default=True,
                description='Include metadata in results'
            ),
            'sort_by': ParameterSchema(
                type='str',
                required=False,
                default='similarity',
                description='Sort results by field',
                choices=['similarity', 'timestamp', 'filename']
            ),
            'sort_order': ParameterSchema(
                type='str',
                required=False,
                default='desc',
                description='Sort order',
                choices=['asc', 'desc']
            ),
            'metadata_filter': ParameterSchema(
                type='dict',
                required=False,
                description='Metadata filters for search'
            ),
            'vector_file': ParameterSchema(
                type='str',
                required=False,
                description='Path to vector file for add operation'
            ),
            'vector_id': ParameterSchema(
                type='str',
                required=False,
                description='Vector ID for remove/update operations'
            )
        }

    def add_common_arguments(self):
        """Add command-specific arguments."""
        self.add_argument('--database-path', '-d',
                         required=True,
                         help='Path to the vector database')
        self.add_argument('--operation', '-o',
                         default='search',
                         choices=['search', 'add', 'remove', 'update', 'rebuild', 'info'],
                         help='Database operation to perform (default: search)')
        self.add_argument('--query-vector', '-q',
                         type=float,
                         nargs='+',
                         help='Query vector for similarity search')
        self.add_argument('--similarity-threshold', '-t',
                         type=float,
                         default=0.7,
                         help='Similarity threshold for search results (default: 0.7)')
        self.add_argument('--max-results', '-m',
                         type=int,
                         default=10,
                         help='Maximum number of results to return (default: 10)')
        self.add_argument('--output-file', '-f',
                         help='Output file path for results')
        self.add_argument('--no-metadata',
                         action='store_false',
                         dest='include_metadata',
                         help='Exclude metadata from results')
        self.add_argument('--sort-by',
                         default='similarity',
                         choices=['similarity', 'timestamp', 'filename'],
                         help='Sort results by field (default: similarity)')
        self.add_argument('--sort-order',
                         default='desc',
                         choices=['asc', 'desc'],
                         help='Sort order (default: desc)')
        self.add_argument('--metadata-filter',
                         help='Metadata filters as JSON string')
        self.add_argument('--vector-file',
                         help='Path to vector file for add operation')
        self.add_argument('--vector-id',
                         help='Vector ID for remove/update operations')

    def execute(self, args: argparse.Namespace, config: CLIConfig) -> int:
        """Execute the database command."""
        try:
            # Extract parameters
            parameters = self._extract_parameters(args)

            # Validate parameters
            self.validate_parameters(parameters)

            # Load configuration
            config_manager = get_default_manager()
            tool_config = config_manager.get_tool_config('database')
            if tool_config:
                parameters.update(tool_config)

            # Execute database operation
            result = self._execute_operation(parameters)

            # Format and output result
            output = self._format_output(result, parameters, config)
            self._write_output(output, parameters, config)

            operation = parameters['operation']
            self.logger.info(f"Database operation '{operation}' completed successfully")
            return 0

        except Exception as e:
            return self.handle_error(e, config)

    def _extract_parameters(self, args: argparse.Namespace) -> Dict[str, Any]:
        """Extract parameters from command line arguments."""
        parameters = {
            'database_path': args.database_path,
            'operation': args.operation,
            'similarity_threshold': args.similarity_threshold,
            'max_results': args.max_results,
            'include_metadata': args.include_metadata,
            'sort_by': args.sort_by,
            'sort_order': args.sort_order
        }

        # Add optional parameters if provided
        if args.query_vector:
            parameters['query_vector'] = args.query_vector
        if args.output_file:
            parameters['output_file'] = args.output_file
        if args.metadata_filter:
            parameters['metadata_filter'] = json.loads(args.metadata_filter)
        if args.vector_file:
            parameters['vector_file'] = args.vector_file
        if args.vector_id:
            parameters['vector_id'] = args.vector_id

        return parameters

    def _execute_operation(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the database operation."""
        try:
            # Import the core database
            from midi_vector_database import MidiVectorDatabase

            # Create database instance
            database = MidiVectorDatabase(parameters['database_path'])

            operation = parameters['operation']

            if operation == 'search':
                return self._execute_search(database, parameters)
            elif operation == 'add':
                return self._execute_add(database, parameters)
            elif operation == 'remove':
                return self._execute_remove(database, parameters)
            elif operation == 'update':
                return self._execute_update(database, parameters)
            elif operation == 'rebuild':
                return self._execute_rebuild(database, parameters)
            elif operation == 'info':
                return self._execute_info(database, parameters)
            else:
                raise ChordMasterError(f"Unknown operation: {operation}")

        except ImportError as e:
            raise ChordMasterError(f"Core database module not found: {e}")
        except Exception as e:
            raise ChordMasterError(f"Error executing database operation: {e}")

    def _execute_search(self, database, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute search operation."""
        if 'query_vector' not in parameters:
            raise ChordMasterError("Query vector required for search operation")

        results = database.search_similar(
            query_vector=parameters['query_vector'],
            threshold=parameters['similarity_threshold'],
            max_results=parameters['max_results'],
            include_metadata=parameters['include_metadata']
        )

        return {
            'operation': 'search',
            'query_vector': parameters['query_vector'],
            'threshold': parameters['similarity_threshold'],
            'max_results': parameters['max_results'],
            'results': results,
            'count': len(results)
        }

    def _execute_add(self, database, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute add operation."""
        if 'vector_file' not in parameters:
            raise ChordMasterError("Vector file required for add operation")

        vector_file = Path(parameters['vector_file'])
        if not vector_file.exists():
            raise ChordMasterError(f"Vector file not found: {vector_file}")

        # Load vector data from file
        with open(vector_file, 'r', encoding='utf-8') as f:
            vector_data = json.load(f)

        success = database.add_vectors([vector_data])

        return {
            'operation': 'add',
            'vector_file': str(vector_file),
            'success': success,
            'message': 'Vector added successfully' if success else 'Failed to add vector'
        }

    def _execute_remove(self, database, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute remove operation."""
        if 'vector_id' not in parameters:
            raise ChordMasterError("Vector ID required for remove operation")

        success = database.remove_vector(parameters['vector_id'])

        return {
            'operation': 'remove',
            'vector_id': parameters['vector_id'],
            'success': success,
            'message': 'Vector removed successfully' if success else 'Failed to remove vector'
        }

    def _execute_update(self, database, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute update operation."""
        if 'vector_id' not in parameters or 'vector_file' not in parameters:
            raise ChordMasterError("Vector ID and vector file required for update operation")

        vector_file = Path(parameters['vector_file'])
        if not vector_file.exists():
            raise ChordMasterError(f"Vector file not found: {vector_file}")

        # Load vector data from file
        with open(vector_file, 'r', encoding='utf-8') as f:
            vector_data = json.load(f)

        success = database.update_vector(parameters['vector_id'], vector_data)

        return {
            'operation': 'update',
            'vector_id': parameters['vector_id'],
            'vector_file': str(vector_file),
            'success': success,
            'message': 'Vector updated successfully' if success else 'Failed to update vector'
        }

    def _execute_rebuild(self, database, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute rebuild operation."""
        # This would trigger a database rebuild
        # For now, return a placeholder response
        return {
            'operation': 'rebuild',
            'message': 'Database rebuild initiated',
            'note': 'This operation may take some time to complete'
        }

    def _execute_info(self, database, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute info operation."""
        # Get database information
        info = database.get_database_info()

        return {
            'operation': 'info',
            'database_path': parameters['database_path'],
            'info': info
        }

    def _format_output(self, result: Dict[str, Any], parameters: Dict[str, Any], config: CLIConfig) -> str:
        """Format the result as JSON."""
        return json.dumps(result, indent=2, ensure_ascii=False)

    def _write_output(self, output: str, parameters: Dict[str, Any], config: CLIConfig) -> None:
        """Write output to file or stdout."""
        output_file = parameters.get('output_file')

        if output_file:
            try:
                Path(output_file).parent.mkdir(parents=True, exist_ok=True)
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(output)
                self.logger.info(f"Output written to: {output_file}")
            except Exception as e:
                raise ChordMasterError(f"Failed to write output file {output_file}: {e}")
        else:
            # Write to stdout
            print(output)

    def get_parameter_schemas(self) -> Dict[str, ParameterSchema]:
        """Get parameter schemas for this command."""
        return self.parameter_schemas


def register_command(command_registry):
    """Register the database command."""
    command = DatabaseCommand()
    command_registry.register_command(command)
    return command


if __name__ == '__main__':
    from ...cli.base import main
    sys.exit(main())