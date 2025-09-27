"""
Chord Progression Generator CLI Tool

Command-line interface for the chord progression generator.
"""

import argparse
import sys
import json
import random
from typing import Dict, Any, List, Optional
from pathlib import Path

from chordmaster.cli.base import CLICommand, CLIConfig, ToolMetadata, ParameterSchema
from ...config import ConfigurationManager, get_default_manager
from ..base import ChordMasterError


class ChordGeneratorCommand(CLICommand):
    """CLI command for chord progression generation."""

    def __init__(self):
        metadata = ToolMetadata(
            name="chord_generator",
            version="1.0.0",
            description="Generate chord progressions using AI",
            author="ChordMaster",
            category="generation",
            supported_formats=["midi", "json", "text"]
        )

        super().__init__("generate", "Generate chord progressions", metadata)

        # Define parameter schemas
        self.parameter_schemas = {
            'key': ParameterSchema(
                type='str',
                required=True,
                default='C',
                description='Root key for the progression',
                choices=['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
            ),
            'mode': ParameterSchema(
                type='str',
                required=True,
                default='major',
                description='Musical mode/scale',
                choices=['major', 'minor', 'dorian', 'phrygian', 'lydian', 'mixolydian', 'locrian', 'harmonic_minor']
            ),
            'length': ParameterSchema(
                type='int',
                required=True,
                default=8,
                description='Number of chords in the progression',
                min_value=4,
                max_value=32
            ),
            'complexity': ParameterSchema(
                type='int',
                required=False,
                default=3,
                description='Harmonic complexity level',
                min_value=1,
                max_value=5
            ),
            'randomness': ParameterSchema(
                type='float',
                required=False,
                default=0.5,
                description='Balance between structure and creativity',
                min_value=0.0,
                max_value=1.0
            ),
            'tempo': ParameterSchema(
                type='int',
                required=False,
                default=120,
                description='Tempo in BPM',
                min_value=60,
                max_value=200
            ),
            'output_format': ParameterSchema(
                type='str',
                required=False,
                default='midi',
                description='Output format',
                choices=['midi', 'json', 'text']
            ),
            'output_file': ParameterSchema(
                type='str',
                required=False,
                description='Output file path (defaults to stdout or auto-generated name)'
            ),
            'include_metadata': ParameterSchema(
                type='bool',
                required=False,
                default=True,
                description='Include generation metadata in output'
            ),
            'use_extensions': ParameterSchema(
                type='bool',
                required=False,
                default=True,
                description='Use chord extensions (7th, 9th, etc.)'
            ),
            'enforce_voice_leading': ParameterSchema(
                type='bool',
                required=False,
                default=False,
                description='Enforce smooth voice leading'
            )
        }

    def add_common_arguments(self):
        """Add command-specific arguments."""
        self.add_argument('--key', '-k',
                         default='C',
                         choices=['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'],
                         help='Root key for the progression (default: C)')
        self.add_argument('--mode', '-m',
                         default='major',
                         choices=['major', 'minor', 'dorian', 'phrygian', 'lydian', 'mixolydian', 'locrian', 'harmonic_minor'],
                         help='Musical mode/scale (default: major)')
        self.add_argument('--length', '-l',
                         type=int,
                         default=8,
                         help='Number of chords in the progression (default: 8)')
        self.add_argument('--complexity', '-c',
                         type=int,
                         default=3,
                         choices=range(1, 6),
                         help='Harmonic complexity level 1-5 (default: 3)')
        self.add_argument('--randomness', '-r',
                         type=float,
                         default=0.5,
                         help='Balance between structure and creativity 0.0-1.0 (default: 0.5)')
        self.add_argument('--tempo', '-t',
                         type=int,
                         default=120,
                         help='Tempo in BPM (default: 120)')
        self.add_argument('--output-format', '-f',
                         default='midi',
                         choices=['midi', 'json', 'text'],
                         help='Output format (default: midi)')
        self.add_argument('--output-file', '-o',
                         help='Output file path (defaults to stdout or auto-generated name)')
        self.add_argument('--include-metadata',
                         action='store_true',
                         default=True,
                         help='Include generation metadata in output')
        self.add_argument('--no-metadata',
                         action='store_false',
                         dest='include_metadata',
                         help='Do not include generation metadata')
        self.add_argument('--use-extensions',
                         action='store_true',
                         default=True,
                         help='Use chord extensions (7th, 9th, etc.)')
        self.add_argument('--no-extensions',
                         action='store_false',
                         dest='use_extensions',
                         help='Do not use chord extensions')
        self.add_argument('--enforce-voice-leading',
                         action='store_true',
                         help='Enforce smooth voice leading')

    def execute(self, args: argparse.Namespace, config: CLIConfig) -> int:
        """Execute the chord generation command."""
        try:
            # Extract parameters
            parameters = self._extract_parameters(args)

            # Validate parameters
            self.validate_parameters(parameters)

            # Load configuration
            config_manager = get_default_manager()
            tool_config = config_manager.get_tool_config('chord_generator')
            if tool_config:
                parameters.update(tool_config)

            # Generate chord progression
            result = self._generate_progression(parameters)

            # Format and output result
            output = self._format_output(result, parameters, config)
            self._write_output(output, parameters, config)

            self.logger.info(f"Generated {parameters['length']}-chord progression in {parameters['key']} {parameters['mode']}")
            return 0

        except Exception as e:
            return self.handle_error(e, config)

    def _extract_parameters(self, args: argparse.Namespace) -> Dict[str, Any]:
        """Extract parameters from command line arguments."""
        return {
            'key': args.key,
            'mode': args.mode,
            'length': args.length,
            'complexity': args.complexity,
            'randomness': args.randomness,
            'tempo': args.tempo,
            'output_format': args.output_format,
            'output_file': args.output_file,
            'include_metadata': args.include_metadata,
            'use_extensions': args.use_extensions,
            'enforce_voice_leading': args.enforce_voice_leading
        }

    def _generate_progression(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Generate chord progression using the existing script logic."""
        try:
            # Debug log for diagnosis validation
            self.logger.debug("Importing core generation components from chord_progression_generator")

            # Import core components from the script module
            from chord_progression_generator import (
                Key, Mode, ScaleDegreeChord, MODE_QUALITIES, SAMPLE_CHORD_PROGRESSIONS,
                ModeTransitionMatrixBuilder, ModeAwareHarmonicConstraintChecker, blend_with_randomness
            )

            # Build key and config variables
            key = Key(parameters['key'], Mode(parameters['mode'].lower()))
            length = parameters['length']
            complexity = parameters['complexity']
            randomness = parameters['randomness']
            use_extensions = parameters['use_extensions']

            # Prepare sample database from module-level data
            sample_db = {
                'major': SAMPLE_CHORD_PROGRESSIONS.get(Mode.MAJOR, []),
                'minor': SAMPLE_CHORD_PROGRESSIONS.get(Mode.MINOR, []),
                'dorian': SAMPLE_CHORD_PROGRESSIONS.get(Mode.DORIAN, []),
                'phrygian': SAMPLE_CHORD_PROGRESSIONS.get(Mode.PHRYGIAN, []),
                'lydian': SAMPLE_CHORD_PROGRESSIONS.get(Mode.LYDIAN, []),
                'mixolydian': SAMPLE_CHORD_PROGRESSIONS.get(Mode.MIXOLYDIAN, []),
                'locrian': SAMPLE_CHORD_PROGRESSIONS.get(Mode.LOCRIAN, []),
                'harmonic_minor': SAMPLE_CHORD_PROGRESSIONS.get(Mode.HARMONIC_MINOR, []),
            }

            # Build transition matrices from samples in the current mode
            matrix_builder = ModeTransitionMatrixBuilder(sample_db)
            chord_sequences: List[List[Any]] = []
            for progression in sample_db.get(key.mode.value, []):
                try:
                    absolute_progression = [deg.to_absolute_chord(key) for deg in progression]
                    chord_sequences.append(absolute_progression)
                except ValueError as e:
                    self.logger.debug(f"Skipping invalid progression in samples: {e}")
                    continue
            matrix_builder.build_from_data(chord_sequences, max_order=5)

            # Initialize constraint checker
            constraint_checker = ModeAwareHarmonicConstraintChecker(complexity, key.mode)

            # Generate chords sequence
            chords: List[Any] = []
            all_possible_degrees = [ScaleDegreeChord(d, MODE_QUALITIES[key.mode][d - 1]) for d in range(1, 8)]
            all_possible_chords = [d.to_absolute_chord(key) for d in all_possible_degrees]

            current_state: List[ScaleDegreeChord] = []
            for i in range(length):
                if i == 0:
                    # Start with tonic
                    next_degree = ScaleDegreeChord(1, MODE_QUALITIES[key.mode][0])
                    # Add simple extension logic if enabled
                    if use_extensions:
                        possible_extensions = ['7', '9', '11', '13']
                        if random.random() < 0.3:
                            next_degree.extensions.append(random.choice(possible_extensions))
                else:
                    # Use transition matrix with randomness blending
                    current_abs = tuple(d.to_absolute_chord(key) for d in current_state)
                    probs = matrix_builder.get_next_chord_probabilities(current_abs)
                    blended_probs = blend_with_randomness(probs, randomness, all_possible_chords)
                    next_chord = random.choices(list(blended_probs.keys()), weights=list(blended_probs.values()))[0]

                    # Map back to degree
                    next_degree = None
                    for deg in all_possible_degrees:
                        if deg.to_absolute_chord(key) == next_chord:
                            next_degree = deg
                            break
                    if not next_degree:
                        next_degree = ScaleDegreeChord(1, MODE_QUALITIES[key.mode][0])  # Fallback

                    # Add extension if enabled and none present
                    if use_extensions and not next_degree.extensions:
                        possible_extensions = ['7', '9', '11', '13']
                        if random.random() < 0.3:
                            next_degree.extensions.append(random.choice(possible_extensions))

                # Constraint validation
                if current_state and not constraint_checker.is_valid_transition(current_state[-1], next_degree):
                    valid_degrees = [d for d in all_possible_degrees if constraint_checker.is_valid_transition(current_state[-1], d)]
                    next_degree = random.choice(valid_degrees) if valid_degrees else ScaleDegreeChord(1, MODE_QUALITIES[key.mode][0])

                chords.append(next_degree.to_absolute_chord(key))
                current_state.append(next_degree)

            # Create result
            result = {
                'chords': [str(chord) for chord in chords],
                'parameters': parameters.copy(),
                'metadata': {
                    'generator': 'script_logic',
                    'version': '1.0.0'
                }
            }

            if parameters['include_metadata']:
                result['metadata'].update({
                    'key': parameters['key'],
                    'mode': parameters['mode'],
                    'length': parameters['length'],
                    'complexity': parameters['complexity'],
                    'randomness': parameters['randomness'],
                    'tempo': parameters['tempo'],
                    'use_extensions': parameters['use_extensions'],
                    'enforce_voice_leading': parameters['enforce_voice_leading']
                })

            # Debug log to confirm end of generation
            self.logger.debug(f"Generated progression: {result['chords']}")
            return result

        except ImportError as e:
            raise ChordMasterError(f"Core generator module not found: {e}")
        except Exception as e:
            raise ChordMasterError(f"Error generating chord progression: {e}")

    def _format_output(self, result: Dict[str, Any], parameters: Dict[str, Any], config: CLIConfig) -> str:
        """Format the result according to output format."""
        output_format = parameters['output_format']

        if output_format == 'json':
            return json.dumps(result, indent=2, ensure_ascii=False)
        elif output_format == 'text':
            return self._format_text_output(result)
        else:
            # For MIDI, return the result as-is (would be binary data)
            return json.dumps(result, ensure_ascii=False)

    def _format_text_output(self, result: Dict[str, Any]) -> str:
        """Format result as human-readable text."""
        chords = result['chords']
        metadata = result.get('metadata', {})

        output = []
        output.append(f"Chord Progression ({len(chords)} chords)")
        output.append("=" * 50)

        for i, chord in enumerate(chords, 1):
            output.append(f"{i:2d}. {chord}")

        if metadata:
            output.append("")
            output.append("Metadata:")
            for key, value in metadata.items():
                output.append(f"  {key}: {value}")

        return "\n".join(output)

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
    """Register the chord generator command."""
    command = ChordGeneratorCommand()
    command_registry.register_command(command)
    return command