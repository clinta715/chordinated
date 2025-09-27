"""
Default Configuration Values

Provides default configuration values and templates for ChordMaster tools.
"""

import json
from typing import Dict, Any, List
from pathlib import Path

from .schema import (
    ConfigurationSchema,
    ToolConfiguration,
    ConfigurationParameter,
    create_chord_generator_schema,
    create_vectorizer_schema,
    create_database_schema
)
from .manager import ConfigurationManager


def get_default_global_config() -> Dict[str, Any]:
    """Get default global configuration."""
    return {
        'verbose': False,
        'debug': False,
        'output_format': 'json',
        'log_level': 'INFO',
        'ipc_protocol': 'json',
        'default_timeout': 300,
        'max_concurrent_jobs': 4,
        'temp_directory': '/tmp/chordmaster',
        'cache_directory': '~/.chordmaster/cache',
        'plugin_directories': ['~/.chordmaster/plugins', './plugins'],
        'database': {
            'default_path': '~/.chordmaster/vectors',
            'max_results': 100,
            'similarity_threshold': 0.7,
            'auto_backup': True
        },
        'generation': {
            'default_key': 'C',
            'default_mode': 'major',
            'default_length': 8,
            'default_complexity': 3,
            'default_randomness': 0.5,
            'max_polyphony': 4,
            'tempo_range': [60, 200],
            'time_signature': '4/4'
        },
        'analysis': {
            'default_window_size': 8,
            'default_hop_length': 4,
            'vector_types': ['chroma', 'rhythm', 'pitch_class'],
            'normalization': True,
            'smoothing': 0.5
        }
    }


def get_default_tool_config(tool_name: str) -> Dict[str, Any]:
    """Get default configuration for a specific tool."""
    defaults = {
        'chord_generator': {
            'key': 'C',
            'mode': 'major',
            'length': 8,
            'complexity': 3,
            'randomness': 0.5,
            'tempo': 120,
            'time_signature': '4/4',
            'output_format': 'midi',
            'include_metadata': True,
            'use_extensions': True,
            'max_polyphony': 4
        },
        'vectorizer': {
            'output_format': 'json',
            'vector_type': 'chroma',
            'window_size': 8,
            'hop_length': 4,
            'sample_rate': 44100,
            'normalization': True,
            'smoothing': 0.5,
            'include_tempo': True,
            'include_key': True
        },
        'database': {
            'operation': 'search',
            'similarity_threshold': 0.7,
            'max_results': 10,
            'include_metadata': True,
            'sort_by': 'similarity',
            'sort_order': 'desc'
        },
        'batch_processor': {
            'parallel_jobs': 4,
            'max_batch_size': 100,
            'output_directory': './output',
            'continue_on_error': False,
            'progress_reporting': True,
            'cleanup_temp_files': True
        }
    }

    return defaults.get(tool_name, {})


def get_tool_defaults() -> Dict[str, Dict[str, Any]]:
    """Get default configurations for all tools."""
    return {
        'chord_generator': get_default_tool_config('chord_generator'),
        'vectorizer': get_default_tool_config('vectorizer'),
        'database': get_default_tool_config('database'),
        'batch_processor': get_default_tool_config('batch_processor')
    }


def get_default_config() -> Dict[str, Any]:
    """Get complete default configuration."""
    return {
        'global': get_default_global_config(),
        'tools': get_tool_defaults()
    }


def create_sample_config_file(output_path: str = './config/default.json') -> None:
    """Create a sample configuration file."""
    config = get_default_config()

    # Ensure output directory exists
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Save configuration
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def create_tool_config_template(tool_name: str, output_path: str) -> None:
    """Create a configuration template for a specific tool."""
    tool_config = get_default_tool_config(tool_name)

    template = {
        'global': {
            'verbose': False,
            'debug': False,
            'output_format': 'json'
        },
        'tools': {
            tool_name: tool_config
        }
    }

    # Ensure output directory exists
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Save template
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(template, f, indent=2, ensure_ascii=False)


def create_advanced_config_example(output_path: str = './config/advanced.json') -> None:
    """Create an advanced configuration example with comments."""
    config = {
        'global': {
            'verbose': True,
            'debug': False,
            'output_format': 'json',
            'log_level': 'INFO',
            'ipc_protocol': 'json',
            'default_timeout': 300,
            'max_concurrent_jobs': 4,
            'temp_directory': '/tmp/chordmaster',
            'cache_directory': '~/.chordmaster/cache',
            'plugin_directories': [
                '~/.chordmaster/plugins',
                './plugins',
                '/usr/local/share/chordmaster/plugins'
            ],
            'database': {
                'default_path': '~/.chordmaster/vectors',
                'max_results': 100,
                'similarity_threshold': 0.7,
                'auto_backup': True,
                'backup_interval': 3600
            },
            'generation': {
                'default_key': 'C',
                'default_mode': 'major',
                'default_length': 8,
                'default_complexity': 3,
                'default_randomness': 0.5,
                'max_polyphony': 4,
                'tempo_range': [60, 200],
                'time_signature': '4/4',
                'allowed_keys': ['C', 'D', 'E', 'G', 'A'],
                'allowed_modes': ['major', 'minor', 'dorian', 'mixolydian'],
                'use_chord_extensions': True,
                'enforce_voice_leading': True,
                'max_chord_duration': 16
            },
            'analysis': {
                'default_window_size': 8,
                'default_hop_length': 4,
                'vector_types': ['chroma', 'rhythm', 'pitch_class', 'full'],
                'normalization': True,
                'smoothing': 0.5,
                'feature_extraction': {
                    'use_cqt': True,
                    'use_stft': False,
                    'use_mfcc': False,
                    'cqt_bins': 88,
                    'stft_window': 2048,
                    'stft_hop': 512
                },
                'similarity_metrics': ['cosine', 'euclidean', 'manhattan']
            }
        },
        'tools': {
            'chord_generator': {
                'key': 'C',
                'mode': 'major',
                'length': 8,
                'complexity': 3,
                'randomness': 0.5,
                'tempo': 120,
                'time_signature': '4/4',
                'output_format': 'midi',
                'include_metadata': True,
                'use_extensions': True,
                'max_polyphony': 4,
                'chord_progression_rules': {
                    'allow_parallel_fifths': False,
                    'prefer_smooth_voice_leading': True,
                    'max_leap_size': 7,
                    'prefer_common_tones': True,
                    'cadence_strength': 'medium'
                },
                'rhythm_patterns': {
                    'default_pattern': [1, 1, 1, 1],
                    'allow_syncopation': True,
                    'max_rhythmic_complexity': 3
                }
            },
            'vectorizer': {
                'output_format': 'json',
                'vector_type': 'chroma',
                'window_size': 8,
                'hop_length': 4,
                'sample_rate': 44100,
                'normalization': True,
                'smoothing': 0.5,
                'include_tempo': True,
                'include_key': True,
                'chroma_features': {
                    'use_cqt': True,
                    'cqt_bins': 12,
                    'cqt_resolution': 2,
                    'smoothing_filter_size': 5
                },
                'rhythm_features': {
                    'extract_onsets': True,
                    'extract_beats': True,
                    'extract_tempo': True,
                    'rhythm_histogram_bins': 60
                }
            },
            'database': {
                'operation': 'search',
                'similarity_threshold': 0.7,
                'max_results': 10,
                'include_metadata': True,
                'sort_by': 'similarity',
                'sort_order': 'desc',
                'search_filters': {
                    'key_filter': None,
                    'tempo_range': [80, 160],
                    'complexity_range': [1, 5],
                    'duration_range': [30, 300]
                },
                'indexing': {
                    'rebuild_on_add': False,
                    'optimize_on_query': True,
                    'max_index_size': 10000,
                    'index_type': 'hnsw'
                }
            },
            'batch_processor': {
                'parallel_jobs': 4,
                'max_batch_size': 100,
                'output_directory': './output',
                'continue_on_error': False,
                'progress_reporting': True,
                'cleanup_temp_files': True,
                'job_timeout': 600,
                'retry_failed': True,
                'max_retries': 3,
                'retry_delay': 5,
                'memory_limit': '2GB',
                'cpu_limit': 80,
                'quality_control': {
                    'validate_outputs': True,
                    'check_similarity': True,
                    'min_similarity_score': 0.8
                }
            }
        }
    }

    # Ensure output directory exists
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Save advanced configuration
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def create_minimal_config_example(output_path: str = './config/minimal.json') -> None:
    """Create a minimal configuration example."""
    config = {
        'global': {
            'output_format': 'json'
        },
        'tools': {
            'chord_generator': {
                'key': 'C',
                'mode': 'major',
                'length': 4,
                'output_format': 'midi'
            }
        }
    }

    # Ensure output directory exists
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Save minimal configuration
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get_config_templates() -> Dict[str, str]:
    """Get configuration templates for documentation."""
    return {
        'minimal': json.dumps({
            'global': {
                'output_format': 'json'
            },
            'tools': {
                'chord_generator': {
                    'key': 'C',
                    'mode': 'major',
                    'length': 4,
                    'output_format': 'midi'
                }
            }
        }, indent=2),

        'standard': json.dumps({
            'global': {
                'verbose': False,
                'debug': False,
                'output_format': 'json',
                'log_level': 'INFO'
            },
            'tools': {
                'chord_generator': {
                    'key': 'C',
                    'mode': 'major',
                    'length': 8,
                    'complexity': 3,
                    'randomness': 0.5,
                    'tempo': 120,
                    'output_format': 'midi'
                },
                'vectorizer': {
                    'output_format': 'json',
                    'vector_type': 'chroma',
                    'window_size': 8,
                    'hop_length': 4
                },
                'database': {
                    'operation': 'search',
                    'similarity_threshold': 0.7,
                    'max_results': 10
                }
            }
        }, indent=2),

        'production': json.dumps({
            'global': {
                'verbose': False,
                'debug': False,
                'output_format': 'json',
                'log_level': 'WARNING',
                'max_concurrent_jobs': 8,
                'default_timeout': 600,
                'cache_directory': '/var/cache/chordmaster',
                'database': {
                    'default_path': '/var/lib/chordmaster/vectors',
                    'auto_backup': True
                }
            },
            'tools': {
                'chord_generator': {
                    'key': 'C',
                    'mode': 'major',
                    'length': 16,
                    'complexity': 4,
                    'randomness': 0.3,
                    'tempo': 120,
                    'output_format': 'midi',
                    'use_extensions': True,
                    'enforce_voice_leading': True
                },
                'batch_processor': {
                    'parallel_jobs': 8,
                    'max_batch_size': 200,
                    'output_directory': '/var/output/chordmaster',
                    'continue_on_error': True,
                    'progress_reporting': True,
                    'job_timeout': 1200,
                    'retry_failed': True,
                    'max_retries': 3
                }
            }
        }, indent=2)
    }


def initialize_default_config_directory(config_dir: str = './config') -> None:
    """Initialize a default configuration directory with sample files."""
    config_path = Path(config_dir)
    config_path.mkdir(parents=True, exist_ok=True)

    # Create sample configurations
    create_minimal_config_example(str(config_path / 'minimal.json'))
    create_advanced_config_example(str(config_path / 'advanced.json'))

    # Create tool-specific templates
    create_tool_config_template('chord_generator', str(config_path / 'chord_generator_template.json'))
    create_tool_config_template('vectorizer', str(config_path / 'vectorizer_template.json'))
    create_tool_config_template('database', str(config_path / 'database_template.json'))

    # Create default configuration file expected by CLI
    create_sample_config_file(str(config_path / 'default.json'))
    # Create README with configuration instructions
    readme_content = """# ChordMaster Configuration Directory

This directory contains configuration files for ChordMaster CLI tools.

## Configuration Files

### minimal.json
Basic configuration with minimal settings for quick start.

### advanced.json
Comprehensive configuration with all available options and advanced settings.

### Tool Templates

Use the template files as starting points for configuring specific tools:

- `chord_generator_template.json` - Chord progression generator configuration
- `vectorizer_template.json` - MIDI vectorizer configuration
- `database_template.json` - Vector database configuration

## Configuration Schema

All configuration files must follow the JSON Schema defined in the ChordMaster
configuration system. See the developer documentation for detailed schema
information.

## Global Configuration Options

- `verbose`: Enable verbose output
- `debug`: Enable debug mode with detailed logging
- `output_format`: Default output format (json, yaml, text)
- `log_level`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `max_concurrent_jobs`: Maximum number of parallel jobs
- `default_timeout`: Default timeout for operations in seconds

## Tool-Specific Configuration

Each tool has its own configuration section under the `tools` key. See the
tool-specific documentation for available parameters.
"""

    with open(config_path / 'README.md', 'w', encoding='utf-8') as f:
        f.write(readme_content)