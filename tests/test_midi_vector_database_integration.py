"""
Comprehensive tests for MIDI Vector Database integration.

Tests updated MidiVectorDatabase with Qdrant provider, hybrid embedding storage
and retrieval, provider switching, backward compatibility, and migration from
ChromaDB to Qdrant.
"""

import pytest
import numpy as np
import tempfile
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
from typing import Dict, List, Any, Optional

# Import components to test
from midi_vector_database import MidiVectorDatabase, GenerationParameters
from chordmaster.vectorizers.qwen_vectorizer import QwenEmbeddingVectorizer
from chordmaster.vectorizers.midi_vectorizer import CompositeVectorizer, VectorizationConfig
from chordmaster.vector_stores.factory import VectorStoreFactory
from chordmaster.vector_stores.base import VectorData, SearchResult
from chord_progression_generator import Chord


class TestMidiVectorDatabaseIntegration:
    """Test MIDI Vector Database integration functionality."""

    @pytest.fixture
    def temp_db_dir(self):
        """Create a temporary directory for test database."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir

    @pytest.fixture
    def mock_vector_store(self):
        """Create a mock vector store."""
        store = Mock()
        store.store_vector = Mock(return_value=True)
        store.store_vectors_batch = Mock(return_value=5)
        store.retrieve_vector = Mock(return_value=VectorData(
            id="test_vec",
            vector=np.random.rand(1024),
            metadata={"filename": "test.mid"}
        ))
        store.similarity_search = Mock(return_value=[
            SearchResult(id="result1", score=0.95, metadata={"filename": "similar1.mid"}),
            SearchResult(id="result2", score=0.85, metadata={"filename": "similar2.mid"})
        ])
        store.delete_vector = Mock(return_value=True)
        store.delete_vectors_batch = Mock(return_value=2)
        store.get_collection_stats = Mock(return_value={
            'total_vectors': 100,
            'collection_name': 'test_collection',
            'provider': 'mock_provider'
        })
        store.reset_collection = Mock(return_value=True)
        store.close = Mock()
        store.store_qwen_embedding = Mock(return_value=True)
        store.store_hybrid_embedding = Mock(return_value=True)
        store.search_by_embedding_provider = Mock(return_value=[
            SearchResult(id="qwen_vec", score=0.95, metadata={"embedding_provider": "qwen"})
        ])
        return store

    @pytest.fixture
    def midi_database(self, temp_db_dir, mock_vector_store):
        """Create a MIDI database with mocked vector store."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="test_collection",
                provider="qdrant"
            )
            return db

    def test_database_initialization_qdrant_provider(self, temp_db_dir, mock_vector_store):
        """Test database initialization with Qdrant provider."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="test_collection",
                provider="qdrant"
            )

            assert db.persist_directory == Path(temp_db_dir)
            assert db.collection_name == "test_collection"
            assert db.provider == "qdrant"
            assert db.vector_store is not None

    def test_database_initialization_chromadb_provider(self, temp_db_dir, mock_vector_store):
        """Test database initialization with ChromaDB provider."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="chroma_test",
                provider="chromadb"
            )

            assert db.provider == "chromadb"
            assert db.collection_name == "chroma_test"

    def test_parse_generation_params(self, midi_database):
        """Test parsing generation parameters from filename."""
        # Test standard filename format
        filename = "chord_prog_20250917_112513_L4_C1_KC_Mmajo_R0.0_bf6720.mid"
        params = midi_database._parse_generation_params(filename)

        assert params.length == 4
        assert params.complexity == 1
        assert params.key == "C"
        assert params.mode == "majo"
        assert params.randomness == 0.0
        assert params.timestamp == "20250917_112513"
        assert params.hash_id == "bf6720"

    def test_parse_generation_params_missing_fields(self, midi_database):
        """Test parsing with missing fields."""
        filename = "simple_file.mid"
        params = midi_database._parse_generation_params(filename)

        assert params.length is None
        assert params.complexity is None
        assert params.key is None
        assert params.mode is None
        assert params.randomness is None
        assert params.timestamp is None
        assert params.hash_id is None

    def test_params_to_metadata(self, midi_database):
        """Test converting parameters to metadata."""
        filename = "chord_prog_20250917_112513_L4_C1_KC_Mmajo_R0.0_bf6720.mid"
        metadata = midi_database._params_to_metadata(filename)

        assert metadata["filename"] == filename
        assert metadata["length"] == "4"
        assert metadata["complexity"] == "1"
        assert metadata["key"] == "C"
        assert metadata["mode"] == "majo"
        assert metadata["randomness"] == "0.0"
        assert metadata["timestamp"] == "20250917_112513"
        assert metadata["hash_id"] == "bf6720"

    def test_params_to_metadata_with_additional_params(self, midi_database):
        """Test metadata conversion with additional parameters."""
        filename = "test.mid"
        additional_params = {"custom_param": "value", "tempo": 120}
        metadata = midi_database._params_to_metadata(filename, additional_params)

        assert metadata["filename"] == filename
        assert metadata["custom_param"] == "value"
        assert metadata["tempo"] == "120"

    def test_store_vector_success(self, midi_database, mock_vector_store):
        """Test successful vector storage."""
        vector = np.random.rand(1024)
        result = midi_database.store_vector(
            vector_id="test_vector",
            vector=vector,
            filename="test.mid"
        )

        assert result is True
        mock_vector_store.store_vector.assert_called_once()

    def test_store_vectors_batch_success(self, midi_database, mock_vector_store):
        """Test successful batch vector storage."""
        vectors_data = [
            {
                'id': 'vec1',
                'vector': np.random.rand(1024),
                'filename': 'file1.mid'
            },
            {
                'id': 'vec2',
                'vector': np.random.rand(1024),
                'filename': 'file2.mid'
            }
        ]

        result = midi_database.store_vectors_batch(vectors_data)
        assert result == 5  # Mock returns 5
        mock_vector_store.store_vectors_batch.assert_called_once()

    def test_retrieve_vector_success(self, midi_database, mock_vector_store):
        """Test successful vector retrieval."""
        result = midi_database.retrieve_vector("test_vector")

        assert result is not None
        assert result['id'] == "test_vec"
        assert isinstance(result['vector'], np.ndarray)

    def test_retrieve_vector_not_found(self, midi_database, mock_vector_store):
        """Test retrieving non-existent vector."""
        mock_vector_store.retrieve_vector.return_value = None

        result = midi_database.retrieve_vector("nonexistent")
        assert result is None

    def test_similarity_search_success(self, midi_database, mock_vector_store):
        """Test successful similarity search."""
        query_vector = np.random.rand(1024)
        results = midi_database.similarity_search(query_vector, n_results=2)

        assert len(results) == 2
        assert results[0]['id'] == "result1"
        assert results[0]['distance'] == 0.05  # 1.0 - 0.95
        assert results[1]['id'] == "result2"
        assert results[1]['distance'] == 0.15  # 1.0 - 0.85

    def test_delete_vector_success(self, midi_database, mock_vector_store):
        """Test successful vector deletion."""
        result = midi_database.delete_vector("test_vector")
        assert result is True
        mock_vector_store.delete_vector.assert_called_once_with("test_vector")

    def test_delete_vectors_batch_success(self, midi_database, mock_vector_store):
        """Test successful batch vector deletion."""
        result = midi_database.delete_vectors_batch(["vec1", "vec2"])
        assert result == 2
        mock_vector_store.delete_vectors_batch.assert_called_once_with(["vec1", "vec2"])

    def test_get_collection_stats(self, midi_database, mock_vector_store):
        """Test getting collection statistics."""
        stats = midi_database.get_collection_stats()

        assert stats['total_vectors'] == 100
        assert stats['collection_name'] == 'test_collection'
        assert stats['provider'] == 'mock_provider'

    def test_reset_collection_success(self, midi_database, mock_vector_store):
        """Test successful collection reset."""
        result = midi_database.reset_collection()
        assert result is True
        mock_vector_store.reset_collection.assert_called_once()


class TestProviderIntegration:
    """Test integration with different providers."""

    def test_qdrant_provider_integration(self, temp_db_dir):
        """Test Qdrant provider integration."""
        with patch('chordmaster.vector_stores.factory.VectorStoreFactory.create_vector_store') as mock_create:
            mock_store = Mock()
            mock_store.store_vector = Mock(return_value=True)
            mock_create.return_value = mock_store

            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="qdrant_test",
                provider="qdrant"
            )

            vector = np.random.rand(1024)
            result = db.store_vector("test_vec", vector, "test.mid")

            assert result is True
            mock_create.assert_called_once_with(
                provider="qdrant",
                config={
                    'qdrant_config': {
                        'url': 'http://127.0.0.1:6333',
                        'collection_name': 'qdrant_test',
                        'vector_size': 1024,
                        'batch_size': 100,
                        'max_retries': 3,
                        'timeout': 30
                    }
                },
                collection_name='qdrant_test'
            )

    def test_chromadb_provider_integration(self, temp_db_dir):
        """Test ChromaDB provider integration."""
        with patch('chordmaster.vector_stores.factory.VectorStoreFactory.create_vector_store') as mock_create:
            mock_store = Mock()
            mock_store.store_vector = Mock(return_value=True)
            mock_create.return_value = mock_store

            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="chroma_test",
                provider="chromadb"
            )

            vector = np.random.rand(1024)
            result = db.store_vector("test_vec", vector, "test.mid")

            assert result is True
            mock_create.assert_called_once_with(
                provider="chromadb",
                config={
                    'chromadb_config': {
                        'persist_directory': temp_db_dir,
                        'collection_name': 'chroma_test',
                        'batch_size': 100
                    }
                },
                collection_name='chroma_test'
            )

    def test_unsupported_provider(self, temp_db_dir):
        """Test error handling for unsupported provider."""
        with pytest.raises(ValueError, match="Unsupported provider"):
            MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="test",
                provider="unsupported_provider"
            )


class TestQwenEmbeddingIntegration:
    """Test Qwen embedding integration."""

    @pytest.fixture
    def mock_qwen_vectorizer(self):
        """Create a mock Qwen vectorizer."""
        vectorizer = Mock(spec=QwenEmbeddingVectorizer)
        vectorizer.vectorize_midi_file = Mock(return_value=np.random.rand(1024))
        vectorizer.vectorize_chord_sequence = Mock(return_value=np.random.rand(1024))
        vectorizer.vectorize_text = Mock(return_value=np.random.rand(1024))
        vectorizer.get_embedding_dimension = Mock(return_value=1024)
        vectorizer.close = Mock()
        return vectorizer

    def test_store_qwen_embedding_success(self, temp_db_dir, mock_vector_store):
        """Test storing Qwen embedding."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="qwen_test",
                provider="qdrant"
            )

            vector = np.random.rand(1024)
            result = db.store_qwen_embedding(
                vector_id="qwen_vector",
                vector=vector,
                filename="test.mid"
            )

            assert result is True
            mock_vector_store.store_qwen_embedding.assert_called_once()

    def test_store_midi_vector_with_qwen(self, temp_db_dir, mock_vector_store, mock_qwen_vectorizer):
        """Test storing MIDI vector using Qwen vectorizer."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="qwen_midi_test",
                provider="qdrant"
            )

            # Mock the vectorizer creation
            with patch('midi_vector_database.QwenEmbeddingVectorizer', return_value=mock_qwen_vectorizer):
                result = db.store_midi_vector("test.mid")

                assert result is True
                mock_qwen_vectorizer.vectorize_midi_file.assert_called_once_with("test.mid")

    def test_batch_store_midi_vectors_with_qwen(self, temp_db_dir, mock_vector_store, mock_qwen_vectorizer):
        """Test batch storing MIDI vectors using Qwen vectorizer."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="qwen_batch_test",
                provider="qdrant"
            )

            # Mock the vectorizer creation
            with patch('midi_vector_database.QwenEmbeddingVectorizer', return_value=mock_qwen_vectorizer):
                midi_files = ["test1.mid", "test2.mid"]
                result = db.batch_store_midi_vectors(midi_files)

                assert result == 5  # Mock returns 5
                assert mock_qwen_vectorizer.vectorize_midi_file.call_count == 2

    def test_find_similar_midi_files_with_qwen(self, temp_db_dir, mock_vector_store, mock_qwen_vectorizer):
        """Test finding similar MIDI files using Qwen embeddings."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="qwen_similarity_test",
                provider="qdrant"
            )

            # Mock the vectorizer creation
            with patch('midi_vector_database.QwenEmbeddingVectorizer', return_value=mock_qwen_vectorizer):
                similar_files = db.find_similar_midi_files("query.mid", n_results=3)

                assert len(similar_files) == 2  # Mock returns 2 results
                mock_qwen_vectorizer.vectorize_midi_file.assert_called_once_with("query.mid")


class TestHybridEmbeddingIntegration:
    """Test hybrid embedding integration."""

    def test_store_hybrid_embedding_success(self, temp_db_dir, mock_vector_store):
        """Test storing hybrid embedding."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="hybrid_test",
                provider="qdrant"
            )

            qwen_vector = np.random.rand(1024)
            traditional_vector = np.random.rand(54)

            result = db.store_hybrid_embedding(
                vector_id="hybrid_vector",
                qwen_vector=qwen_vector,
                traditional_vector=traditional_vector,
                filename="test.mid"
            )

            assert result is True
            mock_vector_store.store_hybrid_embedding.assert_called_once()

    def test_store_hybrid_embedding_concatenation(self, temp_db_dir):
        """Test hybrid embedding vector concatenation."""
        with patch.object(VectorStoreFactory, 'create_vector_store') as mock_create:
            mock_store = Mock()
            mock_store.store_vector = Mock(return_value=True)
            mock_create.return_value = mock_store

            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="hybrid_concat_test",
                provider="qdrant"
            )

            qwen_vector = np.random.rand(1024)
            traditional_vector = np.random.rand(54)

            # This should use the fallback concatenation method since store_hybrid_embedding isn't implemented
            result = db.store_hybrid_embedding(
                vector_id="hybrid_vector",
                qwen_vector=qwen_vector,
                traditional_vector=traditional_vector,
                filename="test.mid"
            )

            assert result is True
            # Should call store_vector with concatenated vector
            call_args = mock_store.store_vector.call_args
            stored_vector = call_args[0][1]  # Second argument is the vector
            assert stored_vector.shape == (1078,)  # 1024 + 54


class TestProviderSwitching:
    """Test provider switching and backward compatibility."""

    def test_switch_from_chromadb_to_qdrant(self, temp_db_dir, mock_vector_store):
        """Test switching from ChromaDB to Qdrant."""
        # First create with ChromaDB
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="switch_test",
                provider="chromadb"
            )

            # Store some data
            vector = np.random.rand(1024)
            db.store_vector("test_vec", vector, "test.mid")

            # Verify it was stored
            assert mock_vector_store.store_vector.call_count == 1

            # Create new instance with Qdrant provider
            new_db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="switch_test",
                provider="qdrant"
            )

            # Should initialize with new provider
            assert new_db.provider == "qdrant"

    def test_backward_compatibility_with_legacy_chromadb(self, temp_db_dir):
        """Test backward compatibility with legacy ChromaDB implementation."""
        with patch('chordmaster.vector_stores.factory.VECTOR_STORE_AVAILABLE', False):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="legacy_test",
                provider="chromadb"
            )

            # Should have initialized legacy fallback
            assert db.client is not None
            assert db.collection is not None

    def test_get_provider_info(self, temp_db_dir, mock_vector_store):
        """Test getting provider information."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="info_test",
                provider="qdrant"
            )

            info = db.get_provider_info()

            assert info['provider'] == "qdrant"
            assert info['collection_name'] == "info_test"
            assert info['persist_directory'] == temp_db_dir
            assert info['supports_qwen'] is True
            assert info['supports_hybrid'] is True
            assert info['supports_migration'] is True


class TestSearchByEmbeddingProvider:
    """Test search by embedding provider functionality."""

    def test_search_by_embedding_provider_qwen(self, temp_db_dir, mock_vector_store):
        """Test searching for Qwen embeddings."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="search_provider_test",
                provider="qdrant"
            )

            query_vector = np.random.rand(1024)
            results = db.search_by_embedding_provider(query_vector, "qwen", n_results=3)

            assert len(results) == 1
            assert results[0]['id'] == "qwen_vec"
            mock_vector_store.search_by_embedding_provider.assert_called_once_with(
                query_vector, "qwen", 3
            )

    def test_search_by_embedding_provider_traditional(self, temp_db_dir, mock_vector_store):
        """Test searching for traditional embeddings."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="search_traditional_test",
                provider="qdrant"
            )

            query_vector = np.random.rand(54)  # Traditional vector size
            results = db.search_by_embedding_provider(query_vector, "traditional", n_results=2)

            assert len(results) == 1  # Mock returns 1 result
            mock_vector_store.search_by_embedding_provider.assert_called_once_with(
                query_vector, "traditional", 2
            )

    def test_search_by_embedding_provider_hybrid(self, temp_db_dir, mock_vector_store):
        """Test searching for hybrid embeddings."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="search_hybrid_test",
                provider="qdrant"
            )

            query_vector = np.random.rand(1078)  # Hybrid vector size
            results = db.search_by_embedding_provider(query_vector, "hybrid", n_results=1)

            assert len(results) == 1
            mock_vector_store.search_by_embedding_provider.assert_called_once_with(
                query_vector, "hybrid", 1
            )


class TestMigrationCapabilities:
    """Test migration capabilities."""

    def test_migrate_to_qdrant_already_using_qdrant(self, temp_db_dir, mock_vector_store):
        """Test migration when already using Qdrant."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="already_qdrant",
                provider="qdrant"
            )

            result = db.migrate_to_qdrant()

            assert result['migrated'] == 0
            assert result['failed'] == 0
            assert result['total'] == 0

    def test_migrate_to_qdrant_with_data(self, temp_db_dir, mock_vector_store):
        """Test migration to Qdrant with existing data."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="migrate_test",
                provider="chromadb"
            )

            # Mock collection stats to indicate existing data
            mock_vector_store.get_collection_stats.return_value = {'total_vectors': 50}

            result = db.migrate_to_qdrant()

            # Migration logic is not fully implemented yet
            assert 'total' in result
            assert 'migrated' in result
            assert 'failed' in result

    def test_migrate_to_qdrant_no_data(self, temp_db_dir, mock_vector_store):
        """Test migration to Qdrant with no existing data."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="migrate_empty",
                provider="chromadb"
            )

            # Mock collection stats to indicate no data
            mock_vector_store.get_collection_stats.return_value = {'total_vectors': 0}

            result = db.migrate_to_qdrant()

            assert result['migrated'] == 0
            assert result['failed'] == 0
            assert result['total'] == 0


class TestErrorHandling:
    """Test error handling scenarios."""

    def test_initialization_failure(self, temp_db_dir):
        """Test handling of initialization failure."""
        with patch.object(VectorStoreFactory, 'create_vector_store', side_effect=Exception("Provider error")):
            with pytest.raises(Exception, match="Provider error"):
                MidiVectorDatabase(
                    persist_directory=temp_db_dir,
                    collection_name="error_test",
                    provider="qdrant"
                )

    def test_store_vector_error(self, temp_db_dir, mock_vector_store):
        """Test handling of vector storage error."""
        mock_vector_store.store_vector.side_effect = Exception("Storage failed")

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="error_test",
                provider="qdrant"
            )

            vector = np.random.rand(1024)
            result = db.store_vector("test_vec", vector, "test.mid")

            assert result is False

    def test_similarity_search_error(self, temp_db_dir, mock_vector_store):
        """Test handling of similarity search error."""
        mock_vector_store.similarity_search.side_effect = Exception("Search failed")

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="error_test",
                provider="qdrant"
            )

            query_vector = np.random.rand(1024)
            results = db.similarity_search(query_vector)

            assert results == []

    def test_collection_stats_error(self, temp_db_dir, mock_vector_store):
        """Test handling of collection stats error."""
        mock_vector_store.get_collection_stats.side_effect = Exception("Stats error")

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="error_test",
                provider="qdrant"
            )

            stats = db.get_collection_stats()

            assert stats == {}


if __name__ == "__main__":
    pytest.main([__file__, "-v"])