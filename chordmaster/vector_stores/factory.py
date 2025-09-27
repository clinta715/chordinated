"""
Vector Store Factory

Factory pattern implementation for creating vector store instances based on
configuration and provider selection.
"""

import logging
from typing import Dict, Any, Optional, Union, List
from pathlib import Path

from .base import VectorDatabaseInterface
from .chromadb_client import ChromaDBVectorDatabase, ChromaDBConfig
from .qdrant_client import QdrantVectorDatabase, QdrantConfig

logger = logging.getLogger(__name__)


class VectorStoreFactory:
    """
    Factory for creating vector store instances.

    Supports multiple database providers and handles configuration-based
    initialization with proper error handling and validation.
    """

    # Registry of supported providers
    _providers = {
        'qdrant': QdrantVectorDatabase,
        'chromadb': ChromaDBVectorDatabase,
        'hybrid': None,    # TODO: Implement hybrid provider
    }

    @classmethod
    def create_vector_store(cls, provider: str = 'chromadb',
                            config: Optional[Dict[str, Any]] = None,
                            collection_name: str = 'default') -> VectorDatabaseInterface:
        """
        Create a vector store instance based on provider.

        Args:
            provider: Database provider ('qdrant', 'chromadb', 'hybrid')
            config: Configuration dictionary
            collection_name: Name of the collection to use

        Returns:
            VectorDatabaseInterface instance

        Raises:
            ValueError: If provider is not supported
            ConnectionError: If unable to connect to database
            ConfigurationError: If configuration is invalid
        """
        if provider not in cls._providers:
            available = ', '.join(cls._providers.keys())
            raise ValueError(f"Unsupported provider '{provider}'. Available: {available}")

        provider_class = cls._providers[provider]
        if provider_class is None:
            raise NotImplementedError(f"Provider '{provider}' is not yet implemented")

        # Validate configuration
        if config is None:
            config = {}

        try:
            if provider == 'chromadb':
                return cls._create_chromadb_store(config, collection_name)
            elif provider == 'qdrant':
                return cls._create_qdrant_store(config, collection_name)
            else:
                raise NotImplementedError(f"Provider '{provider}' implementation is pending")

        except Exception as e:
            logger.error(f"Failed to create vector store for provider '{provider}': {e}")
            raise

    @classmethod
    def _create_chromadb_store(cls, config: Dict[str, Any],
                              collection_name: str) -> ChromaDBVectorDatabase:
        """
        Create a ChromaDB vector store instance.

        Args:
            config: ChromaDB configuration dictionary
            collection_name: Name of the collection

        Returns:
            ChromaDBVectorDatabase instance
        """
        # Extract ChromaDB-specific configuration
        chromadb_config = config.get('chromadb_config', {})

        # Set defaults
        chromadb_defaults = {
            'persist_directory': './chroma_db',
            'collection_name': 'midi_vectors',
            'batch_size': 100
        }

        # Merge with provided config
        for key, default_value in chromadb_defaults.items():
            if key not in chromadb_config:
                chromadb_config[key] = default_value

        # Validate required fields
        required_fields = ['persist_directory', 'collection_name']
        for field in required_fields:
            if field not in chromadb_config:
                raise ValueError(f"Required field '{field}' missing from ChromaDB configuration")

        # Create ChromaDBConfig object
        chromadb_config_obj = ChromaDBConfig(**chromadb_config)

        # Create and return the vector store
        return ChromaDBVectorDatabase(chromadb_config_obj, collection_name)

    @classmethod
    def _create_qdrant_store(cls, config: Dict[str, Any],
                            collection_name: str) -> QdrantVectorDatabase:
        """
        Create a Qdrant vector store instance.

        Args:
            config: Qdrant configuration dictionary
            collection_name: Name of the collection

        Returns:
            QdrantVectorDatabase instance
        """
        # Extract Qdrant-specific configuration
        qdrant_config = config.get('qdrant_config', {})

        # Set defaults
        qdrant_defaults = {
            'url': 'http://127.0.0.1:6333',
            'collection_name': 'chordmaster_midi_vectors',
            'vector_size': 1024,
            'batch_size': 100,
            'max_retries': 3,
            'timeout': 30,
            'hnsw_m': 32,
            'hnsw_ef_construct': 400,
            'hnsw_ef': 128,
            'max_segment_size': 100000,
            'default_segment_number': 5
        }

        # Merge with provided config
        for key, default_value in qdrant_defaults.items():
            if key not in qdrant_config:
                qdrant_config[key] = default_value

        # Validate required fields
        required_fields = ['url', 'collection_name', 'vector_size']
        for field in required_fields:
            if field not in qdrant_config:
                raise ValueError(f"Required field '{field}' missing from Qdrant configuration")

        # Create QdrantConfig object
        qdrant_config_obj = QdrantConfig(**qdrant_config)

        # Create and return the vector store
        return QdrantVectorDatabase(qdrant_config_obj, collection_name)

    @classmethod
    def get_supported_providers(cls) -> Dict[str, Optional[type]]:
        """
        Get dictionary of supported providers.

        Returns:
            Dictionary mapping provider names to their classes (or None if not implemented)
        """
        return cls._providers.copy()

    @classmethod
    def is_provider_available(cls, provider: str) -> bool:
        """
        Check if a provider is available and implemented.

        Args:
            provider: Provider name

        Returns:
            True if provider is supported and implemented
        """
        return provider in cls._providers and cls._providers[provider] is not None

    @classmethod
    def register_provider(cls, provider: str, provider_class: type):
        """
        Register a new provider.

        Args:
            provider: Provider name
            provider_class: Provider class (must inherit from VectorDatabaseInterface)
        """
        if not issubclass(provider_class, VectorDatabaseInterface):
            raise TypeError(f"Provider class must inherit from VectorDatabaseInterface")

        cls._providers[provider] = provider_class
        logger.info(f"Registered vector store provider: {provider}")

    @classmethod
    def create_from_config_file(cls, config_path: Union[str, Path],
                                provider: Optional[str] = None) -> VectorDatabaseInterface:
        """
        Create vector store from configuration file.

        Args:
            config_path: Path to configuration file
            provider: Override provider from config (optional)

        Returns:
            VectorDatabaseInterface instance
        """
        config_path = Path(config_path)

        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        try:
            import json
            with open(config_path, 'r') as f:
                config = json.load(f)

            # Extract provider from config if not overridden
            provider_name: str = provider or config.get('database_provider', 'chromadb')

            # Get database configuration
            db_config = config.get('database_config', {})

            return cls.create_vector_store(provider_name, db_config)

        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in configuration file: {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to create vector store from config: {e}")

    @classmethod
    def create_default_config(cls, provider: str = 'chromadb') -> Dict[str, Any]:
        """
        Create a default configuration for a provider.

        Args:
            provider: Provider name

        Returns:
            Default configuration dictionary
        """
        if provider == 'chromadb':
            return {
                'database_provider': 'chromadb',
                'database_config': {
                    'chromadb_config': {
                        'persist_directory': './chroma_db',
                        'collection_name': 'midi_vectors',
                        'batch_size': 100
                    }
                }
            }
        elif provider == 'qdrant':
            return {
                'database_provider': 'qdrant',
                'database_config': {
                    'qdrant_config': {
                        'url': 'http://127.0.0.1:6333',
                        'collection_name': 'chordmaster_midi_vectors',
                        'vector_size': 1024,
                        'batch_size': 100,
                        'max_retries': 3,
                        'timeout': 30,
                        'hnsw_m': 32,
                        'hnsw_ef_construct': 400,
                        'hnsw_ef': 128,
                        'max_segment_size': 100000,
                        'default_segment_number': 5
                    }
                }
            }
        else:
            return {
                'database_provider': provider,
                'database_config': {}
            }

    @classmethod
    def validate_config(cls, provider: str, config: Dict[str, Any]) -> List[str]:
        """
        Validate configuration for a provider.

        Args:
            provider: Provider name
            config: Configuration dictionary

        Returns:
            List of validation error messages (empty if valid)
        """
        errors = []

        if provider not in cls._providers:
            errors.append(f"Unsupported provider: {provider}")
            return errors

        if provider == 'chromadb':
            errors.extend(cls._validate_chromadb_config(config.get('chromadb_config', {})))
        elif provider == 'qdrant':
            errors.extend(cls._validate_qdrant_config(config.get('qdrant_config', {})))

        return errors

    @classmethod
    def _validate_chromadb_config(cls, config: Dict[str, Any]) -> List[str]:
        """
        Validate ChromaDB-specific configuration.

        Args:
            config: ChromaDB configuration dictionary

        Returns:
            List of validation error messages
        """
        errors = []

        # Required fields
        required_fields = ['persist_directory', 'collection_name']
        for field in required_fields:
            if field not in config:
                errors.append(f"Missing required field: {field}")

        # Validate directory path
        if 'persist_directory' in config:
            path = config['persist_directory']
            if not isinstance(path, str):
                errors.append("persist_directory must be a string")

        # Validate batch size
        if 'batch_size' in config:
            batch_size = config['batch_size']
            if not isinstance(batch_size, int) or batch_size <= 0:
                errors.append("batch_size must be a positive integer")

        return errors

    @classmethod
    def _validate_qdrant_config(cls, config: Dict[str, Any]) -> List[str]:
        """
        Validate Qdrant-specific configuration.

        Args:
            config: Qdrant configuration dictionary

        Returns:
            List of validation error messages
        """
        errors = []

        # Required fields
        required_fields = ['url', 'collection_name', 'vector_size']
        for field in required_fields:
            if field not in config:
                errors.append(f"Missing required field: {field}")

        # Validate URL format
        if 'url' in config:
            url = config['url']
            if not isinstance(url, str) or not (url.startswith('http://') or url.startswith('https://')):
                errors.append("URL must be a valid HTTP/HTTPS URL")

        # Validate numeric fields
        numeric_fields = {
            'vector_size': (1, 10000),
            'batch_size': (1, 1000),
            'max_retries': (0, 10),
            'timeout': (1, 300),
            'hnsw_m': (2, 100),
            'hnsw_ef_construct': (8, 1000),
            'hnsw_ef': (8, 1000),
            'max_segment_size': (1000, 1000000),
            'default_segment_number': (1, 20)
        }

        for field, (min_val, max_val) in numeric_fields.items():
            if field in config:
                value = config[field]
                if not isinstance(value, (int, float)) or not (min_val <= value <= max_val):
                    errors.append(f"{field} must be between {min_val} and {max_val}")

        return errors