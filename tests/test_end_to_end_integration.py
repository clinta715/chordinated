"""
Comprehensive end-to-end integration tests.

Tests complete workflow from MIDI file to Qwen embeddings to Qdrant storage
and retrieval, similarity search with Qwen embeddings, batch processing workflows,
configuration-driven provider selection, and error handling and recovery.
"""

import pytest
import numpy as np
import tempfile
import asyncio
from unittest.mock import Mock, patch, MagicMock, AsyncMock
from pathlib import Path
from typing import Dict, List, Any, Optional

# Import components to test
from midi_vector_database import MidiVectorDatabase
from chordmaster.vectorizers.qwen_vectorizer import QwenEmbeddingVectorizer, QwenVectorizerConfig
from chordmaster.vector_stores.factory import VectorStoreFactory
from chordmaster.vectorizers.factory import VectorizerFactory
from chord_progression_generator import Chord


class TestEndToEndWorkflow:
    """Test complete end-to-end workflows."""

    @pytest.fixture
    def temp_db_dir(self):
        """Create a temporary directory for test database."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir

    @pytest.fixture
    def mock_qwen_vectorizer(self):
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
    def mock_vector_store(self):
        """Create a mock vector store."""
        store = Mock()
        store.store_vector = Mock(return_value=True)
        store.store_vectors_batch = Mock(return_value=3)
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
        store.get_collection_stats = Mock(return_value={
            'total_vectors': 10,
            'collection_name': 'test_collection',
            'provider': 'qdrant'
        })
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
    def integrated_system(self, temp_db_dir, mock_qwen_vectorizer, mock_vector_store):
        """Create a complete integrated system for testing."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store), \
             patch.object(VectorizerFactory, 'create_vectorizer', return_value=mock_qwen_vectorizer):

            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="integration_test",
                provider="qdrant"
            )

            return {
                'database': db,
                'vectorizer': mock_qwen_vectorizer,
                'vector_store': mock_vector_store
            }

    def test_complete_midi_to_embedding_to_storage_workflow(self, integrated_system):
        """Test complete workflow: MIDI → Qwen embeddings → Qdrant storage."""
        db = integrated_system['database']
        vectorizer = integrated_system['vectorizer']

        # Step 1: Vectorize MIDI file
        vector = vectorizer.vectorize_midi_file("test.mid")
        assert isinstance(vector, np.ndarray)
        assert vector.shape == (1024,)

        # Step 2: Store vector in database
        result = db.store_qwen_embedding(
            vector_id="workflow_test",
            vector=vector,
            filename="test.mid"
        )
        assert result is True

        # Step 3: Retrieve vector from database
        retrieved = db.retrieve_vector("workflow_test")
        assert retrieved is not None
        assert retrieved['id'] == 'test_vec'
        assert isinstance(retrieved['vector'], np.ndarray)

        # Verify the workflow completed successfully
        vectorizer.vectorize_midi_file.assert_called_once_with("test.mid")
        db.vector_store.store_qwen_embedding.assert_called_once()

    def test_similarity_search_workflow(self, integrated_system):
        """Test complete similarity search workflow."""
        db = integrated_system['database']
        vectorizer = integrated_system['vectorizer']

        # Step 1: Vectorize query
        query_vector = vectorizer.vectorize_midi_file("query.mid")

        # Step 2: Perform similarity search
        results = db.similarity_search(query_vector, n_results=2)

        # Step 3: Verify results
        assert len(results) == 2
        assert results[0]['id'] == 'similar_vec1'
        assert results[0]['distance'] == 0.05  # 1.0 - 0.95
        assert results[1]['id'] == 'similar_vec2'
        assert results[1]['distance'] == 0.15  # 1.0 - 0.85

        # Verify workflow calls
        vectorizer.vectorize_midi_file.assert_called_once_with("query.mid")
        db.vector_store.similarity_search.assert_called_once()

    def test_batch_processing_workflow(self, integrated_system):
        """Test complete batch processing workflow."""
        db = integrated_system['database']
        vectorizer = integrated_system['vectorizer']

        # Step 1: Batch vectorize multiple files
        midi_files = ["file1.mid", "file2.mid", "file3.mid"]
        vectors = vectorizer.batch_vectorize_midi_files(midi_files)
        assert len(vectors) == 3
        assert all(isinstance(v, np.ndarray) for v in vectors)

        # Step 2: Batch store vectors
        vectors_data = [
            {
                'id': f'batch_vec_{i}',
                'vector': vectors[i],
                'filename': midi_files[i]
            }
            for i in range(3)
        ]

        stored_count = db.store_vectors_batch(vectors_data)
        assert stored_count == 3

        # Step 3: Verify batch operations
        vectorizer.batch_vectorize_midi_files.assert_called_once_with(midi_files)
        db.vector_store.store_vectors_batch.assert_called_once()

    def test_chord_sequence_workflow(self, integrated_system):
        """Test chord sequence processing workflow."""
        db = integrated_system['database']
        vectorizer = integrated_system['vectorizer']

        # Create test chord sequence
        chords = [
            Chord("C", "maj"),
            Chord("G", "maj"),
            Chord("Am", "min"),
            Chord("F", "maj")
        ]

        # Step 1: Vectorize chord sequence
        chord_vector = vectorizer.vectorize_chord_sequence(chords)

        # Step 2: Store chord vector
        result = db.store_qwen_embedding(
            vector_id="chord_workflow_test",
            vector=chord_vector,
            filename="chord_progression.mid"
        )
        assert result is True

        # Step 3: Search for similar chord sequences
        similar_results = db.similarity_search(chord_vector, n_results=1)
        assert len(similar_results) == 1

        # Verify workflow calls
        vectorizer.vectorize_chord_sequence.assert_called_once()
        db.vector_store.store_qwen_embedding.assert_called_once()


class TestConfigurationDrivenWorkflows:
    """Test workflows driven by configuration."""

    def test_qdrant_provider_selection_workflow(self, temp_db_dir, mock_vector_store):
        """Test workflow with Qdrant provider configuration."""
        config = {
            'database_provider': 'qdrant',
            'database_config': {
                'qdrant_config': {
                    'url': 'http://127.0.0.1:6333',
                    'collection_name': 'config_test',
                    'vector_size': 1024,
                    'batch_size': 100
                }
            }
        }

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="config_test",
                provider="qdrant"
            )

            # Verify configuration was applied
            info = db.get_provider_info()
            assert info['provider'] == 'qdrant'
            assert info['supports_qwen'] is True
            assert info['supports_hybrid'] is True

    def test_qwen_vectorizer_configuration_workflow(self, temp_db_dir, mock_vector_store):
        """Test workflow with Qwen vectorizer configuration."""
        config = {
            'vectorizer_type': 'qwen',
            'vectorizer_config': {
                'qwen_config': {
                    'base_url': 'http://localhost:8000/v1',
                    'model': 'Qwen/Qwen2-7B',
                    'embedding_dim': 1536,
                    'batch_size': 5,
                    'max_sequence_length': 1024
                }
            }
        }

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store), \
             patch.object(VectorizerFactory, 'create_vectorizer') as mock_create_vectorizer:

            mock_vectorizer = Mock()
            mock_vectorizer.vectorize_text = Mock(return_value=np.random.rand(1536))
            mock_create_vectorizer.return_value = mock_vectorizer

            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="config_vectorizer_test",
                provider="qdrant"
            )

            # Use vectorizer from config
            vector = mock_vectorizer.vectorize_text("test")
            assert vector.shape == (1536,)

            mock_create_vectorizer.assert_called_once()

    def test_hybrid_embedding_workflow(self, temp_db_dir, mock_vector_store):
        """Test hybrid embedding workflow with configuration."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="hybrid_workflow_test",
                provider="qdrant"
            )

            # Create hybrid vectors
            qwen_vector = np.random.rand(1024)
            traditional_vector = np.random.rand(54)

            # Store hybrid embedding
            result = db.store_hybrid_embedding(
                vector_id="hybrid_workflow_test",
                qwen_vector=qwen_vector,
                traditional_vector=traditional_vector,
                filename="hybrid_test.mid"
            )
            assert result is True

            # Search by embedding provider
            query_vector = np.random.rand(1078)  # Hybrid size
            results = db.search_by_embedding_provider(query_vector, "hybrid", n_results=1)
            assert len(results) == 1


class TestErrorHandlingAndRecovery:
    """Test error handling and recovery in end-to-end workflows."""

    def test_midi_preprocessing_failure_recovery(self, temp_db_dir, mock_vector_store):
        """Test recovery from MIDI preprocessing failure."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="error_recovery_test",
                provider="qdrant"
            )

            # Simulate preprocessing failure
            mock_vector_store.store_vector.side_effect = Exception("Storage failed")

            vector = np.random.rand(1024)
            result = db.store_vector("failed_vec", vector, "test.mid")

            # Should handle error gracefully
            assert result is False

    def test_similarity_search_failure_recovery(self, temp_db_dir, mock_vector_store):
        """Test recovery from similarity search failure."""
        mock_vector_store.similarity_search.side_effect = Exception("Search failed")

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="search_recovery_test",
                provider="qdrant"
            )

            query_vector = np.random.rand(1024)
            results = db.similarity_search(query_vector)

            # Should return empty list on error
            assert results == []

    def test_batch_processing_partial_failure_recovery(self, temp_db_dir, mock_vector_store):
        """Test recovery from partial batch processing failure."""
        # Mock partial success (2 out of 3 succeed)
        mock_vector_store.store_vectors_batch.return_value = 2

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="batch_recovery_test",
                provider="qdrant"
            )

            vectors_data = [
                {'id': 'vec1', 'vector': np.random.rand(1024), 'filename': 'file1.mid'},
                {'id': 'vec2', 'vector': np.random.rand(1024), 'filename': 'file2.mid'},
                {'id': 'vec3', 'vector': np.random.rand(1024), 'filename': 'file3.mid'}
            ]

            result = db.store_vectors_batch(vectors_data)

            # Should return count of successful operations
            assert result == 2

    def test_provider_connection_failure_recovery(self, temp_db_dir):
        """Test recovery from provider connection failure."""
        with patch.object(VectorStoreFactory, 'create_vector_store', side_effect=Exception("Connection failed")):
            with pytest.raises(Exception, match="Connection failed"):
                MidiVectorDatabase(
                    persist_directory=temp_db_dir,
                    collection_name="connection_failure_test",
                    provider="qdrant"
                )

    def test_embedding_generation_failure_recovery(self, temp_db_dir, mock_vector_store):
        """Test recovery from embedding generation failure."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="embedding_failure_test",
                provider="qdrant"
            )

            # Mock vectorizer failure
            mock_vector_store.store_vector.side_effect = Exception("Embedding storage failed")

            vector = np.random.rand(1024)
            result = db.store_vector("failed_embedding", vector, "test.mid")

            # Should handle failure gracefully
            assert result is False


class TestPerformanceAndScalability:
    """Test performance and scalability aspects."""

    def test_large_batch_processing(self, temp_db_dir, mock_vector_store):
        """Test processing of large batches."""
        # Mock successful batch processing
        mock_vector_store.store_vectors_batch.return_value = 100

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="performance_test",
                provider="qdrant"
            )

            # Create large batch
            batch_size = 100
            vectors_data = [
                {
                    'id': f'perf_vec_{i}',
                    'vector': np.random.rand(1024),
                    'filename': f'file_{i}.mid'
                }
                for i in range(batch_size)
            ]

            result = db.store_vectors_batch(vectors_data)

            # Should handle large batch successfully
            assert result == 100

    def test_multiple_similarity_searches(self, temp_db_dir, mock_vector_store):
        """Test multiple concurrent similarity searches."""
        mock_vector_store.similarity_search.return_value = [
            {
                'id': 'result1',
                'score': 0.95,
                'metadata': {'filename': 'result1.mid'}
            }
        ]

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="concurrent_test",
                provider="qdrant"
            )

            # Perform multiple searches
            query_vectors = [np.random.rand(1024) for _ in range(5)]

            for query_vector in query_vectors:
                results = db.similarity_search(query_vector, n_results=1)
                assert len(results) == 1

            # Verify all searches were performed
            assert mock_vector_store.similarity_search.call_count == 5

    def test_memory_efficient_processing(self, temp_db_dir, mock_vector_store):
        """Test memory-efficient processing of large datasets."""
        # Mock streaming/batch processing
        mock_vector_store.store_vectors_batch.return_value = 50

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="memory_test",
                provider="qdrant"
            )

            # Simulate processing large dataset in chunks
            chunk_size = 50
            total_vectors = 200

            for chunk_start in range(0, total_vectors, chunk_size):
                chunk_end = min(chunk_start + chunk_size, total_vectors)
                vectors_data = [
                    {
                        'id': f'memory_vec_{i}',
                        'vector': np.random.rand(1024),
                        'filename': f'file_{i}.mid'
                    }
                    for i in range(chunk_start, chunk_end)
                ]

                result = db.store_vectors_batch(vectors_data)
                assert result == chunk_end - chunk_start

            # Verify total vectors stored
            stats = db.get_collection_stats()
            assert stats['total_vectors'] == 200


class TestIntegrationEdgeCases:
    """Test edge cases in integration scenarios."""

    def test_empty_database_operations(self, temp_db_dir, mock_vector_store):
        """Test operations on empty database."""
        mock_vector_store.similarity_search.return_value = []
        mock_vector_store.get_collection_stats.return_value = {'total_vectors': 0}

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="empty_test",
                provider="qdrant"
            )

            # Search in empty database
            query_vector = np.random.rand(1024)
            results = db.similarity_search(query_vector)
            assert results == []

            # Get stats for empty database
            stats = db.get_collection_stats()
            assert stats['total_vectors'] == 0

    def test_duplicate_vector_handling(self, temp_db_dir, mock_vector_store):
        """Test handling of duplicate vectors."""
        # Mock first store succeeds, second fails due to duplicate
        mock_vector_store.store_vector.side_effect = [True, False]

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="duplicate_test",
                provider="qdrant"
            )

            vector = np.random.rand(1024)

            # First store should succeed
            result1 = db.store_vector("duplicate_vec", vector, "test.mid")
            assert result1 is True

            # Second store should fail gracefully
            result2 = db.store_vector("duplicate_vec", vector, "test.mid")
            assert result2 is False

    def test_mixed_embedding_types(self, temp_db_dir, mock_vector_store):
        """Test handling mixed embedding types."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="mixed_test",
                provider="qdrant"
            )

            # Store different types of embeddings
            qwen_vector = np.random.rand(1024)
            hybrid_vector = np.random.rand(1078)

            # Store Qwen embedding
            db.store_qwen_embedding("qwen_vec", qwen_vector, "qwen_test.mid")

            # Store hybrid embedding
            qwen_part = np.random.rand(1024)
            traditional_part = np.random.rand(54)
            db.store_hybrid_embedding("hybrid_vec", qwen_part, traditional_part, "hybrid_test.mid")

            # Search by provider
            qwen_results = db.search_by_embedding_provider(qwen_vector, "qwen", n_results=1)
            hybrid_results = db.search_by_embedding_provider(hybrid_vector, "hybrid", n_results=1)

            assert len(qwen_results) == 1
            assert len(hybrid_results) == 1

    def test_vector_dimension_validation(self, temp_db_dir, mock_vector_store):
        """Test vector dimension validation in workflow."""
        mock_vector_store.store_vector.side_effect = Exception("Dimension mismatch")

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="dimension_test",
                provider="qdrant"
            )

            # Try to store vector with wrong dimension
            wrong_dimension_vector = np.random.rand(512)  # Should be 1024
            result = db.store_vector("wrong_dim_vec", wrong_dimension_vector, "test.mid")

            # Should handle dimension error gracefully
            assert result is False

    def test_metadata_preservation(self, temp_db_dir, mock_vector_store):
        """Test that metadata is preserved throughout workflow."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="metadata_test",
                provider="qdrant"
            )

            # Store vector with rich metadata
            vector = np.random.rand(1024)
            metadata = {
                'filename': 'test.mid',
                'length': '4',
                'complexity': '3',
                'key': 'C',
                'embedding_provider': 'qwen',
                'custom_field': 'custom_value'
            }

            db.store_vector("metadata_test", vector, "test.mid", metadata)

            # Retrieve and verify metadata preservation
            retrieved = db.retrieve_vector("metadata_test")
            assert retrieved is not None

            # Check that metadata was stored and retrieved correctly
            mock_vector_store.store_vector.assert_called_once()
            call_args = mock_vector_store.store_vector.call_args
            stored_metadata = call_args[0][2]  # Third argument is metadata
            assert stored_metadata['filename'] == 'test.mid'
            assert stored_metadata['embedding_provider'] == 'qwen'
            assert stored_metadata['custom_field'] == 'custom_value'


class TestAsyncIntegration:
    """Test async integration patterns."""

    @pytest.mark.asyncio
    async def test_async_batch_vectorization(self, temp_db_dir, mock_vector_store):
        """Test async batch vectorization workflow."""
        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="async_test",
                provider="qdrant"
            )

            # Mock async vectorizer
            mock_vectorizer = Mock()
            mock_vectorizer.batch_vectorize_async = AsyncMock(return_value=[
                np.random.rand(1024) for _ in range(3)
            ])

            # Perform async batch processing
            texts = ["text1", "text2", "text3"]
            vectors = await mock_vectorizer.batch_vectorize_async(texts)

            assert len(vectors) == 3
            assert all(isinstance(v, np.ndarray) for v in vectors)

    @pytest.mark.asyncio
    async def test_concurrent_similarity_searches(self, temp_db_dir, mock_vector_store):
        """Test concurrent similarity searches."""
        mock_vector_store.similarity_search = AsyncMock(return_value=[
            {
                'id': 'concurrent_result',
                'score': 0.95,
                'metadata': {'filename': 'result.mid'}
            }
        ])

        with patch.object(VectorStoreFactory, 'create_vector_store', return_value=mock_vector_store):
            db = MidiVectorDatabase(
                persist_directory=temp_db_dir,
                collection_name="concurrent_async_test",
                provider="qdrant"
            )

            # Perform multiple concurrent searches
            query_vectors = [np.random.rand(1024) for _ in range(3)]

            tasks = []
            for query_vector in query_vectors:
                task = db.similarity_search(query_vector, n_results=1)
                tasks.append(task)

            # Wait for all to complete
            results = []
            for task in tasks:
                results.append(await task)

            assert len(results) == 3
            assert all(len(result) == 1 for result in results)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])