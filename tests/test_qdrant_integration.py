"""
Comprehensive tests for Qdrant database integration.

Tests QdrantClientWrapper connection and operations, collection management,
batch operations, error handling, similarity search functionality,
and migration capabilities.
"""

import pytest
import numpy as np
import asyncio
from unittest.mock import Mock, patch, MagicMock, AsyncMock
from typing import Dict, List, Any, Optional
import time

# Import components to test
from chordmaster.vector_stores.qdrant_client import (
    QdrantConfig, CollectionConfig, QdrantClientWrapper,
    QdrantVectorDatabase, VectorDatabaseError, ConnectionError,
    CollectionError, SearchError, ValidationError
)
from chordmaster.vector_stores.base import VectorData, SearchResult


class TestQdrantConfig:
    """Test QdrantConfig validation and defaults."""

    def test_default_config_creation(self):
        """Test that default configuration is created correctly."""
        config = QdrantConfig()
        assert config.url == "http://127.0.0.1:6333"
        assert config.collection_name == "chordmaster_midi_vectors"
        assert config.vector_size == 1024
        assert config.distance == "cosine"
        assert config.max_retries == 3
        assert config.batch_size == 100
        assert config.timeout == 30

    def test_custom_config_creation(self):
        """Test configuration with custom values."""
        config = QdrantConfig(
            url="http://localhost:6334",
            collection_name="custom_collection",
            vector_size=1536,
            distance="euclidean",
            max_retries=5,
            batch_size=50,
            timeout=60
        )
        assert config.url == "http://localhost:6334"
        assert config.collection_name == "custom_collection"
        assert config.vector_size == 1536
        assert config.distance == "euclidean"
        assert config.max_retries == 5
        assert config.batch_size == 50
        assert config.timeout == 60

    def test_config_validation(self):
        """Test configuration validation."""
        # Valid config should work
        config = QdrantConfig()
        assert config.vector_size > 0

        # Invalid vector size should raise error
        with pytest.raises(ValueError):
            QdrantConfig(vector_size=0)

        # Invalid max_retries should raise error
        with pytest.raises(ValueError):
            QdrantConfig(max_retries=-1)

        # Invalid batch_size should raise error
        with pytest.raises(ValueError):
            QdrantConfig(batch_size=0)


class TestCollectionConfig:
    """Test CollectionConfig functionality."""

    def test_collection_config_creation(self):
        """Test collection configuration creation."""
        config = CollectionConfig(
            name="test_collection",
            vector_size=1024,
            distance="cosine"
        )
        assert config.name == "test_collection"
        assert config.vector_size == 1024
        assert config.distance == "cosine"

    def test_to_vector_params(self):
        """Test conversion to Qdrant VectorParams."""
        config = CollectionConfig(name="test", vector_size=1024)
        vector_params = config.to_vector_params()

        if hasattr(vector_params, 'size'):
            assert vector_params.size == 1024
            assert vector_params.distance == "cosine"
        else:
            # Mock fallback case
            assert vector_params["size"] == 1024
            assert vector_params["distance"] == "cosine"

    def test_to_hnsw_config(self):
        """Test conversion to HNSW configuration."""
        config = CollectionConfig(name="test", hnsw_m=32, hnsw_ef_construct=400)
        hnsw_config = config.to_hnsw_config()

        if hasattr(hnsw_config, 'm'):
            assert hnsw_config.m == 32
            assert hnsw_config.ef_construct == 400
        else:
            # Mock fallback case
            assert hnsw_config["m"] == 32
            assert hnsw_config["ef_construct"] == 400

    def test_to_optimizers_config(self):
        """Test conversion to optimizers configuration."""
        config = CollectionConfig(name="test", max_segment_size=100000)
        optimizers_config = config.to_optimizers_config()

        if hasattr(optimizers_config, 'max_segment_size'):
            assert optimizers_config.max_segment_size == 100000
        else:
            # Mock fallback case
            assert optimizers_config["max_segment_size"] == 100000


class TestQdrantClientWrapper:
    """Test QdrantClientWrapper functionality."""

    @pytest.fixture
    def mock_qdrant_client(self):
        """Create a mock QdrantClient."""
        client = Mock()
        client.close = Mock()
        client.get_collections = Mock(return_value=Mock(collections=[]))
        client.create_collection = Mock()
        client.delete_collection = Mock()
        client.upsert = Mock()
        client.search = Mock()
        client.delete = Mock()
        client.count = Mock(return_value=Mock(count=0))
        client.update_collection = Mock()
        return client

    @pytest.fixture
    def client_wrapper(self, mock_qdrant_client):
        """Create a client wrapper with mocked QdrantClient."""
        with patch('chordmaster.vector_stores.qdrant_client.QdrantClient', return_value=mock_qdrant_client), \
             patch('chordmaster.vector_stores.qdrant_client.QDRANT_AVAILABLE', True):

            config = QdrantConfig()
            wrapper = QdrantClientWrapper(config)
            return wrapper

    def test_client_initialization_success(self, mock_qdrant_client):
        """Test successful client initialization."""
        with patch('chordmaster.vector_stores.qdrant_client.QdrantClient', return_value=mock_qdrant_client), \
             patch('chordmaster.vector_stores.qdrant_client.QDRANT_AVAILABLE', True):

            config = QdrantConfig()
            wrapper = QdrantClientWrapper(config)

            assert wrapper.is_connected is True
            assert wrapper.client is not None

    def test_client_initialization_failure(self):
        """Test client initialization failure."""
        with patch('chordmaster.vector_stores.qdrant_client.QdrantClient', side_effect=Exception("Connection failed")), \
             patch('chordmaster.vector_stores.qdrant_client.QDRANT_AVAILABLE', True):

            config = QdrantConfig(max_retries=0)
            with pytest.raises(ConnectionError, match="Failed to connect to Qdrant"):
                QdrantClientWrapper(config)

    def test_ensure_connection(self, client_wrapper, mock_qdrant_client):
        """Test ensuring connection is maintained."""
        # Simulate disconnection
        client_wrapper.is_connected = False
        client_wrapper.client = None

        # Should reconnect
        client_wrapper._ensure_connection()
        assert client_wrapper.is_connected is True

    def test_create_collection_success(self, client_wrapper, mock_qdrant_client):
        """Test successful collection creation."""
        mock_qdrant_client.get_collections.return_value.collections = []

        result = client_wrapper.create_collection()
        assert result is True
        mock_qdrant_client.create_collection.assert_called_once()

    def test_create_collection_already_exists(self, client_wrapper, mock_qdrant_client):
        """Test collection creation when collection already exists."""
        # Mock existing collection
        mock_collection = Mock()
        mock_collection.name = "chordmaster_midi_vectors"
        mock_qdrant_client.get_collections.return_value.collections = [mock_collection]

        result = client_wrapper.create_collection()
        assert result is True
        mock_qdrant_client.create_collection.assert_not_called()

    def test_delete_collection_success(self, client_wrapper, mock_qdrant_client):
        """Test successful collection deletion."""
        result = client_wrapper.delete_collection()
        assert result is True
        mock_qdrant_client.delete_collection.assert_called_once()

    def test_upsert_vectors_success(self, client_wrapper, mock_qdrant_client):
        """Test successful vector upsertion."""
        mock_result = Mock()
        mock_result.status = "completed"
        mock_qdrant_client.upsert.return_value = mock_result

        vectors = [{
            'id': 'test_vec',
            'vector': np.random.rand(1024).tolist(),
            'payload': {'test': 'data'}
        }]

        result = client_wrapper.upsert_vectors(vectors)
        assert result is not None
        assert mock_qdrant_client.upsert.call_count == 1

    def test_search_vectors_success(self, client_wrapper, mock_qdrant_client):
        """Test successful vector search."""
        # Mock search results
        mock_result = Mock()
        mock_result.id = 'test_vec'
        mock_result.score = 0.95
        mock_result.payload = {'test': 'data'}
        mock_qdrant_client.search.return_value = [mock_result]

        query_vector = np.random.rand(1024)
        results = client_wrapper.search_vectors(query_vector, limit=5)

        assert len(results) == 1
        assert results[0]['id'] == 'test_vec'
        assert results[0]['score'] == 0.95
        mock_qdrant_client.search.assert_called_once()

    def test_delete_vectors_success(self, client_wrapper, mock_qdrant_client):
        """Test successful vector deletion."""
        mock_result = Mock()
        mock_result.status = "completed"
        mock_qdrant_client.delete.return_value = mock_result

        result = client_wrapper.delete_vectors(['test_vec'])
        assert result is not None
        mock_qdrant_client.delete.assert_called_once()

    def test_count_vectors_success(self, client_wrapper, mock_qdrant_client):
        """Test successful vector counting."""
        mock_qdrant_client.count.return_value = Mock(count=42)

        count = client_wrapper.count_vectors()
        assert count == 42

    def test_optimize_collection_success(self, client_wrapper, mock_qdrant_client):
        """Test successful collection optimization."""
        result = client_wrapper.optimize_collection()
        assert result is True
        mock_qdrant_client.update_collection.assert_called_once()

    def test_get_collections_success(self, client_wrapper, mock_qdrant_client):
        """Test getting collections list."""
        mock_collection = Mock()
        mock_collection.name = 'test_collection'
        mock_qdrant_client.get_collections.return_value.collections = [mock_collection]

        collections = client_wrapper.get_collections()
        assert collections == ['test_collection']

    def test_close_client(self, client_wrapper, mock_qdrant_client):
        """Test closing the client."""
        client_wrapper.close()
        mock_qdrant_client.close.assert_called_once()


class TestQdrantVectorDatabase:
    """Test QdrantVectorDatabase functionality."""

    @pytest.fixture
    def mock_client_wrapper(self):
        """Create a mock client wrapper."""
        wrapper = Mock()
        wrapper.close = Mock()
        wrapper.create_collection = Mock(return_value=True)
        wrapper.upsert_vectors = Mock()
        wrapper.search_vectors = Mock()
        wrapper.delete_vectors = Mock()
        wrapper.get_collection_info = Mock(return_value={'points_count': 0})
        return wrapper

    @pytest.fixture
    def vector_database(self, mock_client_wrapper):
        """Create a vector database with mocked client."""
        with patch('chordmaster.vector_stores.qdrant_client.QdrantClientWrapper', return_value=mock_client_wrapper):
            config = QdrantConfig()
            db = QdrantVectorDatabase(config, "test_collection")
            return db

    def test_database_initialization(self, mock_client_wrapper):
        """Test database initialization."""
        with patch('chordmaster.vector_stores.qdrant_client.QdrantClientWrapper', return_value=mock_client_wrapper):
            config = QdrantConfig()
            db = QdrantVectorDatabase(config, "test_collection")

            assert db.collection_name == "test_collection"
            assert db.client is not None
            mock_client_wrapper.create_collection.assert_called_once()

    def test_store_vector_success(self, vector_database, mock_client_wrapper):
        """Test successful vector storage."""
        mock_result = Mock()
        mock_result.status = "completed"
        mock_client_wrapper.upsert_vectors.return_value = mock_result

        vector_id = "test_vector"
        vector = np.random.rand(1024)
        metadata = {"test": "metadata"}

        result = vector_database.store_vector(vector_id, vector, metadata)
        assert result is True

    def test_store_vector_dimension_mismatch(self, vector_database):
        """Test vector dimension mismatch error."""
        vector_id = "test_vector"
        vector = np.random.rand(512)  # Wrong dimension
        metadata = {"test": "metadata"}

        with pytest.raises(ValidationError, match="Vector dimension mismatch"):
            vector_database.store_vector(vector_id, vector, metadata)

    def test_store_vectors_batch_success(self, vector_database, mock_client_wrapper):
        """Test successful batch vector storage."""
        mock_result = Mock()
        mock_result.status = "completed"
        mock_client_wrapper.upsert_vectors.return_value = mock_result

        vectors_data = [
            VectorData(id="vec1", vector=np.random.rand(1024), metadata={"test": "data1"}),
            VectorData(id="vec2", vector=np.random.rand(1024), metadata={"test": "data2"})
        ]

        result = vector_database.store_vectors_batch(vectors_data)
        assert result == 2

    def test_retrieve_vector_not_found(self, vector_database, mock_client_wrapper):
        """Test retrieving non-existent vector."""
        mock_client_wrapper.search_vectors.return_value = []

        result = vector_database.retrieve_vector("nonexistent")
        assert result is None

    def test_similarity_search_success(self, vector_database, mock_client_wrapper):
        """Test successful similarity search."""
        mock_result = Mock()
        mock_result.id = "similar_vec"
        mock_result.score = 0.95
        mock_result.payload = {"test": "data"}
        mock_client_wrapper.search_vectors.return_value = [mock_result]

        query_vector = np.random.rand(1024)
        results = vector_database.similarity_search(query_vector, n_results=1)

        assert len(results) == 1
        assert results[0].id == "similar_vec"
        assert results[0].score == 0.95

    def test_delete_vector_success(self, vector_database, mock_client_wrapper):
        """Test successful vector deletion."""
        mock_result = Mock()
        mock_result.status = "completed"
        mock_client_wrapper.delete_vectors.return_value = mock_result

        result = vector_database.delete_vector("test_vector")
        assert result is True

    def test_delete_vectors_batch_success(self, vector_database, mock_client_wrapper):
        """Test successful batch vector deletion."""
        mock_result = Mock()
        mock_result.status = "completed"
        mock_client_wrapper.delete_vectors.return_value = mock_result

        result = vector_database.delete_vectors_batch(["vec1", "vec2"])
        assert result == 2

    def test_get_collection_stats(self, vector_database, mock_client_wrapper):
        """Test getting collection statistics."""
        mock_client_wrapper.get_collection_info.return_value = {
            'points_count': 42,
            'status': 'green'
        }

        stats = vector_database.get_collection_stats()
        assert stats['total_vectors'] == 42
        assert stats['collection_name'] == "test_collection"

    def test_reset_collection_success(self, vector_database, mock_client_wrapper):
        """Test successful collection reset."""
        mock_client_wrapper.delete_collection.return_value = True
        mock_client_wrapper.create_collection.return_value = True

        result = vector_database.reset_collection()
        assert result is True

    def test_store_qwen_embedding(self, vector_database, mock_client_wrapper):
        """Test storing Qwen embedding with enhanced metadata."""
        mock_result = Mock()
        mock_result.status = "completed"
        mock_client_wrapper.upsert_vectors.return_value = mock_result

        vector_id = "qwen_vector"
        vector = np.random.rand(1024)
        metadata = {"filename": "test.mid"}

        result = vector_database.store_qwen_embedding(vector_id, vector, metadata)
        assert result is True

        # Check that metadata was enhanced with Qwen-specific fields
        call_args = mock_client_wrapper.upsert_vectors.call_args[0][0]
        payload = call_args[0]['payload']
        assert payload['embedding_provider'] == 'qwen'
        assert payload['model_type'] == 'qwen_embedding'

    def test_store_hybrid_embedding(self, vector_database, mock_client_wrapper):
        """Test storing hybrid embedding."""
        mock_result = Mock()
        mock_result.status = "completed"
        mock_client_wrapper.upsert_vectors.return_value = mock_result

        vector_id = "hybrid_vector"
        qwen_vector = np.random.rand(1024)
        traditional_vector = np.random.rand(54)
        metadata = {"filename": "test.mid"}

        result = vector_database.store_hybrid_embedding(vector_id, qwen_vector, traditional_vector, metadata)
        assert result is True

        # Check that vectors were concatenated
        call_args = mock_client_wrapper.upsert_vectors.call_args[0][0]
        stored_vector = np.array(call_args[0]['vector'])
        assert stored_vector.shape == (1078,)  # 1024 + 54

        # Check metadata enhancements
        payload = call_args[0]['payload']
        assert payload['embedding_provider'] == 'hybrid'
        assert payload['qwen_dim'] == 1024
        assert payload['traditional_dim'] == 54

    def test_search_by_embedding_provider(self, vector_database, mock_client_wrapper):
        """Test searching by embedding provider."""
        mock_result = Mock()
        mock_result.id = "qwen_vec"
        mock_result.score = 0.95
        mock_result.payload = {"test": "data"}
        mock_client_wrapper.search_vectors.return_value = [mock_result]

        query_vector = np.random.rand(1024)
        results = vector_database.search_by_embedding_provider(query_vector, "qwen", n_results=1)

        assert len(results) == 1
        assert results[0].id == "qwen_vec"

    def test_get_embedding_providers(self, vector_database):
        """Test getting embedding providers mapping."""
        # Simulate some stored vectors
        vector_database.embedding_providers = {"vec1": "qwen", "vec2": "traditional"}

        providers = vector_database.get_embedding_providers()
        assert providers == {"vec1": "qwen", "vec2": "traditional"}


class TestMigrationFunctionality:
    """Test migration capabilities."""

    def test_migrate_from_chromadb_success(self, mock_client_wrapper):
        """Test successful migration from ChromaDB."""
        with patch('chordmaster.vector_stores.qdrant_client.QdrantClientWrapper', return_value=mock_client_wrapper):
            config = QdrantConfig()
            db = QdrantVectorDatabase(config, "test_collection")

            # Mock ChromaDB client
            mock_chromadb = Mock()
            mock_collection = Mock()
            mock_collection.count.return_value = 2

            # Mock ChromaDB results
            mock_collection.get.return_value = {
                'ids': ['vec1', 'vec2'],
                'embeddings': [np.random.rand(1024).tolist(), np.random.rand(1024).tolist()],
                'metadatas': [{'key': 'C'}, {'key': 'G'}],
                'documents': ['doc1', 'doc2']
            }
            mock_chromadb.get_collection.return_value = mock_collection

            # Mock successful storage
            mock_result = Mock()
            mock_result.status = "completed"
            mock_client_wrapper.upsert_vectors.return_value = mock_result

            result = db.migrate_from_chromadb(mock_chromadb, "source_collection", batch_size=1)

            assert result['total'] == 2
            assert result['migrated'] == 2
            assert result['failed'] == 0

    def test_migrate_from_chromadb_no_data(self, mock_client_wrapper):
        """Test migration when no data exists."""
        with patch('chordmaster.vector_stores.qdrant_client.QdrantClientWrapper', return_value=mock_client_wrapper):
            config = QdrantConfig()
            db = QdrantVectorDatabase(config, "test_collection")

            mock_chromadb = Mock()
            mock_collection = Mock()
            mock_collection.count.return_value = 0
            mock_chromadb.get_collection.return_value = mock_collection

            result = db.migrate_from_chromadb(mock_chromadb, "empty_collection")

            assert result['total'] == 0
            assert result['migrated'] == 0
            assert result['failed'] == 0

    def test_migrate_from_chromadb_failure(self, mock_client_wrapper):
        """Test migration failure handling."""
        with patch('chordmaster.vector_stores.qdrant_client.QdrantClientWrapper', return_value=mock_client_wrapper):
            config = QdrantConfig()
            db = QdrantVectorDatabase(config, "test_collection")

            mock_chromadb = Mock()
            mock_chromadb.get_collection.side_effect = Exception("ChromaDB error")

            result = db.migrate_from_chromadb(mock_chromadb, "failed_collection")

            assert result['total'] == 0
            assert result['migrated'] == 0
            assert result['failed'] == 0


class TestErrorHandling:
    """Test comprehensive error handling scenarios."""

    def test_connection_error_handling(self):
        """Test handling of connection errors."""
        with patch('chordmaster.vector_stores.qdrant_client.QdrantClient', side_effect=Exception("Connection refused")), \
             patch('chordmaster.vector_stores.qdrant_client.QDRANT_AVAILABLE', True):

            config = QdrantConfig()
            with pytest.raises(ConnectionError):
                QdrantClientWrapper(config)

    def test_collection_creation_error(self, mock_client_wrapper):
        """Test handling of collection creation errors."""
        mock_client_wrapper.create_collection.side_effect = Exception("Collection creation failed")

        with patch('chordmaster.vector_stores.qdrant_client.QdrantClientWrapper', return_value=mock_client_wrapper):
            config = QdrantConfig()
            db = QdrantVectorDatabase(config, "test_collection")

            with pytest.raises(VectorDatabaseError):
                db._ensure_collection_exists()

    def test_vector_storage_error(self, vector_database, mock_client_wrapper):
        """Test handling of vector storage errors."""
        mock_client_wrapper.upsert_vectors.side_effect = Exception("Storage failed")

        vector = np.random.rand(1024)
        metadata = {"test": "data"}

        with pytest.raises(VectorDatabaseError):
            vector_database.store_vector("test_vec", vector, metadata)

    def test_search_error_handling(self, vector_database, mock_client_wrapper):
        """Test handling of search errors."""
        mock_client_wrapper.search_vectors.side_effect = Exception("Search failed")

        query_vector = np.random.rand(1024)

        with pytest.raises(SearchError):
            vector_database.similarity_search(query_vector)

    def test_collection_stats_error(self, vector_database, mock_client_wrapper):
        """Test handling of collection stats errors."""
        mock_client_wrapper.get_collection_info.side_effect = Exception("Stats unavailable")

        with pytest.raises(CollectionError):
            vector_database.get_collection_stats()


class TestContextManager:
    """Test context manager functionality."""

    def test_context_manager_success(self):
        """Test context manager successful operation."""
        with patch('chordmaster.vector_stores.qdrant_client.QdrantClientWrapper') as mock_wrapper_class:
            mock_wrapper = Mock()
            mock_wrapper_class.return_value = mock_wrapper

            with QdrantVectorDatabase(QdrantConfig()) as db:
                assert db.client is not None

            mock_wrapper.close.assert_called_once()

    def test_context_manager_exception(self):
        """Test context manager exception handling."""
        with patch('chordmaster.vector_stores.qdrant_client.QdrantClientWrapper') as mock_wrapper_class:
            mock_wrapper = Mock()
            mock_wrapper_class.side_effect = Exception("Initialization failed")

            with pytest.raises(Exception, match="Initialization failed"):
                with QdrantVectorDatabase(QdrantConfig()) as db:
                    pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])