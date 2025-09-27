"""
Test utilities and fixtures for ChordMaster testing.

Provides common test fixtures, mock objects, test data generators,
and utilities for testing the integrated Qwen embedding and Qdrant database system.
"""

import pytest
import numpy as np
import tempfile
from unittest.mock import Mock, MagicMock
from pathlib import Path
from typing import Dict, List, Any, Optional
import json

# Import test components
from chordmaster.vectorizers.qwen_vectorizer import QwenEmbeddingVectorizer, QwenVectorizerConfig
from chordmaster.vectorizers.midi_vectorizer import CompositeVectorizer, VectorizationConfig
from chordmaster.vector_stores.qdrant_client import QdrantVectorDatabase, QdrantConfig
from chordmaster.vector_stores.chromadb_client import ChromaDBVectorDatabase, ChromaDBConfig
from chordmaster.vector_stores.factory import VectorStoreFactory
from chordmaster.vectorizers.factory import VectorizerFactory
from chord_progression_generator import Chord


class TestDataGenerator:
    """Generate test data for comprehensive testing."""

    @staticmethod
    def generate_test_chord_sequence(length: int = 4) -> List[Chord]:
        """Generate a test chord sequence."""
        chord_progressions = [
            [Chord("C", "maj"), Chord("G", "maj"), Chord("Am", "min"), Chord("F", "maj")],
            [Chord("G", "maj"), Chord("D", "maj"), Chord("Em", "min"), Chord("C", "maj")],
            [Chord("Am", "min"), Chord("F", "maj"), Chord("C", "maj"), Chord("G", "maj")],
            [Chord("F", "maj"), Chord("Bb", "maj"), Chord("C", "maj"), Chord("Dm", "min")]
        ]

        return chord_progressions[length % len(chord_progressions)]

    @staticmethod
    def generate_test_vector(dimensions: int = 1024) -> np.ndarray:
        """Generate a test vector."""
        vector = np.random.rand(dimensions)
        return vector / np.linalg.norm(vector)  # Normalize

    @staticmethod
    def generate_test_metadata(filename: str = "test.mid") -> Dict[str, Any]:
        """Generate test metadata."""
        return {
            "filename": filename,
            "length": "4",
            "complexity": "3",
            "key": "C",
            "mode": "major",
            "randomness": "0.5",
            "timestamp": "20250917_112513",
            "hash_id": "bf6720",
            "embedding_provider": "qwen",
            "vector_dim": 1024,
            "custom_field": "test_value"
        }

    @staticmethod
    def generate_batch_test_data(count: int = 10) -> List[Dict[str, Any]]:
        """Generate batch test data."""
        return [
            {
                'id': f'test_vector_{i}',
                'vector': TestDataGenerator.generate_test_vector(1024),
                'filename': f'test_file_{i}.mid',
                'metadata': TestDataGenerator.generate_test_metadata(f'test_file_{i}.mid')
            }
            for i in range(count)
        ]

    @staticmethod
    def generate_qwen_config() -> Dict[str, Any]:
        """Generate Qwen configuration for testing."""
        return {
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

    @staticmethod
    def generate_qdrant_config() -> Dict[str, Any]:
        """Generate Qdrant configuration for testing."""
        return {
            'qdrant_config': {
                'url': 'http://127.0.0.1:6333',
                'collection_name': 'test_collection',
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

    @staticmethod
    def generate_chromadb_config(persist_dir: str) -> Dict[str, Any]:
        """Generate ChromaDB configuration for testing."""
        return {
            'chromadb_config': {
                'persist_directory': persist_dir,
                'collection_name': 'test_collection',
                'batch_size': 100
            }
        }


class MockQdrantClient:
    """Mock Qdrant client for testing."""

    def __init__(self):
        self.collections = []
        self.closed = False

    def get_collections(self):
        return Mock(collections=self.collections)

    def create_collection(self, **kwargs):
        collection = Mock(name=kwargs.get('collection_name', 'test'))
        self.collections.append(collection)

    def delete_collection(self, collection_name):
        self.collections = [c for c in self.collections if c.name != collection_name]

    def upsert(self, **kwargs):
        return Mock(status="completed")

    def search(self, **kwargs):
        return [
            Mock(
                id=f"result_{i}",
                score=0.95 - i * 0.1,
                payload={"test": "data"}
            )
            for i in range(min(kwargs.get('limit', 5), 5))
        ]

    def delete(self, **kwargs):
        return Mock(status="completed")

    def count(self, **kwargs):
        return Mock(count=10)

    def update_collection(self, **kwargs):
        pass

    def close(self):
        self.closed = True


class MockChromaClient:
    """Mock ChromaDB client for testing."""

    def __init__(self):
        self.collections = {}
        self.closed = False

    def get_collection(self, name):
        if name not in self.collections:
            collection = Mock()
            collection.count = Mock(return_value=0)
            collection.add = Mock()
            collection.get = Mock(return_value={
                'ids': [],
                'embeddings': [],
                'metadatas': [],
                'documents': []
            })
            collection.query = Mock(return_value={
                'ids': [[]],
                'distances': [[]],
                'metadatas': [[]],
                'documents': [[]]
            })
            collection.delete = Mock()
            self.collections[name] = collection
        return self.collections[name]

    def create_collection(self, **kwargs):
        collection = Mock()
        collection.count = Mock(return_value=0)
        collection.add = Mock()
        collection.get = Mock(return_value={
            'ids': [],
            'embeddings': [],
            'metadatas': [],
            'documents': []
        })
        collection.query = Mock(return_value={
            'ids': [[]],
            'distances': [[]],
            'metadatas': [[]],
            'documents': [[]]
        })
        collection.delete = Mock()
        self.collections[kwargs['name']] = collection

    def delete_collection(self, name):
        if name in self.collections:
            del self.collections[name]

    def close(self):
        self.closed = True


@pytest.fixture
def temp_dir():
    """Provide a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield temp_dir


@pytest.fixture
def sample_midi_file(temp_dir):
    """Create a sample MIDI filename for testing."""
    return Path(temp_dir) / "test_sample.mid"


@pytest.fixture
def test_config_file(temp_dir):
    """Create a test configuration file."""
    config_data = {
        'vectorizer_type': 'qwen',
        'vectorizer_config': TestDataGenerator.generate_qwen_config(),
        'database_provider': 'qdrant',
        'database_config': TestDataGenerator.generate_qdrant_config()
    }

    config_file = Path(temp_dir) / 'test_config.json'
    with open(config_file, 'w') as f:
        json.dump(config_data, f, indent=2)

    return config_file


@pytest.fixture
def mock_qwen_vectorizer():
    """Create a mock Qwen vectorizer."""
    vectorizer = Mock(spec=QwenEmbeddingVectorizer)
    vectorizer.vectorize_midi_file = Mock(return_value=np.random.rand(1024))
    vectorizer.vectorize_chord_sequence = Mock(return_value=np.random.rand(1024))
    vectorizer.vectorize_text = Mock(return_value=np.random.rand(1024))
    vectorizer.batch_vectorize_midi_files = Mock(return_value=[
        np.random.rand(1024) for _ in range(3)
    ])
    vectorizer.batch_vectorize_chord_sequences = Mock(return_value=[
        np.random.rand(1024) for _ in range(3)
    ])
    vectorizer.get_embedding_dimension = Mock(return_value=1024)
    vectorizer.get_model_info = Mock(return_value={
        "model": "Qwen/Qwen3-Embedding-0.6B",
        "dimension": 1024,
        "base_url": "http://127.0.0.1:11434/v1"
    })
    vectorizer.close = Mock()
    return vectorizer


@pytest.fixture
def mock_vector_store():
    """Create a mock vector store."""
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


@pytest.fixture
def test_chord_sequence():
    """Provide a test chord sequence."""
    return TestDataGenerator.generate_test_chord_sequence(4)


@pytest.fixture
def test_vector():
    """Provide a test vector."""
    return TestDataGenerator.generate_test_vector(1024)


@pytest.fixture
def test_metadata():
    """Provide test metadata."""
    return TestDataGenerator.generate_test_metadata("test.mid")


@pytest.fixture
def batch_test_data():
    """Provide batch test data."""
    return TestDataGenerator.generate_batch_test_data(10)


@pytest.fixture
def qwen_config():
    """Provide Qwen configuration."""
    return TestDataGenerator.generate_qwen_config()


@pytest.fixture
def qdrant_config():
    """Provide Qdrant configuration."""
    return TestDataGenerator.generate_qdrant_config()


def create_test_config_file(config_data: Dict[str, Any], filename: str = "test_config.json"):
    """Create a test configuration file."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(config_data, f, indent=2)
        return Path(f.name)


def assert_vector_equal(vec1: np.ndarray, vec2: np.ndarray, tolerance: float = 1e-6):
    """Assert that two vectors are approximately equal."""
    assert vec1.shape == vec2.shape, f"Vector shapes differ: {vec1.shape} vs {vec2.shape}"
    assert np.allclose(vec1, vec2, atol=tolerance), "Vectors are not approximately equal"


def assert_metadata_contains(metadata: Dict[str, Any], expected_keys: List[str]):
    """Assert that metadata contains expected keys."""
    for key in expected_keys:
        assert key in metadata, f"Metadata missing key: {key}"


def assert_similarity_results(results: List[Dict[str, Any]], min_results: int = 1):
    """Assert that similarity search results are valid."""
    assert len(results) >= min_results, f"Expected at least {min_results} results, got {len(results)}"

    for result in results:
        assert 'id' in result, "Result missing 'id' field"
        assert 'score' in result, "Result missing 'score' field"
        assert 0.0 <= result['score'] <= 1.0, f"Invalid score: {result['score']}"
        assert 'metadata' in result, "Result missing 'metadata' field"


def run_integration_test(test_func):
    """Decorator to run integration tests with proper setup."""
    def wrapper(*args, **kwargs):
        # Setup test environment
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch('chordmaster.vector_stores.factory.VectorStoreFactory.create_vector_store') as mock_create_store, \
                 patch('chordmaster.vectorizers.factory.VectorizerFactory.create_vectorizer') as mock_create_vectorizer:

                # Setup mocks
                mock_store = Mock()
                mock_store.store_vector = Mock(return_value=True)
                mock_store.similarity_search = Mock(return_value=[])
                mock_store.get_collection_stats = Mock(return_value={'total_vectors': 0})
                mock_create_store.return_value = mock_store

                mock_vectorizer = Mock()
                mock_vectorizer.vectorize_text = Mock(return_value=np.random.rand(1024))
                mock_vectorizer.get_embedding_dimension = Mock(return_value=1024)
                mock_create_vectorizer.return_value = mock_vectorizer

                # Run test
                return test_func(*args, **kwargs)

    return wrapper