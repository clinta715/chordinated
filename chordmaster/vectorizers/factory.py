"""
Vectorizer Factory

Factory pattern implementation for creating vectorizer instances based on
configuration and vectorizer type selection.
"""

import logging
from typing import Dict, Any, Optional, Union
from pathlib import Path

from .base import VectorizerInterface
from .qwen_vectorizer import QwenEmbeddingVectorizer, QwenVectorizerConfig
from .midi_vectorizer import CompositeVectorizer, VectorizationConfig

logger = logging.getLogger(__name__)


class VectorizerFactory:
    """
    Factory for creating vectorizer instances.

    Supports multiple vectorizer types and handles configuration-based
    initialization with proper error handling and validation.
    """

    # Registry of supported vectorizers
    _vectorizers = {
        'qwen': QwenEmbeddingVectorizer,
        'composite': CompositeVectorizer,
        'traditional': CompositeVectorizer,  # Alias for composite
    }

    @classmethod
    def create_vectorizer(cls, vectorizer_type: str = 'qwen',
                         config: Optional[Dict[str, Any]] = None) -> Union[QwenEmbeddingVectorizer, CompositeVectorizer]:
        """
        Create a vectorizer instance based on type.

        Args:
            vectorizer_type: Type of vectorizer ('qwen', 'composite', 'traditional')
            config: Configuration dictionary

        Returns:
            VectorizerInterface instance

        Raises:
            ValueError: If vectorizer type is not supported
            ConfigurationError: If configuration is invalid
        """
        if vectorizer_type not in cls._vectorizers:
            available = ', '.join(cls._vectorizers.keys())
            raise ValueError(f"Unsupported vectorizer type '{vectorizer_type}'. Available: {available}")

        vectorizer_class = cls._vectorizers[vectorizer_type]

        # Validate and prepare configuration
        if config is None:
            config = {}

        try:
            if vectorizer_type == 'qwen':
                return cls._create_qwen_vectorizer(config)
            elif vectorizer_type in ['composite', 'traditional']:
                return cls._create_composite_vectorizer(config)
            else:
                raise NotImplementedError(f"Vectorizer type '{vectorizer_type}' implementation is pending")

        except Exception as e:
            logger.error(f"Failed to create vectorizer '{vectorizer_type}': {e}")
            raise

    @classmethod
    def _create_qwen_vectorizer(cls, config: Dict[str, Any]) -> QwenEmbeddingVectorizer:
        """
        Create a Qwen embedding vectorizer instance.

        Args:
            config: Qwen vectorizer configuration dictionary

        Returns:
            QwenEmbeddingVectorizer instance
        """
        # Extract Qwen-specific configuration
        qwen_config = config.get('qwen_config', {})

        # Set defaults
        qwen_defaults = {
            'base_url': 'http://127.0.0.1:11434/v1',
            'model': 'Qwen/Qwen3-Embedding-0.6B',
            'api_key': None,
            'timeout': 60.0,
            'max_retries': 5,
            'batch_size': 10,
            'rate_limit_per_minute': 30,
            'max_sequence_length': 512,
            'include_chord_names': True,
            'include_chord_qualities': True,
            'include_key_info': True,
            'include_tempo_info': True,
            'include_rhythm_info': True,
            'include_metadata': True,
            'normalize_vectors': True,
            'embedding_dim': 1024,
            'retry_on_failure': True,
            'max_retry_delay': 10.0,
            'exponential_backoff': True
        }

        # Merge with provided config
        for key, default_value in qwen_defaults.items():
            if key not in qwen_config:
                qwen_config[key] = default_value

        # Validate required fields
        required_fields = ['base_url', 'model', 'embedding_dim']
        for field in required_fields:
            if field not in qwen_config:
                raise ValueError(f"Required field '{field}' missing from Qwen configuration")

        # Create QwenVectorizerConfig object
        qwen_config_obj = QwenVectorizerConfig(**qwen_config)

        # Create and return the vectorizer
        return QwenEmbeddingVectorizer(config=qwen_config_obj)

    @classmethod
    def _create_composite_vectorizer(cls, config: Dict[str, Any]) -> CompositeVectorizer:
        """
        Create a traditional composite vectorizer instance.

        Args:
            config: Composite vectorizer configuration dictionary

        Returns:
            CompositeVectorizer instance
        """
        # Extract vectorization configuration
        vec_config = config.get('vectorization_config', {})

        # Set defaults
        vec_defaults = {
            'chord_embedding_dim': 32,
            'max_sequence_length': 32,
            'chroma_bins': 12,
            'temporal_features': ['duration', 'tempo', 'rhythm'],
            'aggregation_method': 'concat',
            'normalize_vectors': True
        }

        # Merge with provided config
        for key, default_value in vec_defaults.items():
            if key not in vec_config:
                vec_config[key] = default_value

        # Create VectorizationConfig object
        vec_config_obj = VectorizationConfig(**vec_config)

        # Create and return the vectorizer
        return CompositeVectorizer(vec_config_obj)

    @classmethod
    def get_supported_vectorizers(cls) -> Dict[str, type]:
        """
        Get dictionary of supported vectorizers.

        Returns:
            Dictionary mapping vectorizer names to their classes
        """
        return cls._vectorizers.copy()

    @classmethod
    def is_vectorizer_available(cls, vectorizer_type: str) -> bool:
        """
        Check if a vectorizer type is available.

        Args:
            vectorizer_type: Vectorizer type name

        Returns:
            True if vectorizer type is supported
        """
        return vectorizer_type in cls._vectorizers

    @classmethod
    def register_vectorizer(cls, vectorizer_type: str, vectorizer_class: type):
        """
        Register a new vectorizer type.

        Args:
            vectorizer_type: Vectorizer type name
            vectorizer_class: Vectorizer class (must inherit from VectorizerInterface)
        """
        if not issubclass(vectorizer_class, VectorizerInterface):
            raise TypeError(f"Vectorizer class must inherit from VectorizerInterface")

        cls._vectorizers[vectorizer_type] = vectorizer_class
        logger.info(f"Registered vectorizer type: {vectorizer_type}")

    @classmethod
    def create_from_config_file(cls, config_path: Union[str, Path],
                               vectorizer_type: Optional[str] = None) -> Union[QwenEmbeddingVectorizer, CompositeVectorizer]:
        """
        Create vectorizer from configuration file.

        Args:
            config_path: Path to configuration file
            vectorizer_type: Override vectorizer type from config (optional)

        Returns:
            VectorizerInterface instance
        """
        config_path = Path(config_path)

        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        try:
            import json
            with open(config_path, 'r') as f:
                config = json.load(f)

            # Extract vectorizer type from config if not overridden
            vtype: str = vectorizer_type or config.get('vectorizer_type', 'qwen')
            if not isinstance(vtype, str) or not vtype:
                vtype = 'qwen'

            # Get vectorizer configuration
            vec_config = config.get('vectorizer_config', {})

            return cls.create_vectorizer(vtype, vec_config)

        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in configuration file: {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to create vectorizer from config: {e}")

    @classmethod
    def create_default_config(cls, vectorizer_type: str = 'qwen') -> Dict[str, Any]:
        """
        Create a default configuration for a vectorizer type.

        Args:
            vectorizer_type: Vectorizer type name

        Returns:
            Default configuration dictionary
        """
        if vectorizer_type == 'qwen':
            return {
                'vectorizer_type': 'qwen',
                'vectorizer_config': {
                    'qwen_config': {
                        'base_url': 'http://127.0.0.1:11434/v1',
                        'model': 'Qwen/Qwen3-Embedding-0.6B',
                        'api_key': None,
                        'timeout': 60.0,
                        'max_retries': 5,
                        'batch_size': 10,
                        'rate_limit_per_minute': 30,
                        'max_sequence_length': 512,
                        'include_chord_names': True,
                        'include_chord_qualities': True,
                        'include_key_info': True,
                        'include_tempo_info': True,
                        'include_rhythm_info': True,
                        'include_metadata': True,
                        'normalize_vectors': True,
                        'embedding_dim': 1024,
                        'retry_on_failure': True,
                        'max_retry_delay': 10.0,
                        'exponential_backoff': True
                    }
                }
            }
        elif vectorizer_type in ['composite', 'traditional']:
            return {
                'vectorizer_type': 'composite',
                'vectorizer_config': {
                    'vectorization_config': {
                        'chord_embedding_dim': 32,
                        'max_sequence_length': 32,
                        'chroma_bins': 12,
                        'temporal_features': ['duration', 'tempo', 'rhythm'],
                        'aggregation_method': 'concat',
                        'normalize_vectors': True
                    }
                }
            }
        else:
            return {
                'vectorizer_type': vectorizer_type,
                'vectorizer_config': {}
            }

    @classmethod
    def validate_config(cls, vectorizer_type: str, config: Dict[str, Any]) -> list:
        """
        Validate configuration for a vectorizer type.

        Args:
            vectorizer_type: Vectorizer type name
            config: Configuration dictionary

        Returns:
            List of validation error messages (empty if valid)
        """
        errors = []

        if vectorizer_type not in cls._vectorizers:
            errors.append(f"Unsupported vectorizer type: {vectorizer_type}")
            return errors

        if vectorizer_type == 'qwen':
            errors.extend(cls._validate_qwen_config(config.get('qwen_config', {})))
        elif vectorizer_type in ['composite', 'traditional']:
            errors.extend(cls._validate_composite_config(config.get('vectorization_config', {})))

        return errors

    @classmethod
    def _validate_qwen_config(cls, config: Dict[str, Any]) -> list:
        """
        Validate Qwen-specific configuration.

        Args:
            config: Qwen configuration dictionary

        Returns:
            List of validation error messages
        """
        errors = []

        # Required fields
        required_fields = ['base_url', 'model', 'embedding_dim']
        for field in required_fields:
            if field not in config:
                errors.append(f"Missing required field: {field}")

        # Validate URL format
        if 'base_url' in config:
            url = config['base_url']
            if not isinstance(url, str) or not (url.startswith('http://') or url.startswith('https://')):
                errors.append("base_url must be a valid HTTP/HTTPS URL")

        # Validate model
        if 'model' in config:
            model = config['model']
            if not isinstance(model, str) or not model.strip():
                errors.append("model must be a non-empty string")

        # Validate numeric fields
        numeric_fields = {
            'timeout': (1.0, 300.0),
            'max_retries': (0, 10),
            'batch_size': (1, 100),
            'rate_limit_per_minute': (1, 300),
            'max_sequence_length': (64, 2048),
            'embedding_dim': (256, 4096),
            'max_retry_delay': (0.1, 60.0)
        }

        for field, (min_val, max_val) in numeric_fields.items():
            if field in config:
                value = config[field]
                if not isinstance(value, (int, float)) or not (min_val <= value <= max_val):
                    errors.append(f"{field} must be between {min_val} and {max_val}")

        return errors

    @classmethod
    def _validate_composite_config(cls, config: Dict[str, Any]) -> list:
        """
        Validate composite vectorizer configuration.

        Args:
            config: Composite vectorizer configuration dictionary

        Returns:
            List of validation error messages
        """
        errors = []

        # Validate numeric fields
        numeric_fields = {
            'chord_embedding_dim': (8, 256),
            'max_sequence_length': (4, 128),
            'chroma_bins': (12, 12)  # Must be 12 for chroma
        }

        for field, (min_val, max_val) in numeric_fields.items():
            if field in config:
                value = config[field]
                if not isinstance(value, int) or not (min_val <= value <= max_val):
                    errors.append(f"{field} must be between {min_val} and {max_val}")

        # Validate aggregation method
        if 'aggregation_method' in config:
            method = config['aggregation_method']
            if method not in ['concat', 'mean', 'max']:
                errors.append("aggregation_method must be one of: 'concat', 'mean', 'max'")

        # Validate temporal features
        if 'temporal_features' in config:
            features = config['temporal_features']
            if not isinstance(features, list):
                errors.append("temporal_features must be a list")
            else:
                valid_features = ['duration', 'tempo', 'rhythm']
                for feature in features:
                    if feature not in valid_features:
                        errors.append(f"Invalid temporal feature: {feature}")

        return errors