"""
MIDI Vectorizer CLI Tool

Command-line interface for the MIDI vectorizer.
"""

import argparse
import sys
import json
from typing import Dict, Any, List, Optional
from pathlib import Path

from ...cli.base import CLICommand, CLIConfig, ToolMetadata, ParameterSchema
from ...config import ConfigurationManager, get_default_manager
from ..base import ChordMasterError


class VectorizerCommand(CLICommand):
    """CLI command for MIDI vectorization."""

    def __init__(self):
        metadata = ToolMetadata(
            name="vectorizer",
            version="1.0.0",
            description="Convert MIDI files to vector representations",
            author="ChordMaster",
            category="analysis",
            supported_formats=["json", "csv", "numpy"]
        )

        super().__init__("vectorize", "Convert MIDI files to vector representations", metadata)

        # Define parameter schemas
        self.parameter_schemas = {
            'input_file': ParameterSchema(
                type='str',
                required=True,
                description='Path to input MIDI file',
                validation_rules={'pattern': r'.*\.(mid|midi)$'}
            ),
            'output_format': ParameterSchema(
                type='str',
                required=False,
                default='json',
                description='Output format for vectors',
                choices=['json', 'csv', 'numpy']
            ),
            'output_file': ParameterSchema(
                type='str',
                required=False,
                description='Output file path (defaults to auto-generated name)'
            ),
            'vector_type': ParameterSchema(
                type='str',
                required=False,
                default='chroma',
                description='Type of vector representation',
                choices=['chroma', 'pitch_class', 'rhythm', 'full']
            ),
            'window_size': ParameterSchema(
                type='int',
                required=False,
                default=8,
                description='Analysis window size in beats',
                min_value=1,
                max_value=32
            ),
            'hop_length': ParameterSchema(
                type='int',
                required=False,
                default=4,
                description='Hop length between analysis windows',
                min_value=1,
                max_value=16
            ),
            'sample_rate': ParameterSchema(
                type='int',
                required=False,
                default=44100,
                description='Audio sample rate for analysis',
                min_value=8000,
                max_value=192000
            ),
            'normalization': ParameterSchema(
                type='bool',
                required=False,
                default=True,
                description='Normalize vector values'
            ),
            'smoothing': ParameterSchema(
                type='float',
                required=False,
                default=0.5,
                description='Smoothing factor for vector features',
                min_value=0.0,
                max_value=1.0
            ),
            'include_tempo': ParameterSchema(
                type='bool',
                required=False,
                default=True,
                description='Include tempo information in vectors'
            ),
            'include_key': ParameterSchema(
                type='bool',
                required=False,
                default=True,
                description='Include key information in vectors'
            ),
            'chroma_features': ParameterSchema(
                type='dict',
                required=False,
                description='Chroma-specific feature settings'
            ),
            'rhythm_features': ParameterSchema(
                type='dict',
                required=False,
                description='Rhythm-specific feature settings'
            )
        }

    def add_common_arguments(self):
        """Add command-specific arguments."""
        self.add_argument('--input-file', '-i',
                         required=True,
                         help='Path to input MIDI file')
        self.add_argument('--output-format', '-f',
                         default='json',
                         choices=['json', 'csv', 'numpy'],
                         help='Output format for vectors (default: json)')
        self.add_argument('--output-file', '-o',
                         help='Output file path (defaults to auto-generated name)')
        self.add_argument('--vector-type', '-t',
                         default='chroma',
                         choices=['chroma', 'pitch_class', 'rhythm', 'full'],
                         help='Type of vector representation (default: chroma)')
        self.add_argument('--window-size', '-w',
                         type=int,
                         default=8,
                         help='Analysis window size in beats (default: 8)')
        self.add_argument('--hop-length', '-p',
                         type=int,
                         default=4,
                         help='Hop length between analysis windows (default: 4)')
        self.add_argument('--sample-rate', '-s',
                         type=int,
                         default=44100,
                         help='Audio sample rate for analysis (default: 44100)')
        self.add_argument('--no-normalization',
                         action='store_false',
                         dest='normalization',
                         help='Disable vector normalization')
        self.add_argument('--smoothing', '-m',
                         type=float,
                         default=0.5,
                         help='Smoothing factor for vector features 0.0-1.0 (default: 0.5)')
        self.add_argument('--no-tempo',
                         action='store_false',
                         dest='include_tempo',
                         help='Exclude tempo information from vectors')
        self.add_argument('--no-key',
                         action='store_false',
                         dest='include_key',
                         help='Exclude key information from vectors')

    def execute(self, args: argparse.Namespace, config: CLIConfig) -> int:
        """Execute the vectorization command."""
        try:
            # Extract parameters
            parameters = self._extract_parameters(args)

            # Validate parameters
            self.validate_parameters(parameters)

            # Check input file exists
            if not Path(parameters['input_file']).exists():
                raise ChordMasterError(f"Input file not found: {parameters['input_file']}")

            # Load configuration
            config_manager = get_default_manager()
            tool_config = config_manager.get_tool_config('vectorizer')
            if tool_config:
                parameters.update(tool_config)

            # Vectorize MIDI file
            result = self._vectorize_midi(parameters)

            # Format and output result
            output = self._format_output(result, parameters, config)
            self._write_output(output, parameters, config)

            self.logger.info(f"Vectorized {parameters['input_file']} to {parameters['vector_type']} vectors")
            return 0

        except Exception as e:
            return self.handle_error(e, config)

    def _extract_parameters(self, args: argparse.Namespace) -> Dict[str, Any]:
        """Extract parameters from command line arguments."""
        return {
            'input_file': args.input_file,
            'output_format': args.output_format,
            'output_file': args.output_file,
            'vector_type': args.vector_type,
            'window_size': args.window_size,
            'hop_length': args.hop_length,
            'sample_rate': args.sample_rate,
            'normalization': args.normalization,
            'smoothing': args.smoothing,
            'include_tempo': args.include_tempo,
            'include_key': args.include_key
        }

    def _vectorize_midi(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Vectorize MIDI file using the core vectorizer."""
        try:
            # Import the core vectorizer
            from ...vectorizers.midi_vectorizer import CompositeVectorizer, VectorizationConfig

            # Create vectorizer
            vectorizer = CompositeVectorizer(VectorizationConfig(normalize_vectors=parameters.get('normalization', True)))

            # Load and vectorize MIDI file
            vector_np = vectorizer.vectorize_midi_file(parameters['input_file'])

            # Create result
            result = {
                'input_file': parameters['input_file'],
                'vector_type': parameters['vector_type'],
                'vectors': [vector_np.tolist()],
                'parameters': parameters.copy(),
                'metadata': {
                    'vectorizer': 'MIDIVectorizer',
                    'timestamp': None,  # Would be set by vectorizer
                    'version': '1.0.0'
                }
            }

            return result

        except ImportError as e:
            raise ChordMasterError(f"Core vectorizer module not found: {e}")
        except Exception as e:
            raise ChordMasterError(f"Error vectorizing MIDI file: {e}")

    def _format_output(self, result: Dict[str, Any], parameters: Dict[str, Any], config: CLIConfig) -> str:
        """Format the result according to output format."""
        output_format = parameters['output_format']

        if output_format == 'json':
            return json.dumps(result, indent=2, ensure_ascii=False)
        elif output_format == 'csv':
            return self._format_csv_output(result)
        else:
            # For numpy, return as JSON (would be binary data)
            return json.dumps(result, ensure_ascii=False)

    def _format_csv_output(self, result: Dict[str, Any]) -> str:
        """Format result as CSV."""
        vectors = result['vectors']
        vector_type = result['vector_type']

        if not vectors:
            return "vector_index,value\n"

        # Get vector dimensions
        if isinstance(vectors[0], list):
            dimensions = len(vectors[0])
        else:
            dimensions = len(vectors[0].keys())

        # Create CSV header
        header = "vector_index"
        for i in range(dimensions):
            header += f",dim_{i}"
        header += "\n"

        # Create CSV rows
        rows = []
        for i, vector in enumerate(vectors):
            if isinstance(vector, list):
                row = f"{i},{','.join(map(str, vector))}"
            else:
                # Handle dictionary vectors
                values = [str(vector.get(f'dim_{j}', 0)) for j in range(dimensions)]
                row = f"{i},{','.join(values)}"
            rows.append(row)

        return header + "\n".join(rows)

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
    """Register the vectorizer command."""
    command = VectorizerCommand()
    command_registry.register_command(command)
    return command


if __name__ == '__main__':
    from ...cli.base import main
    sys.exit(main())