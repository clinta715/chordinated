"""
Batch Processing CLI Tool

Command-line interface for batch processing operations.
"""

import argparse
import sys
import json
from typing import Dict, Any, List, Optional
from pathlib import Path

from ...cli.base import CLICommand, CLIConfig, ToolMetadata, ParameterSchema
from ...config import ConfigurationManager, get_default_manager
from ..base import ChordMasterError
from tools.data_quality.benchmark_qa_suite import BenchmarkQASuite


class BatchGenerator:
    """Local BatchGenerator implementation to avoid unresolved imports.
    
    Provides basic batch operations: generate, vectorize, analyze, convert.
    """

    def __init__(self, max_workers: int = 4, continue_on_error: bool = False, show_progress: bool = True):
        self.max_workers = max_workers
        self.continue_on_error = continue_on_error
        self.show_progress = show_progress

    def _ensure_output_dir(self, output_directory: str) -> None:
        Path(output_directory).mkdir(parents=True, exist_ok=True)

    def batch_generate_chord_progressions(self, input_files: List[str], output_directory: str, **op_params) -> List[Dict[str, Any]]:
        """Generate chord progressions using chord_progression_generator_fixed.py."""
        # Import locally to avoid global dependency
        import subprocess

        self._ensure_output_dir(output_directory)
        results: List[Dict[str, Any]] = []

        # Determine how many items to generate
        # If input_files provided, generate one per item; otherwise use 'count' or default 1
        count = len(input_files) if input_files else int(op_params.get('count', 1))
        items = input_files if input_files else [None] * count

        # Parameters with sensible defaults
        key = str(op_params.get('key', 'C'))
        mode = str(op_params.get('mode', 'major'))
        length = int(op_params.get('length', 8))
        complexity = int(op_params.get('complexity', 3))
        randomness = float(op_params.get('randomness', 0.5))

        for idx, item in enumerate(items, 1):
            try:
                args = [
                    sys.executable, 'chord_progression_generator_fixed.py',
                    '--key', key,
                    '--mode', mode,
                    '--length', str(length),
                    '--complexity', str(complexity),
                    '--randomness', str(randomness),
                ]
                completed = subprocess.run(args, capture_output=True, text=True)
                if completed.returncode != 0:
                    raise RuntimeError(completed.stderr.strip())

                # Extract created filename from stdout
                output_file = None
                for line in completed.stdout.splitlines():
                    if 'MIDI file created:' in line:
                        output_file = line.split(':', 1)[1].strip()
                        break

                # Move generated file to output_directory if found
                if output_file:
                    try:
                        src = Path(output_file)
                        dest = Path(output_directory) / src.name
                        if src.exists():
                            dest.parent.mkdir(parents=True, exist_ok=True)
                            src.replace(dest)
                            output_file = str(dest)
                    except Exception:
                        # Keep original location if move fails
                        pass

                results.append({
                    'file': item or f'generated_{idx}',
                    'success': True,
                    'output_file': output_file
                })
            except Exception as e:
                results.append({
                    'file': item or f'generated_{idx}',
                    'success': False,
                    'error': str(e)
                })
                if not self.continue_on_error:
                    break

        return results

    def batch_vectorize_midi_files(self, input_files: List[str], output_directory: str, **op_params) -> List[Dict[str, Any]]:
        """Vectorize MIDI files using CompositeVectorizer and write JSON outputs."""
        from midi_vectorizer import CompositeVectorizer, VectorizationConfig

        self._ensure_output_dir(output_directory)
        config = VectorizationConfig()
        vectorizer = CompositeVectorizer(config)
        results: List[Dict[str, Any]] = []

        for f in input_files:
            try:
                vec = vectorizer.vectorize_midi_file(f)
                out_path = Path(output_directory) / (Path(f).stem + '_vector.json')
                with open(out_path, 'w', encoding='utf-8') as out:
                    json.dump({'file': f, 'vector': vec.tolist()}, out, indent=2)
                results.append({'file': f, 'success': True, 'output_file': str(out_path)})
            except Exception as e:
                results.append({'file': f, 'success': False, 'error': str(e)})
                if not self.continue_on_error:
                    break

        return results

    def batch_analyze_midi_files(self, input_files: List[str], output_directory: str, **op_params) -> List[Dict[str, Any]]:
        """Analyze MIDI files and output basic metadata JSON using QA suite's analyzer."""
        qa_suite = BenchmarkQASuite()  # Uses internal analyzer for metadata extraction
        self._ensure_output_dir(output_directory)
        results: List[Dict[str, Any]] = []

        for f in input_files:
            try:
                # Using internal analyzer for practical metadata extraction
                meta = qa_suite._analyze_midi_file(f)  # Accessing internal method intentionally
                out_path = Path(output_directory) / (Path(f).stem + '_analysis.json')
                with open(out_path, 'w', encoding='utf-8') as out:
                    json.dump(meta, out, indent=2)
                results.append({'file': f, 'success': True, 'output_file': str(out_path)})
            except Exception as e:
                results.append({'file': f, 'success': False, 'error': str(e)})
                if not self.continue_on_error:
                    break

        return results

    def batch_convert_midi_files(self, input_files: List[str], output_directory: str, **op_params) -> List[Dict[str, Any]]:
        """Simple conversion: copy MIDI files to the output directory."""
        self._ensure_output_dir(output_directory)
        results: List[Dict[str, Any]] = []

        for f in input_files:
            try:
                src = Path(f)
                dest = Path(output_directory) / src.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(src.read_bytes())
                results.append({'file': f, 'success': True, 'output_file': str(dest)})
            except Exception as e:
                results.append({'file': f, 'success': False, 'error': str(e)})
                if not self.continue_on_error:
                    break

        return results
class BatchCommand(CLICommand):
    """CLI command for batch processing."""

    def __init__(self):
        metadata = ToolMetadata(
            name="batch",
            version="1.0.0",
            description="Process multiple files in batch operations",
            author="ChordMaster",
            category="batch",
            supported_formats=["json"]
        )

        super().__init__("batch", "Process multiple files in batch operations", metadata)

        # Define parameter schemas
        self.parameter_schemas = {
            'operation': ParameterSchema(
                type='str',
                required=True,
                description='Batch operation to perform',
                choices=['generate', 'vectorize', 'analyze', 'convert', 'validate']
            ),
            'input_files': ParameterSchema(
                type='list',
                required=True,
                description='List of input files to process',
                items=ParameterSchema(type='str')
            ),
            'output_directory': ParameterSchema(
                type='str',
                required=False,
                default='./output',
                description='Output directory for results'
            ),
            'parallel_jobs': ParameterSchema(
                type='int',
                required=False,
                default=4,
                description='Number of parallel jobs',
                min_value=1,
                max_value=32
            ),
            'continue_on_error': ParameterSchema(
                type='bool',
                required=False,
                default=False,
                description='Continue processing if individual items fail'
            ),
            'progress_reporting': ParameterSchema(
                type='bool',
                required=False,
                default=True,
                description='Show progress reporting'
            ),
            'operation_parameters': ParameterSchema(
                type='dict',
                required=False,
                description='Parameters for the batch operation'
            ),
            'output_format': ParameterSchema(
                type='str',
                required=False,
                default='json',
                description='Output format for individual results',
                choices=['json', 'midi', 'text', 'csv']
            ),
            'summary_output': ParameterSchema(
                type='str',
                required=False,
                description='File to write batch summary'
            ),
            'cleanup_temp_files': ParameterSchema(
                type='bool',
                required=False,
                default=True,
                description='Clean up temporary files after processing'
            ),
            'reference_manifest': ParameterSchema(
                type='str',
                required=False,
                default='./docs/quality/reference_manifest.json',
                description='Path to reference manifest for QA validation'
            )
        }

    def add_common_arguments(self):
        """Add command-specific arguments."""
        self.add_argument('--operation', '-o',
                         required=True,
                         choices=['generate', 'vectorize', 'analyze', 'convert', 'validate'],
                         help='Batch operation to perform')
        self.add_argument('--input-files', '-i',
                         nargs='+',
                         required=True,
                         help='Input files to process')
        self.add_argument('--output-directory', '-d',
                         default='./output',
                         help='Output directory for results (default: ./output)')
        self.add_argument('--parallel-jobs', '-j',
                         type=int,
                         default=4,
                         help='Number of parallel jobs (default: 4)')
        self.add_argument('--continue-on-error',
                         action='store_true',
                         help='Continue processing if individual items fail')
        self.add_argument('--no-progress',
                         action='store_false',
                         dest='progress_reporting',
                         help='Disable progress reporting')
        self.add_argument('--output-format', '-f',
                         default='json',
                         choices=['json', 'midi', 'text', 'csv'],
                         help='Output format for individual results (default: json)')
        self.add_argument('--summary-output', '-s',
                         help='File to write batch summary')
        self.add_argument('--no-cleanup',
                         action='store_false',
                         dest='cleanup_temp_files',
                         help='Do not clean up temporary files')
        self.add_argument('--operation-parameters', '-p',
                         help='JSON string with parameters for the batch operation')
        self.add_argument('--reference-manifest', '-rm',
                         default='./docs/quality/reference_manifest.json',
                         help='Path to reference manifest for QA validation')

    def execute(self, args: argparse.Namespace, config: CLIConfig) -> int:
        """Execute the batch command."""
        try:
            # Extract parameters
            parameters = self._extract_parameters(args)

            # Validate parameters
            self.validate_parameters(parameters)

            # Check input files exist
            for input_file in parameters['input_files']:
                if not Path(input_file).exists():
                    raise ChordMasterError(f"Input file not found: {input_file}")

            # Load configuration
            config_manager = get_default_manager()
            tool_config = config_manager.get_tool_config('batch_processor')
            if tool_config:
                parameters.update(tool_config)

            # Execute batch operation
            result = self._execute_batch_operation(parameters)

            # Format and output result
            output = self._format_output(result, parameters, config)
            self._write_output(output, parameters, config)

            operation = parameters['operation']
            file_count = len(parameters['input_files'])
            self.logger.info(f"Batch operation '{operation}' completed for {file_count} files")
            return 0

        except Exception as e:
            return self.handle_error(e, config)

    def _extract_parameters(self, args: argparse.Namespace) -> Dict[str, Any]:
        """Extract parameters from command line arguments."""
        parameters = {
            'operation': args.operation,
            'input_files': args.input_files,
            'output_directory': args.output_directory,
            'parallel_jobs': args.parallel_jobs,
            'continue_on_error': args.continue_on_error,
            'progress_reporting': args.progress_reporting,
            'output_format': args.output_format,
            'cleanup_temp_files': args.cleanup_temp_files
        }

        # Add optional parameters if provided
        if args.summary_output:
            parameters['summary_output'] = args.summary_output
        if args.operation_parameters:
            parameters['operation_parameters'] = json.loads(args.operation_parameters)
        if args.reference_manifest:
            parameters['reference_manifest'] = args.reference_manifest

        return parameters

    def _execute_batch_operation(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the batch operation."""
        try:
            # Import the core batch generator
            # Using local BatchGenerator implementation defined above

            # Create batch generator
            batch_gen = BatchGenerator(
                max_workers=parameters['parallel_jobs'],
                continue_on_error=parameters['continue_on_error'],
                show_progress=parameters['progress_reporting']
            )

            operation = parameters['operation']
            input_files = parameters['input_files']
            output_directory = parameters['output_directory']

            # Prepare operation parameters
            op_params = parameters.get('operation_parameters', {})

            # Enforce quality gates for operations that require it
            reference_manifest = parameters.get('reference_manifest', './docs/quality/reference_manifest.json')
            if not self._enforce_quality_gates(input_files, reference_manifest, operation):
                raise ChordMasterError(f"Quality gates failed for operation '{operation}'. Processing aborted.")

            # Execute batch operation
            if operation == 'generate':
                results = batch_gen.batch_generate_chord_progressions(
                    input_files=input_files,
                    output_directory=output_directory,
                    **op_params
                )
            elif operation == 'vectorize':
                results = batch_gen.batch_vectorize_midi_files(
                    input_files=input_files,
                    output_directory=output_directory,
                    **op_params
                )
            elif operation == 'analyze':
                results = batch_gen.batch_analyze_midi_files(
                    input_files=input_files,
                    output_directory=output_directory,
                    **op_params
                )
            elif operation == 'convert':
                results = batch_gen.batch_convert_midi_files(
                    input_files=input_files,
                    output_directory=output_directory,
                    **op_params
                )
            elif operation == 'validate':
                # Validate dataset using QA suite
                reference_manifest = parameters.get('reference_manifest', './docs/quality/reference_manifest.json')
                results = self._validate_dataset_quality(input_files, reference_manifest, output_directory)
            else:
                raise ChordMasterError(f"Unknown batch operation: {operation}")

            # Create result summary
            result = {
                'operation': operation,
                'input_files': input_files,
                'output_directory': output_directory,
                'total_files': len(input_files),
                'successful_files': sum(1 for r in results if r.get('success', False)),
                'failed_files': sum(1 for r in results if not r.get('success', False)),
                'results': results,
                'parameters': parameters.copy()
            }

            return result

        except ImportError as e:
            raise ChordMasterError(f"Core batch module not found: {e}")
        except Exception as e:
            raise ChordMasterError(f"Error executing batch operation: {e}")

    def _validate_dataset_quality(self, input_files: List[str], reference_manifest: str, output_directory: str) -> List[Dict[str, Any]]:
        """Validate dataset quality using the QA suite"""
        try:
            # Initialize QA suite
            qa_suite = BenchmarkQASuite()
            
            # Validate each input file or directory
            results = []
            for input_path in input_files:
                try:
                    # Evaluate the dataset against the reference
                    qa_results = qa_suite.evaluate_dataset(input_path, reference_manifest)
                    
                    # Generate reports
                    output_md = f"{output_directory}/{Path(input_path).stem}_qa_report.md"
                    output_json = f"{output_directory}/{Path(input_path).stem}_qa_results.json"
                    qa_suite.generate_report(qa_results, output_md, output_json)
                    
                    # Check if quality gates pass
                    quality_pass = qa_results.overall_pass
                    quality_tier = qa_results.quality_tier
                    
                    result = {
                        'file': input_path,
                        'success': True,
                        'quality_pass': quality_pass,
                        'quality_tier': quality_tier,
                        'qa_results': qa_results.summary
                    }
                    
                    # Log quality status
                    status_msg = f"Quality: {quality_tier.upper()} - {'PASS' if quality_pass else 'FAIL'}"
                    self.logger.info(f"Dataset {input_path}: {status_msg}")
                    
                    # If quality fails, log detailed issues
                    if not quality_pass:
                        failed_metrics = [m.metric_name for m in qa_results.metrics if not m.passed]
                        self.logger.warning(f"Failed metrics: {failed_metrics}")
                    
                    results.append(result)
                    
                except Exception as e:
                    self.logger.error(f"Quality validation failed for {input_path}: {e}")
                    results.append({
                        'file': input_path,
                        'success': False,
                        'error': str(e)
                    })
            
            return results
            
        except Exception as e:
            raise ChordMasterError(f"Error during quality validation: {e}")

    def _enforce_quality_gates(self, input_files: List[str], reference_manifest: str, operation: str) -> bool:
        """Enforce quality gates before processing operations"""
        if operation in ['generate', 'vectorize', 'analyze', 'convert']:  # Only validate for Tier-1 datasets
            # For now, we'll check if files look like generated progressions based on naming patterns
            generated_files = [f for f in input_files if 'chord_prog' in f.lower()]
            if generated_files:
                self.logger.info(f"Enforcing quality gates for {len(generated_files)} generated files")
                
                # Validate quality
                qa_suite = BenchmarkQASuite()
                # Create a temporary evaluation of the generated files
                for gen_file in generated_files:
                    try:
                        qa_results = qa_suite.evaluate_dataset(gen_file, reference_manifest)
                        if not qa_results.overall_pass:
                            self.logger.error(f"Quality gate failed for {gen_file}. Tier: {qa_results.quality_tier}")
                            return False
                    except Exception as e:
                        self.logger.error(f"Quality check error for {gen_file}: {e}")
                        return False
        
        return True

    def _format_output(self, result: Dict[str, Any], parameters: Dict[str, Any], config: CLIConfig) -> str:
        """Format the result as JSON."""
        return json.dumps(result, indent=2, ensure_ascii=False)

    def _write_output(self, output: str, parameters: Dict[str, Any], config: CLIConfig) -> None:
        """Write output to file or stdout."""
        summary_output = parameters.get('summary_output')

        if summary_output:
            try:
                Path(summary_output).parent.mkdir(parents=True, exist_ok=True)
                with open(summary_output, 'w', encoding='utf-8') as f:
                    f.write(output)
                self.logger.info(f"Summary written to: {summary_output}")
            except Exception as e:
                raise ChordMasterError(f"Failed to write summary file {summary_output}: {e}")
        else:
            # Write to stdout
            print(output)

    def get_parameter_schemas(self) -> Dict[str, ParameterSchema]:
        """Get parameter schemas for this command."""
        return self.parameter_schemas


def register_command(command_registry):
    """Register the batch command."""
    command = BatchCommand()
    command_registry.register_command(command)
    return command


if __name__ == '__main__':
    from ...cli.base import main
    sys.exit(main())
