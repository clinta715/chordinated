#!/usr/bin/env python3
"""
ChordMaster Configuration Generator

Generates default configuration files for different use cases and deployment scenarios.
Creates optimized configurations for development, production, testing, and various user types.

Usage:
    python setup/create_config.py --type dev          # Development config
    python setup/create_config.py --type prod         # Production config
    python setup/create_config.py --type minimal      # Minimal config
    python setup/create_config.py --type full         # Full-featured config
    python setup/create_config.py --help             # Show help
"""

import argparse
import json
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional
import traceback
import datetime

class ConfigGenerator:
    """Configuration generator for different scenarios."""

    def __init__(self, output_dir: Optional[str] = None):
        """Initialize the config generator."""
        self.install_dir = Path(os.getcwd())
        self.output_dir = Path(output_dir or self.install_dir / 'config')
        self.output_dir.mkdir(exist_ok=True)

        # Base configuration templates
        self.base_config = self._get_base_config()
        self.config_types = {
            'dev': self._get_development_config,
            'prod': self._get_production_config,
            'minimal': self._get_minimal_config,
            'full': self._get_full_config,
            'testing': self._get_testing_config,
            'demo': self._get_demo_config,
            'research': self._get_research_config,
            'education': self._get_education_config
        }

    def _get_base_config(self) -> Dict[str, Any]:
        """Get base configuration structure."""
        return {
            'system': {
                'name': 'ChordMaster',
                'version': '1.0.0',
                'created_at': datetime.datetime.now().isoformat(),
                'config_type': 'base'
            },
            'paths': {
                'install_dir': str(self.install_dir),
                'config_dir': str(self.output_dir),
                'data_dir': str(self.install_dir / 'data'),
                'logs_dir': str(self.install_dir / 'logs'),
                'output_dir': str(self.install_dir / 'output'),
                'temp_dir': str(self.install_dir / 'temp')
            },
            'features': {
                'core_generation': True,
                'vector_database': True,
                'midi_analysis': True,
                'batch_processing': False,
                'gui_interface': False,
                'cli_tools': True,
                'docker_support': False,
                'plugin_system': False
            }
        }

    def _get_development_config(self) -> Dict[str, Any]:
        """Get development-optimized configuration."""
        config = self.base_config.copy()
        config['system']['config_type'] = 'development'
        config['features'].update({
            'gui_interface': True,
            'batch_processing': True,
            'plugin_system': True,
            'debug_mode': True
        })

        config.update({
            'database': {
                'persist_directory': './data/dev_vectors_db',
                'collection_name': 'chord_progressions_dev',
                'embedding_dimension': 128,
                'similarity_metric': 'cosine',
                'allow_reset': True
            },
            'generation': {
                'default_key': 'C',
                'default_mode': 'major',
                'default_length': 8,
                'default_complexity': 3,
                'default_tempo': 120,
                'use_extensions': True,
                'randomness_factor': 0.3,
                'enable_logging': True,
                'log_level': 'DEBUG'
            },
            'gui': {
                'enabled': True,
                'host': 'localhost',
                'port': 8000,
                'debug': True,
                'reload': True,
                'workers': 1,
                'log_level': 'DEBUG'
            },
            'logging': {
                'level': 'DEBUG',
                'file': './logs/chordmaster_dev.log',
                'console': True,
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                'max_size': 10485760,  # 10MB
                'backup_count': 5
            },
            'development': {
                'hot_reload': True,
                'debug_toolbar': True,
                'profile_performance': True,
                'enable_tests': True,
                'mock_external_services': False
            }
        })

        return config

    def _get_production_config(self) -> Dict[str, Any]:
        """Get production-optimized configuration."""
        config = self.base_config.copy()
        config['system']['config_type'] = 'production'
        config['features'].update({
            'gui_interface': True,
            'batch_processing': True
        })

        config.update({
            'database': {
                'persist_directory': '/opt/chordmaster/data/vectors_db',
                'collection_name': 'chord_progressions_prod',
                'embedding_dimension': 256,
                'similarity_metric': 'cosine',
                'allow_reset': False
            },
            'generation': {
                'default_key': 'C',
                'default_mode': 'major',
                'default_length': 8,
                'default_complexity': 3,
                'default_tempo': 120,
                'use_extensions': True,
                'randomness_factor': 0.2,
                'enable_logging': True,
                'log_level': 'INFO',
                'performance_optimization': True
            },
            'gui': {
                'enabled': True,
                'host': '0.0.0.0',
                'port': 8000,
                'debug': False,
                'reload': False,
                'workers': 4,
                'log_level': 'INFO',
                'enable_caching': True,
                'cache_timeout': 300
            },
            'logging': {
                'level': 'INFO',
                'file': '/var/log/chordmaster/chordmaster.log',
                'console': False,
                'format': '%(asctime)s - %(levelname)s - %(message)s',
                'max_size': 104857600,  # 100MB
                'backup_count': 10
            },
            'production': {
                'enable_monitoring': True,
                'health_check_interval': 60,
                'backup_schedule': 'daily',
                'security': {
                    'enable_auth': False,
                    'rate_limiting': True,
                    'cors_origins': ['*']
                },
                'performance': {
                    'enable_caching': True,
                    'cache_size': 1000,
                    'max_concurrent_users': 100,
                    'database_connection_pool': 10
                }
            }
        })

        return config

    def _get_minimal_config(self) -> Dict[str, Any]:
        """Get minimal configuration for basic usage."""
        config = self.base_config.copy()
        config['system']['config_type'] = 'minimal'

        config.update({
            'database': {
                'persist_directory': './data/minimal_db',
                'collection_name': 'chord_progressions',
                'embedding_dimension': 64,
                'similarity_metric': 'cosine',
                'allow_reset': True
            },
            'generation': {
                'default_key': 'C',
                'default_mode': 'major',
                'default_length': 4,
                'default_complexity': 1,
                'default_tempo': 120,
                'use_extensions': False,
                'randomness_factor': 0.0,
                'enable_logging': False
            },
            'gui': {
                'enabled': False
            },
            'logging': {
                'level': 'WARNING',
                'file': './logs/chordmaster_minimal.log',
                'console': False,
                'format': '%(levelname)s - %(message)s',
                'max_size': 1048576,  # 1MB
                'backup_count': 1
            }
        })

        return config

    def _get_full_config(self) -> Dict[str, Any]:
        """Get full-featured configuration."""
        config = self.base_config.copy()
        config['system']['config_type'] = 'full'
        config['features'].update({
            'gui_interface': True,
            'batch_processing': True,
            'plugin_system': True,
            'docker_support': True
        })

        config.update({
            'database': {
                'persist_directory': './data/full_vectors_db',
                'collection_name': 'chord_progressions_full',
                'embedding_dimension': 256,
                'similarity_metric': 'cosine',
                'allow_reset': True,
                'backup_enabled': True,
                'backup_interval': 3600  # 1 hour
            },
            'generation': {
                'default_key': 'C',
                'default_mode': 'major',
                'default_length': 16,
                'default_complexity': 5,
                'default_tempo': 120,
                'use_extensions': True,
                'randomness_factor': 0.4,
                'enable_logging': True,
                'log_level': 'INFO',
                'advanced_features': True,
                'max_polyphony': 4,
                'enable_modulation': True
            },
            'gui': {
                'enabled': True,
                'host': 'localhost',
                'port': 8000,
                'debug': False,
                'reload': False,
                'workers': 2,
                'log_level': 'INFO',
                'enable_caching': True,
                'cache_timeout': 600,
                'max_upload_size': 52428800,  # 50MB
                'supported_formats': ['mid', 'midi', 'json', 'csv', 'xml']
            },
            'logging': {
                'level': 'INFO',
                'file': './logs/chordmaster_full.log',
                'console': True,
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                'max_size': 52428800,  # 50MB
                'backup_count': 10
            },
            'advanced': {
                'enable_ml_features': True,
                'model_cache_size': 500,
                'analysis_depth': 'comprehensive',
                'real_time_processing': False,
                'collaboration_features': False
            }
        })

        return config

    def _get_testing_config(self) -> Dict[str, Any]:
        """Get testing-optimized configuration."""
        config = self.base_config.copy()
        config['system']['config_type'] = 'testing'
        config['features']['debug_mode'] = True

        config.update({
            'database': {
                'persist_directory': './data/test_db',
                'collection_name': 'chord_progressions_test',
                'embedding_dimension': 64,
                'similarity_metric': 'cosine',
                'allow_reset': True
            },
            'generation': {
                'default_key': 'C',
                'default_mode': 'major',
                'default_length': 4,
                'default_complexity': 1,
                'default_tempo': 120,
                'use_extensions': False,
                'randomness_factor': 0.0,
                'enable_logging': True,
                'log_level': 'DEBUG',
                'seed': 42  # Fixed seed for reproducible tests
            },
            'gui': {
                'enabled': False
            },
            'logging': {
                'level': 'DEBUG',
                'file': './logs/chordmaster_test.log',
                'console': True,
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
                'max_size': 1048576,  # 1MB
                'backup_count': 3
            },
            'testing': {
                'mock_database': True,
                'mock_gui': True,
                'enable_coverage': True,
                'test_data_dir': './data/test',
                'expected_results_dir': './data/expected',
                'tolerance': 0.001
            }
        })

        return config

    def _get_demo_config(self) -> Dict[str, Any]:
        """Get demo configuration for presentations."""
        config = self.base_config.copy()
        config['system']['config_type'] = 'demo'
        config['features'].update({
            'gui_interface': True,
            'batch_processing': True
        })

        config.update({
            'database': {
                'persist_directory': './data/demo_db',
                'collection_name': 'chord_progressions_demo',
                'embedding_dimension': 128,
                'similarity_metric': 'cosine',
                'allow_reset': True
            },
            'generation': {
                'default_key': 'C',
                'default_mode': 'major',
                'default_length': 8,
                'default_complexity': 2,
                'default_tempo': 120,
                'use_extensions': True,
                'randomness_factor': 0.2,
                'enable_logging': True,
                'log_level': 'INFO'
            },
            'gui': {
                'enabled': True,
                'host': 'localhost',
                'port': 8080,
                'debug': False,
                'reload': False,
                'workers': 1,
                'log_level': 'INFO',
                'demo_mode': True,
                'show_watermark': True
            },
            'logging': {
                'level': 'INFO',
                'file': './logs/chordmaster_demo.log',
                'console': True,
                'format': '%(asctime)s - %(levelname)s - %(message)s',
                'max_size': 10485760,  # 10MB
                'backup_count': 2
            },
            'demo': {
                'welcome_message': 'Welcome to ChordMaster Demo!',
                'sample_data_loaded': True,
                'max_demo_time': 3600,  # 1 hour
                'auto_generate_samples': True,
                'show_tips': True
            }
        })

        return config

    def _get_research_config(self) -> Dict[str, Any]:
        """Get research-optimized configuration."""
        config = self.base_config.copy()
        config['system']['config_type'] = 'research'
        config['features'].update({
            'gui_interface': True,
            'batch_processing': True,
            'plugin_system': True
        })

        config.update({
            'database': {
                'persist_directory': './data/research_db',
                'collection_name': 'chord_progressions_research',
                'embedding_dimension': 512,
                'similarity_metric': 'cosine',
                'allow_reset': True,
                'indexing': {
                    'algorithm': 'hnsw',
                    'parameters': {'M': 16, 'efConstruction': 200}
                }
            },
            'generation': {
                'default_key': 'C',
                'default_mode': 'major',
                'default_length': 16,
                'default_complexity': 5,
                'default_tempo': 120,
                'use_extensions': True,
                'randomness_factor': 0.1,
                'enable_logging': True,
                'log_level': 'DEBUG',
                'research_features': True,
                'experimental_algorithms': True
            },
            'gui': {
                'enabled': True,
                'host': 'localhost',
                'port': 8000,
                'debug': True,
                'reload': False,
                'workers': 2,
                'log_level': 'DEBUG',
                'advanced_ui': True
            },
            'logging': {
                'level': 'DEBUG',
                'file': './logs/chordmaster_research.log',
                'console': True,
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
                'max_size': 104857600,  # 100MB
                'backup_count': 20
            },
            'research': {
                'experiment_tracking': True,
                'data_versioning': True,
                'model_comparison': True,
                'statistical_analysis': True,
                'publication_ready': True,
                'citation_format': 'APA'
            }
        })

        return config

    def _get_education_config(self) -> Dict[str, Any]:
        """Get education-optimized configuration."""
        config = self.base_config.copy()
        config['system']['config_type'] = 'education'
        config['features'].update({
            'gui_interface': True,
            'batch_processing': True
        })

        config.update({
            'database': {
                'persist_directory': './data/edu_db',
                'collection_name': 'chord_progressions_edu',
                'embedding_dimension': 128,
                'similarity_metric': 'cosine',
                'allow_reset': True
            },
            'generation': {
                'default_key': 'C',
                'default_mode': 'major',
                'default_length': 8,
                'default_complexity': 2,
                'default_tempo': 120,
                'use_extensions': False,
                'randomness_factor': 0.1,
                'enable_logging': True,
                'log_level': 'INFO',
                'educational_features': True,
                'step_by_step_explanation': True
            },
            'gui': {
                'enabled': True,
                'host': 'localhost',
                'port': 8000,
                'debug': False,
                'reload': False,
                'workers': 1,
                'log_level': 'INFO',
                'educational_mode': True,
                'show_theory_explanations': True
            },
            'logging': {
                'level': 'INFO',
                'file': './logs/chordmaster_edu.log',
                'console': True,
                'format': '%(asctime)s - %(levelname)s - %(message)s',
                'max_size': 52428800,  # 50MB
                'backup_count': 5
            },
            'education': {
                'difficulty_levels': ['beginner', 'intermediate', 'advanced'],
                'curriculum_integration': True,
                'progress_tracking': True,
                'theory_explanations': True,
                'interactive_examples': True,
                'assessment_tools': True,
                'certification_ready': False
            }
        })

        return config

    def generate_config(self, config_type: str) -> Optional[Dict[str, Any]]:
        """Generate configuration for specified type."""
        if config_type not in self.config_types:
            print(f"❌ Unknown configuration type: {config_type}")
            print(f"Available types: {', '.join(self.config_types.keys())}")
            return None

        generator_func = self.config_types[config_type]
        config = generator_func()

        # Add metadata
        config['metadata'] = {
            'generated_by': 'create_config.py',
            'generated_at': datetime.datetime.now().isoformat(),
            'config_type': config_type,
            'version': '1.0.0'
        }

        return config

    def save_config(self, config: Dict[str, Any], filename: Optional[str] = None) -> bool:
        """Save configuration to file."""
        if not filename:
            config_type = config['system']['config_type']
            filename = f"chordmaster_config_{config_type}.json"

        config_file = self.output_dir / filename

        try:
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            print(f"✅ Configuration saved: {config_file}")
            return True
        except Exception as e:
            print(f"❌ Error saving configuration: {e}")
            return False

    def print_config_summary(self, config: Dict[str, Any]):
        """Print configuration summary."""
        system = config['system']
        features = config['features']

        print("\n" + "=" * 70)
        print(f"🎵 ChordMaster Configuration: {system['config_type'].upper()}")
        print("=" * 70)

        print(f"System: {system['name']} v{system['version']}")
        print(f"Generated: {config['metadata']['generated_at']}")

        print("\n📁 Paths:")
        for path_key, path_value in config['paths'].items():
            print(f"   {path_key}: {path_value}")

        print("\n🎛️  Features:")
        for feature, enabled in features.items():
            if enabled:
                print(f"   ✅ {feature}")

        print("\n⚙️  Configuration Details:")
        if 'database' in config:
            db = config['database']
            print(f"   Database: {db.get('collection_name', 'N/A')}")
            print(f"   Vectors: {db.get('embedding_dimension', 'N/A')} dimensions")
            print(f"   Storage: {db.get('persist_directory', 'N/A')}")

        if 'generation' in config:
            gen = config['generation']
            print(f"   Default Key: {gen.get('default_key', 'N/A')}")
            print(f"   Default Mode: {gen.get('default_mode', 'N/A')}")
            print(f"   Complexity: {gen.get('default_complexity', 'N/A')}")
            print(f"   Length: {gen.get('default_length', 'N/A')}")

        if 'gui' in config and config['gui'].get('enabled', False):
            gui = config['gui']
            print(f"   GUI: {gui.get('host', 'N/A')}:{gui.get('port', 'N/A')}")
            print(f"   Debug: {gui.get('debug', 'N/A')}")
            print(f"   Workers: {gui.get('workers', 'N/A')}")

        print("\n" + "=" * 70)

    def generate_all_configs(self) -> bool:
        """Generate all configuration types."""
        print("🔧 Generating all configuration types...")

        success_count = 0
        for config_type in self.config_types.keys():
            try:
                config = self.generate_config(config_type)
                if config:
                    if self.save_config(config):
                        self.print_config_summary(config)
                        success_count += 1
            except Exception as e:
                print(f"⚠️  Error generating {config_type} config: {e}")

        print(f"\n✅ Generated {success_count}/{len(self.config_types)} configurations!")
        return success_count == len(self.config_types)


def main():
    """Main entry point for configuration generation."""
    parser = argparse.ArgumentParser(
        description="ChordMaster Configuration Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Configuration Types:
  dev           Development configuration with debug features
  prod          Production-optimized configuration
  minimal       Minimal configuration for basic usage
  full          Full-featured configuration
  testing       Testing-optimized configuration
  demo          Demo configuration for presentations
  research      Research-optimized configuration
  education     Education-optimized configuration
  all           Generate all configuration types

Examples:
  python setup/create_config.py --type dev          # Development config
  python setup/create_config.py --type prod         # Production config
  python setup/create_config.py --type all          # All configs
  python setup/create_config.py --list              # List all types
        """
    )

    parser.add_argument(
        'config_type',
        nargs='?',
        choices=list(['dev', 'prod', 'minimal', 'full', 'testing', 'demo', 'research', 'education', 'all']) + ['list'],
        default='dev',
        help='Configuration type to generate (default: dev)'
    )

    parser.add_argument(
        '--output-dir',
        help='Output directory for configurations'
    )

    parser.add_argument(
        '--filename',
        help='Custom filename for configuration'
    )

    parser.add_argument(
        '--list',
        action='store_true',
        help='List all available configuration types'
    )

    args = parser.parse_args()

    try:
        # Initialize generator
        generator = ConfigGenerator(args.output_dir)

        if args.list or args.config_type == 'list':
            print("📋 Available Configuration Types:")
            print("-" * 50)
            print("dev           - Development configuration with debug features")
            print("prod          - Production-optimized configuration")
            print("minimal       - Minimal configuration for basic usage")
            print("full          - Full-featured configuration")
            print("testing       - Testing-optimized configuration")
            print("demo          - Demo configuration for presentations")
            print("research      - Research-optimized configuration")
            print("education     - Education-optimized configuration")
            print("all           - Generate all configuration types")
            return 0

        if args.config_type == 'all':
            success = generator.generate_all_configs()
            return 0 if success else 1

        # Generate specific configuration
        config = generator.generate_config(args.config_type)
        if not config:
            return 1

        # Save configuration
        filename = args.filename or f"chordmaster_config_{args.config_type}.json"
        if generator.save_config(config, filename):
            generator.print_config_summary(config)
            print(f"\n✅ Configuration '{args.config_type}' generated successfully!")
            return 0
        else:
            print(f"\n❌ Failed to generate configuration '{args.config_type}'!")
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  Configuration generation cancelled by user.")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())