import pytest

@pytest.fixture
def temp_db_dir(tmp_path):
    """
    Global temporary directory fixture for tests requiring a database path.
    Provides a string path so code that expects str works seamlessly.
    """
    return str(tmp_path)
import numpy as np
from unittest.mock import Mock

@pytest.fixture
def mock_vector_store():
    """
    Global mock vector store fixture used across integration tests.
    Mirrors the behavior expected by tests in tests/test_end_to_end_integration.py
    and tests/test_midi_vector_database_integration.py.
    """
    store = Mock()
    store.store_vector = Mock(return_value=True)
    store.store_vectors_batch = Mock(return_value=5)
    store.retrieve_vector = Mock(return_value={
        'id': 'test_vec',
        'vector': np.random.rand(1024),
        'metadata': {'filename': 'test.mid', 'embedding_provider': 'qwen'}
    })
    store.similarity_search = Mock(return_value=[
        {
            'id': 'similar_vec1',
            'score': 0.95,
            'metadata': {'filename': 'similar1.mid', 'embedding_provider': 'qwen'}
        },
        {
            'id': 'similar_vec2',
            'score': 0.85,
            'metadata': {'filename': 'similar2.mid', 'embedding_provider': 'qwen'}
        }
    ])
    store.delete_vector = Mock(return_value=True)
    store.delete_vectors_batch = Mock(return_value=2)
    store.get_collection_stats = Mock(return_value={
        'total_vectors': 100,
        'collection_name': 'test_collection',
        'provider': 'qdrant'
    })
    store.reset_collection = Mock(return_value=True)
    store.close = Mock()
    store.store_qwen_embedding = Mock(return_value=True)
    store.store_hybrid_embedding = Mock(return_value=True)
    store.search_by_embedding_provider = Mock(return_value=[
        {
            'id': 'qwen_vec',
            'score': 0.95,
            'metadata': {'embedding_provider': 'qwen'}
        }
    ])
    return store
# Global Qdrant test fixtures to be used across integration tests
import pytest
from unittest.mock import Mock, patch
import numpy as np

from chordmaster.vector_stores.qdrant_client import QdrantConfig, QdrantVectorDatabase

@pytest.fixture
def mock_client_wrapper():
    """
    Global mock for QdrantClientWrapper used by migration and error handling tests.
    Matches expected interface in tests/test_qdrant_integration.py.
    """
    wrapper = Mock()
    wrapper.close = Mock()
    wrapper.create_collection = Mock(return_value=True)
    wrapper.upsert_vectors = Mock()
    wrapper.search_vectors = Mock()
    wrapper.delete_vectors = Mock()
    wrapper.get_collection_info = Mock(return_value={'points_count': 0})
    wrapper.delete_collection = Mock(return_value=True)
    wrapper.update_collection = Mock()
    return wrapper

@pytest.fixture
def vector_database(mock_client_wrapper):
    """
    Global QdrantVectorDatabase fixture using the global mock_client_wrapper.
    Ensures tests in other classes (ErrorHandling, Migration) can resolve this fixture.
    """
    with patch('chordmaster.vector_stores.qdrant_client.QdrantClientWrapper', return_value=mock_client_wrapper):
        config = QdrantConfig()
        db = QdrantVectorDatabase(config, "test_collection")
        return db