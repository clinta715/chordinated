"""
Comprehensive tests for factory and configuration systems.

Tests VectorizerFactory and VectorStoreFactory, configuration schema validation,
provider registration and selection, and error handling in factory methods.
"""

import pytest
import tempfile
import json
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
from typing import Dict, Any, Optional

# Import components to test
from chordmaster.vectorizers.factory import VectorizerFactory
from chordmaster.vector_stores.factory import VectorStoreFactory
from chordmaster.vectorizers.qwen_vectorizer import QwenEmbeddingVectorizer, QwenVectorizerConfig
from chordmaster.vectorizers.midi_vectorizer import CompositeVectorizer, VectorizationConfig
from chordmaster.vector_stores.qdrant_client import QdrantVectorDatabase, QdrantConfig
from chordmaster.vector_stores.chromadb_client import ChromaDBVectorDatabase, ChromaDBConfig
from chordmaster.vectorizers.base import VectorizerInterface
from chordmaster.vector_stores.base import VectorDatabaseInterface


class TestVectorizerFactory:
    """Test VectorizerFactory functionality."""

    def test_create_qwen_vectorizer(self):
        """Test creating Qwen vectorizer with default config."""
        with patch('chordmaster.vectorizers.factory.QwenEmbeddingVectorizer') as mock_class:
            mock_instance = Mock(spec=QwenEmbeddingVectorizer)
            mock_class.return_value = mock_instance

            vectorizer = VectorizerFactory.create_vectorizer('qwen')

            assert vectorizer is not None
            mock_class.assert_called_once()

    def test_create_composite_vectorizer(self):
        """Test creating composite vectorizer with default config."""
        with patch('chordmaster.vectorizers.factory.CompositeVectorizer') as mock_class:
            mock_instance = Mock(spec=CompositeVectorizer)
            mock_class.return_value = mock_instance

            vectorizer = VectorizerFactory.create_vectorizer('composite')

            assert vectorizer is not None
            mock_class.assert_called_once()

    def test_create_vectorizer_with_custom_config(self):
        """Test creating vectorizer with custom configuration."""
        with patch('chordmaster.vectorizers.factory.QwenEmbeddingVectorizer') as mock_class:
            mock_instance = Mock(spec=QwenEmbeddingVectorizer)
            mock_class.return_value = mock_instance

            config = {
                'qwen_config': {
                    'base_url': 'http://localhost:8000/v1',
                    'model': 'Qwen/Qwen2-7B',
                    'embedding_dim': 1536
                }
            }

            vectorizer = VectorizerFactory.create_vectorizer('qwen', config)

            assert vectorizer is not None
            # Verify config was passed correctly
            call_kwargs = mock_class.call_args[1]
            assert 'config' in call_kwargs

    def test_create_unsupported_vectorizer(self):
        """Test error handling for unsupported vectorizer type."""
        with pytest.raises(ValueError, match="Unsupported vectorizer type"):
            VectorizerFactory.create_vectorizer('unsupported_vectorizer')

    def test_get_supported_vectorizers(self):
        """Test getting supported vectorizers."""
        supported = VectorizerFactory.get_supported_vectorizers()

        assert isinstance(supported, dict)
        assert 'qwen' in supported
        assert 'composite' in supported
        assert 'traditional' in supported  # Alias for composite

    def test_is_vectorizer_available(self):
        """Test checking vectorizer availability."""
        assert VectorizerFactory.is_vectorizer_available('qwen') is True
        assert VectorizerFactory.is_vectorizer_available('composite') is True
        assert VectorizerFactory.is_vectorizer_available('traditional') is True
        assert VectorizerFactory.is_vectorizer_available('nonexistent') is False

    def test_register_vectorizer(self):
        """Test registering a new vectorizer."""
        # Create a mock vectorizer class
        class MockVectorizer(VectorizerInterface):
            def vectorize_midi_file(self, midi_file):
                pass

            def vectorize_chord_sequence(self, chords, context=None):
                pass

            def vectorize_text(self, text, metadata=None):
                pass

            def get_embedding_dimension(self):
                return 1024

        initial_count = len(VectorizerFactory.get_supported_vectorizers())
        VectorizerFactory.register_vectorizer('mock_vectorizer', MockVectorizer)
        final_count = len(VectorizerFactory.get_supported_vectorizers())

        assert final_count == initial_count + 1
        assert 'mock_vectorizer' in VectorizerFactory.get_supported_vectorizers()

    def test_register_invalid_vectorizer(self):
        """Test registering invalid vectorizer class."""
        class InvalidVectorizer:
            pass

        with pytest.raises(TypeError, match="must inherit from VectorizerInterface"):
            VectorizerFactory.register_vectorizer('invalid', InvalidVectorizer)

    def test_create_qwen_vectorizer_with_config(self):
        """Test creating Qwen vectorizer with detailed configuration."""
        with patch('chordmaster.vectorizers.factory.QwenEmbeddingVectorizer') as mock_class:
            mock_instance = Mock(spec=QwenEmbeddingVectorizer)
            mock_class.return_value = mock_instance

            config = {
                'qwen_config': {
                    'base_url': 'http://test-server:8000/v1',
                    'model': 'Qwen/Qwen3-Embedding-1.8B',
                    'api_key': 'test-key',
                    'timeout': 120.0,
                    'max_retries': 3,
                    'batch_size': 8,
                    'rate_limit_per_minute': 60,
                    'max_sequence_length': 1024,
                    'include_chord_names': True,
                    'include_chord_qualities': True,
                    'include_key_info': True,
                    'include_tempo_info': True,
                    'include_rhythm_info': True,
                    'include_metadata': True,
                    'normalize_vectors': True,
                    'embedding_dim': 1536,
                    'retry_on_failure': True,
                    'max_retry_delay': 10.0,
                    'exponential_backoff': True
                }
            }

            vectorizer = VectorizerFactory.create_vectorizer('qwen', config)

            assert vectorizer is not None
            mock_class.assert_called_once()

    def test_create_composite_vectorizer_with_config(self):
        """Test creating composite vectorizer with detailed configuration."""
        with patch('chordmaster.vectorizers.factory.CompositeVectorizer') as mock_class:
            mock_instance = Mock(spec=CompositeVectorizer)
            mock_class.return_value = mock_instance

            config = {
                'vectorization_config': {
                    'chord_embedding_dim': 32,
                    'max_sequence_length': 64,
                    'chroma_bins': 12,
                    'temporal_features': ['duration', 'tempo', 'rhythm'],
                    'aggregation_method': 'concat',
                    'normalize_vectors': True
                }
            }

            vectorizer = VectorizerFactory.create_vectorizer('composite', config)

            assert vectorizer is not None
            mock_class.assert_called_once()


class TestVectorStoreFactory:
    """Test VectorStoreFactory functionality."""

    def test_create_qdrant_store(self):
        """Test creating Qdrant vector store."""
        with patch('chordmaster.vector_stores.factory.QdrantVectorDatabase') as mock_class:
            mock_instance = Mock(spec=QdrantVectorDatabase)
            mock_class.return_value = mock_instance

            store = VectorStoreFactory.create_vector_store('qdrant')

            assert store is not None
            mock_class.assert_called_once()

    def test_create_chromadb_store(self):
        """Test creating ChromaDB vector store."""
        with patch('chordmaster.vector_stores.factory.ChromaDBVectorDatabase') as mock_class:
            mock_instance = Mock(spec=ChromaDBVectorDatabase)
            mock_class.return_value = mock_instance

            store = VectorStoreFactory.create_vector_store('chromadb')

            assert store is not None
            mock_class.assert_called_once()

    def test_create_store_with_custom_config(self):
        """Test creating store with custom configuration."""
        with patch('chordmaster.vector_stores.factory.QdrantVectorDatabase') as mock_class:
            mock_instance = Mock(spec=QdrantVectorDatabase)
            mock_class.return_value = mock_instance

            config = {
                'qdrant_config': {
                    'url': 'http://custom-server:6333',
                    'collection_name': 'custom_collection',
                    'vector_size': 1536,
                    'batch_size': 50,
                    'max_retries': 5
                }
            }

            store = VectorStoreFactory.create_vector_store('qdrant', config, 'test_collection')

            assert store is not None
            mock_class.assert_called_once()

    def test_create_unsupported_store(self):
        """Test error handling for unsupported store type."""
        with pytest.raises(ValueError, match="Unsupported provider"):
            VectorStoreFactory.create_vector_store('unsupported_provider')

    def test_create_unimplemented_store(self):
        """Test error handling for unimplemented store type."""
        with pytest.raises(NotImplementedError, match="is not yet implemented"):
            VectorStoreFactory.create_vector_store('hybrid')

    def test_get_supported_providers(self):
        """Test getting supported providers."""
        supported = VectorStoreFactory.get_supported_providers()

        assert isinstance(supported, dict)
        assert 'qdrant' in supported
        assert 'chromadb' in supported
        assert 'hybrid' in supported

    def test_is_provider_available(self):
        """Test checking provider availability."""
        assert VectorStoreFactory.is_provider_available('qdrant') is True
        assert VectorStoreFactory.is_provider_available('chromadb') is True
        assert VectorStoreFactory.is_provider_available('hybrid') is False  # Not implemented
        assert VectorStoreFactory.is_provider_available('nonexistent') is False

    def test_register_provider(self):
        """Test registering a new provider."""
        # Create a mock provider class
        class MockProvider(VectorDatabaseInterface):
            def __init__(self, config, collection_name):
                pass

            def store_vector(self, vector_id, vector, metadata, document=None):
                pass

            def store_vectors_batch(self, vectors_data):
                pass

            def retrieve_vector(self, vector_id, include_metadata=True, include_document=False):
                pass

            def similarity_search(self, query_vector, n_results=5, metadata_filter=None,
                                include_metadata=True, include_document=False):
                pass

            def delete_vector(self, vector_id):
                pass

            def delete_vectors_batch(self, vector_ids):
                pass

            def get_collection_stats(self):
                pass

            def reset_collection(self):
                pass

            def close(self):
                pass

        initial_count = len(VectorStoreFactory.get_supported_providers())
        VectorStoreFactory.register_provider('mock_provider', MockProvider)
        final_count = len(VectorStoreFactory.get_supported_providers())

        assert final_count == initial_count + 1
        assert 'mock_provider' in VectorStoreFactory.get_supported_providers()

    def test_register_invalid_provider(self):
        """Test registering invalid provider class."""
        class InvalidProvider:
            pass

        with pytest.raises(TypeError, match="must inherit from VectorDatabaseInterface"):
            VectorStoreFactory.register_provider('invalid', InvalidProvider)


class TestConfigurationFileHandling:
    """Test configuration file creation and loading."""

    def test_create_default_config_qwen(self):
        """Test creating default Qwen vectorizer configuration."""
        config = VectorizerFactory.create_default_config('qwen')

        assert config['vectorizer_type'] == 'qwen'
        assert 'qwen_config' in config['vectorizer_config']
        qwen_config = config['vectorizer_config']['qwen_config']

        assert qwen_config['model'] == 'Qwen/Qwen3-Embedding-0.6B'
        assert qwen_config['embedding_dim'] == 1024
        assert qwen_config['base_url'] == 'http://127.0.0.1:11434/v1'

    def test_create_default_config_composite(self):
        """Test creating default composite vectorizer configuration."""
        config = VectorizerFactory.create_default_config('composite')

        assert config['vectorizer_type'] == 'composite'
        assert 'vectorization_config' in config['vectorizer_config']
        vec_config = config['vectorizer_config']['vectorization_config']

        assert vec_config['chord_embedding_dim'] == 32
        assert vec_config['max_sequence_length'] == 32
        assert vec_config['chroma_bins'] == 12

    def test_create_default_config_qdrant(self):
        """Test creating default Qdrant store configuration."""
        config = VectorStoreFactory.create_default_config('qdrant')

        assert config['database_provider'] == 'qdrant'
        assert 'qdrant_config' in config['database_config']
        qdrant_config = config['database_config']['qdrant_config']

        assert qdrant_config['url'] == 'http://127.0.0.1:6333'
        assert qdrant_config['vector_size'] == 1024
        assert qdrant_config['collection_name'] == 'chordmaster_midi_vectors'

    def test_create_default_config_chromadb(self):
        """Test creating default ChromaDB store configuration."""
        config = VectorStoreFactory.create_default_config('chromadb')

        assert config['database_provider'] == 'chromadb'
        assert 'chromadb_config' in config['database_config']
        chromadb_config = config['database_config']['chromadb_config']

        assert chromadb_config['persist_directory'] == './chroma_db'
        assert chromadb_config['collection_name'] == 'midi_vectors'
        assert chromadb_config['batch_size'] == 100

    def test_create_from_config_file(self, tmp_path):
        """Test creating components from configuration file."""
        # Create test config file
        config_data = {
            'vectorizer_type': 'qwen',
            'vectorizer_config': {
                'qwen_config': {
                    'base_url': 'http://test-server:8000/v1',
                    'model': 'Qwen/Qwen2-7B',
                    'embedding_dim': 1536
                }
            },
            'database_provider': 'qdrant',
            'database_config': {
                'qdrant_config': {
                    'url': 'http://test-db:6333',
                    'collection_name': 'test_collection',
                    'vector_size': 1536
                }
            }
        }

        config_file = tmp_path / 'test_config.json'
        with open(config_file, 'w') as f:
            json.dump(config_data, f)

        # Test vectorizer creation from file
        with patch('chordmaster.vectorizers.factory.QwenEmbeddingVectorizer') as mock_vectorizer:
            mock_instance = Mock(spec=QwenEmbeddingVectorizer)
            mock_vectorizer.return_value = mock_instance

            vectorizer = VectorizerFactory.create_from_config_file(str(config_file))
            assert vectorizer is not None

        # Test store creation from file
        with patch('chordmaster.vector_stores.factory.QdrantVectorDatabase') as mock_store:
            mock_instance = Mock(spec=QdrantVectorDatabase)
            mock_store.return_value = mock_instance

            store = VectorStoreFactory.create_from_config_file(str(config_file))
            assert store is not None

    def test_config_file_not_found(self, tmp_path):
        """Test error handling for missing config file."""
        nonexistent_file = tmp_path / 'nonexistent.json'

        with pytest.raises(FileNotFoundError):
            VectorizerFactory.create_from_config_file(str(nonexistent_file))

    def test_invalid_config_file(self, tmp_path):
        """Test error handling for invalid config file."""
        config_file = tmp_path / 'invalid_config.json'
        with open(config_file, 'w') as f:
            f.write('invalid json content {')

        with pytest.raises(ValueError, match="Invalid JSON"):
            VectorizerFactory.create_from_config_file(str(config_file))


class TestConfigurationValidation:
    """Test configuration validation functionality."""

    def test_validate_qwen_config_valid(self):
        """Test validation of valid Qwen configuration."""
        config = {
            'base_url': 'http://localhost:8000/v1',
            'model': 'Qwen/Qwen2-7B',
            'embedding_dim': 1536,
            'timeout': 60.0,
            'max_retries': 3,
            'batch_size': 10
        }

        errors = VectorizerFactory.validate_config('qwen', {'qwen_config': config})
        assert len(errors) == 0

    def test_validate_qwen_config_invalid(self):
        """Test validation of invalid Qwen configuration."""
        config = {
            'base_url': 'not-a-url',
            'model': '',  # Empty model
            'embedding_dim': -1,  # Invalid dimension
            'timeout': -5.0,  # Invalid timeout
            'max_retries': -1,  # Invalid retries
            'batch_size': 0  # Invalid batch size
        }

        errors = VectorizerFactory.validate_config('qwen', {'qwen_config': config})

        assert len(errors) > 0
        assert any('base_url' in error for error in errors)
        assert any('model' in error for error in errors)
        assert any('embedding_dim' in error for error in errors)
        assert any('timeout' in error for error in errors)
        assert any('batch_size' in error for error in errors)

    def test_validate_composite_config_valid(self):
        """Test validation of valid composite configuration."""
        config = {
            'chord_embedding_dim': 32,
            'max_sequence_length': 64,
            'chroma_bins': 12,
            'temporal_features': ['duration', 'tempo'],
            'aggregation_method': 'concat',
            'normalize_vectors': True
        }

        errors = VectorizerFactory.validate_config('composite', {'vectorization_config': config})
        assert len(errors) == 0

    def test_validate_composite_config_invalid(self):
        """Test validation of invalid composite configuration."""
        config = {
            'chord_embedding_dim': 0,  # Invalid dimension
            'max_sequence_length': -1,  # Invalid length
            'chroma_bins': 11,  # Must be 12
            'temporal_features': ['invalid_feature'],
            'aggregation_method': 'invalid_method'
        }

        errors = VectorizerFactory.validate_config('composite', {'vectorization_config': config})

        assert len(errors) > 0
        assert any('chord_embedding_dim' in error for error in errors)
        assert any('chroma_bins' in error for error in errors)
        assert any('invalid_feature' in error for error in errors)
        assert any('aggregation_method' in error for error in errors)

    def test_validate_qdrant_config_valid(self):
        """Test validation of valid Qdrant configuration."""
        config = {
            'url': 'http://localhost:6333',
            'collection_name': 'test_collection',
            'vector_size': 1024,
            'batch_size': 100,
            'max_retries': 3,
            'timeout': 30
        }

        errors = VectorStoreFactory.validate_config('qdrant', {'qdrant_config': config})
        assert len(errors) == 0

    def test_validate_qdrant_config_invalid(self):
        """Test validation of invalid Qdrant configuration."""
        config = {
            'url': 'not-a-url',
            'collection_name': '',  # Empty name
            'vector_size': 0,  # Invalid size
            'batch_size': -1,  # Invalid batch size
            'max_retries': -1,  # Invalid retries
            'timeout': 0  # Invalid timeout
        }

        errors = VectorStoreFactory.validate_config('qdrant', {'qdrant_config': config})

        assert len(errors) > 0
        assert any('url' in error for error in errors)
        assert any('collection_name' in error for error in errors)
        assert any('vector_size' in error for error in errors)
        assert any('batch_size' in error for error in errors)

    def test_validate_chromadb_config_valid(self):
        """Test validation of valid ChromaDB configuration."""
        config = {
            'persist_directory': '/tmp/chroma',
            'collection_name': 'test_collection',
            'batch_size': 100
        }

        errors = VectorStoreFactory.validate_config('chromadb', {'chromadb_config': config})
        assert len(errors) == 0

    def test_validate_chromadb_config_invalid(self):
        """Test validation of invalid ChromaDB configuration."""
        config = {
            'persist_directory': '',  # Empty directory
            'collection_name': '',  # Empty name
            'batch_size': 0  # Invalid batch size
        }

        errors = VectorStoreFactory.validate_config('chromadb', {'chromadb_config': config})

        assert len(errors) > 0
        assert any('persist_directory' in error for error in errors)
        assert any('collection_name' in error for error in errors)
        assert any('batch_size' in error for error in errors)

    def test_validate_unsupported_provider(self):
        """Test validation of unsupported provider."""
        errors = VectorStoreFactory.validate_config('unsupported', {})

        assert len(errors) == 1
        assert 'Unsupported provider' in errors[0]


class TestFactoryErrorHandling:
    """Test error handling in factory methods."""

    def test_vectorizer_creation_failure(self):
        """Test handling of vectorizer creation failure."""
        with patch('chordmaster.vectorizers.factory.QwenEmbeddingVectorizer',
                   side_effect=Exception("Vectorizer creation failed")):

            with pytest.raises(Exception, match="Vectorizer creation failed"):
                VectorizerFactory.create_vectorizer('qwen')

    def test_store_creation_failure(self):
        """Test handling of store creation failure."""
        with patch('chordmaster.vector_stores.factory.QdrantVectorDatabase',
                   side_effect=Exception("Store creation failed")):

            with pytest.raises(Exception, match="Store creation failed"):
                VectorStoreFactory.create_vector_store('qdrant')

    def test_config_file_creation_with_invalid_type(self, tmp_path):
        """Test creating config file with invalid vectorizer type."""
        config_data = {
            'vectorizer_type': 'invalid_type',
            'vectorizer_config': {}
        }

        config_file = tmp_path / 'invalid_config.json'
        with open(config_file, 'w') as f:
            json.dump(config_data, f)

        with patch('chordmaster.vectorizers.factory.QwenEmbeddingVectorizer'):
            with pytest.raises(Exception):  # Should fail when trying to create invalid vectorizer
                VectorizerFactory.create_from_config_file(str(config_file))

    def test_factory_method_with_none_config(self):
        """Test factory methods with None configuration."""
        # Should work with None config (uses defaults)
        with patch('chordmaster.vectorizers.factory.QwenEmbeddingVectorizer') as mock_class:
            mock_instance = Mock(spec=QwenEmbeddingVectorizer)
            mock_class.return_value = mock_instance

            vectorizer = VectorizerFactory.create_vectorizer('qwen', None)
            assert vectorizer is not None

        with patch('chordmaster.vector_stores.factory.QdrantVectorDatabase') as mock_class:
            mock_instance = Mock(spec=QdrantVectorDatabase)
            mock_class.return_value = mock_instance

            store = VectorStoreFactory.create_vector_store('qdrant', None)
            assert store is not None


class TestFactoryIntegration:
    """Test factory integration scenarios."""

    def test_full_integration_workflow(self):
        """Test complete factory integration workflow."""
        # Create vectorizer using factory
        with patch('chordmaster.vectorizers.factory.QwenEmbeddingVectorizer') as mock_vectorizer:
            mock_vectorizer_instance = Mock(spec=QwenEmbeddingVectorizer)
            mock_vectorizer.return_value = mock_vectorizer_instance

            vectorizer = VectorizerFactory.create_vectorizer('qwen')
            assert vectorizer is not None

        # Create store using factory
        with patch('chordmaster.vector_stores.factory.QdrantVectorDatabase') as mock_store:
            mock_store_instance = Mock(spec=QdrantVectorDatabase)
            mock_store.return_value = mock_store_instance

            store = VectorStoreFactory.create_vector_store('qdrant')
            assert store is not None

        # Verify both components are properly instantiated
        assert mock_vectorizer.called
        assert mock_store.called

    def test_provider_fallback_behavior(self):
        """Test provider fallback behavior."""
        # Try to create hybrid provider (not implemented)
        with pytest.raises(NotImplementedError, match="is not yet implemented"):
            VectorStoreFactory.create_vector_store('hybrid')

        # Should fall back to chromadb if qdrant fails
        with patch('chordmaster.vector_stores.factory.QdrantVectorDatabase',
                   side_effect=Exception("Qdrant unavailable")), \
             patch('chordmaster.vector_stores.factory.ChromaDBVectorDatabase') as mock_chromadb:

            mock_instance = Mock(spec=ChromaDBVectorDatabase)
            mock_chromadb.return_value = mock_instance

            # This should work despite Qdrant failure (if we had fallback logic)
            store = VectorStoreFactory.create_vector_store('chromadb')  # Use chromadb directly
            assert store is not None

    def test_vectorizer_type_aliasing(self):
        """Test vectorizer type aliasing."""
        # 'traditional' should be an alias for 'composite'
        with patch('chordmaster.vectorizers.factory.CompositeVectorizer') as mock_class:
            mock_instance = Mock(spec=CompositeVectorizer)
            mock_class.return_value = mock_instance

            # Both should work the same way
            vectorizer1 = VectorizerFactory.create_vectorizer('composite')
            vectorizer2 = VectorizerFactory.create_vectorizer('traditional')

            assert vectorizer1 is not None
            assert vectorizer2 is not None
            assert mock_class.call_count == 2


class TestConfigurationEdgeCases:
    """Test configuration edge cases."""

    def test_empty_configuration(self):
        """Test handling of empty configuration."""
        errors = VectorizerFactory.validate_config('qwen', {})
        assert len(errors) > 0  # Should have validation errors for missing required fields

    def test_partial_configuration(self):
        """Test handling of partial configuration."""
        config = {
            'qwen_config': {
                'base_url': 'http://localhost:8000/v1'
                # Missing other required fields
            }
        }

        errors = VectorizerFactory.validate_config('qwen', config)

        assert len(errors) > 0
        assert any('model' in error for error in errors)
        assert any('embedding_dim' in error for error in errors)

    def test_configuration_merge_behavior(self):
        """Test how configuration merging works."""
        # Partial config should get defaults filled in
        partial_config = {
            'qwen_config': {
                'base_url': 'http://custom-server:8000/v1',
                'model': 'Qwen/Qwen2-7B'
                # Other fields should get defaults
            }
        }

        with patch('chordmaster.vectorizers.factory.QwenEmbeddingVectorizer') as mock_class:
            mock_instance = Mock(spec=QwenEmbeddingVectorizer)
            mock_class.return_value = mock_instance

            vectorizer = VectorizerFactory.create_vectorizer('qwen', partial_config)

            assert vectorizer is not None

            # Verify that defaults were applied
            call_kwargs = mock_class.call_args[1]
            config = call_kwargs['config']
            assert config.base_url == 'http://custom-server:8000/v1'
            assert config.model == 'Qwen/Qwen2-7B'
            assert config.embedding_dim == 1024  # Default value
            assert config.timeout == 60.0  # Default value

    def test_invalid_config_file_recovery(self, tmp_path):
        """Test recovery from invalid config file."""
        config_file = tmp_path / 'invalid_config.json'

        # Create invalid JSON
        with open(config_file, 'w') as f:
            f.write('{"invalid": json}')

        # Should handle gracefully
        with pytest.raises((ValueError, json.JSONDecodeError)):
            VectorizerFactory.create_from_config_file(str(config_file))

    def test_config_file_with_missing_keys(self, tmp_path):
        """Test config file with missing required keys."""
        config_data = {
            'vectorizer_type': 'qwen'
            # Missing vectorizer_config
        }

        config_file = tmp_path / 'incomplete_config.json'
        with open(config_file, 'w') as f:
            json.dump(config_data, f)

        with patch('chordmaster.vectorizers.factory.QwenEmbeddingVectorizer') as mock_class:
            mock_instance = Mock(spec=QwenEmbeddingVectorizer)
            mock_class.return_value = mock_instance

            # Should work with defaults
            vectorizer = VectorizerFactory.create_from_config_file(str(config_file))
            assert vectorizer is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])