"""
Comprehensive tests for Qwen embedding integration.

Tests QwenEmbeddingVectorizer with mock API responses, OpenAI-compatible client,
embedding processing pipeline for MIDI files, batch processing, error handling,
and configuration validation.
"""

import pytest
import numpy as np
import asyncio
from unittest.mock import Mock, patch, MagicMock, AsyncMock
from pathlib import Path
from typing import Dict, List, Any

# Import components to test
from chordmaster.vectorizers.qwen_vectorizer import (
    QwenEmbeddingVectorizer, QwenVectorizerConfig,
    SimilaritySearch, create_qwen_vectorizer
)
from chordmaster.embeddings.openai_client import (
    EmbeddingRequest, EmbeddingError
)
from chordmaster.embeddings.pipeline import (
    ProcessedText, TextPreprocessorConfig
)


class TestQwenVectorizerConfig:
    """Test QwenVectorizerConfig validation and defaults."""

    def test_default_config_creation(self):
        """Test that default configuration is created correctly."""
        config = QwenVectorizerConfig()
        assert config.base_url == "http://127.0.0.1:11434/v1"
        assert config.model == "Qwen/Qwen3-Embedding-0.6B"
        assert config.embedding_dim == 1024
        assert config.batch_size == 10
        assert config.max_sequence_length == 512
        assert config.normalize_vectors is True
        assert config.retry_on_failure is True

    def test_custom_config_creation(self):
        """Test configuration with custom values."""
        config = QwenVectorizerConfig(
            base_url="http://localhost:8000/v1",
            model="Qwen/Qwen2-7B",
            embedding_dim=1536,
            batch_size=5,
            timeout=120.0,
            normalize_vectors=False
        )
        assert config.base_url == "http://localhost:8000/v1"
        assert config.model == "Qwen/Qwen2-7B"
        assert config.embedding_dim == 1536
        assert config.batch_size == 5
        assert config.timeout == 120.0
        assert config.normalize_vectors is False

    def test_config_validation(self):
        """Test configuration validation."""
        # Valid config should work
        config = QwenVectorizerConfig()
        assert config.embedding_dim > 0

        # Invalid embedding dimension should raise error
        with pytest.raises(ValueError):
            QwenVectorizerConfig(embedding_dim=-1)


class TestQwenEmbeddingVectorizer:
    """Test QwenEmbeddingVectorizer core functionality."""

    @pytest.fixture
    def mock_client(self):
        """Create a mock OpenAI client."""
        client = Mock()
        client.close = Mock()
        client.aclose = AsyncMock()
        return client

    @pytest.fixture
    def mock_text_processor(self):
        """Create a mock text processor."""
        processor = Mock()
        processor.midi_processor.preprocess_midi_file = Mock(return_value=ProcessedText(text="test chord progression"))
        processor.chord_processor.preprocess_chord_sequence = Mock(return_value=ProcessedText(text="test chord sequence"))
        return processor

    @pytest.fixture
    def mock_midi_parser(self):
        """Create a mock MIDI parser."""
        return Mock()

    @pytest.fixture
    def vectorizer(self, mock_client, mock_text_processor, mock_midi_parser):
        """Create a vectorizer with mocked dependencies."""
        with patch('chordmaster.vectorizers.qwen_vectorizer.create_qwen_client', return_value=mock_client), \
             patch('chordmaster.vectorizers.qwen_vectorizer.BatchTextProcessor', return_value=mock_text_processor), \
             patch('chordmaster.vectorizers.qwen_vectorizer.MidiChordParser', return_value=mock_midi_parser):

            vectorizer = QwenEmbeddingVectorizer()
            return vectorizer

    def test_vectorizer_initialization(self, vectorizer):
        """Test vectorizer initialization with mocked components."""
        assert vectorizer.config is not None
        assert vectorizer._client is not None
        assert vectorizer._text_processor is not None
        assert vectorizer._midi_parser is not None

    def test_vectorize_text_success(self, vectorizer, mock_client):
        """Test successful text vectorization."""
        # Mock successful embedding response
        mock_response = Mock()
        mock_response.data = [Mock()]
        mock_response.data[0].embedding = np.random.rand(1024).tolist()
        mock_client.embed.return_value = mock_response

        text = "This is a test chord progression"
        result = vectorizer.vectorize_text(text)

        assert isinstance(result, np.ndarray)
        assert result.shape == (1024,)
        assert np.linalg.norm(result) > 0  # Should be normalized
        mock_client.embed.assert_called_once()

    def test_vectorize_text_normalization_disabled(self, mock_client):
        """Test text vectorization without normalization."""
        with patch('chordmaster.vectorizers.qwen_vectorizer.create_qwen_client', return_value=mock_client), \
             patch('chordmaster.vectorizers.qwen_vectorizer.BatchTextProcessor'), \
             patch('chordmaster.vectorizers.qwen_vectorizer.MidiChordParser'):

            config = QwenVectorizerConfig(normalize_vectors=False)
            vectorizer = QwenEmbeddingVectorizer(config)

            # Mock successful embedding response
            mock_response = Mock()
            mock_response.data = [Mock()]
            mock_response.data[0].embedding = np.random.rand(1024).tolist()
            mock_client.embed.return_value = mock_response

            text = "Test text"
            result = vectorizer.vectorize_text(text)

            assert isinstance(result, np.ndarray)
            assert result.shape == (1024,)

    def test_vectorize_text_empty_input(self, vectorizer, mock_client):
        """Test vectorization of empty input."""
        result = vectorizer.vectorize_text("")
        assert isinstance(result, np.ndarray)
        assert result.shape == (1024,)
        assert np.all(result == 0)  # Should return zero vector
        mock_client.embed.assert_not_called()

    def test_vectorize_text_api_error(self, vectorizer, mock_client):
        """Test handling of API errors."""
        mock_client.embed.side_effect = EmbeddingError("API Error")

        with pytest.raises(EmbeddingError, match="API Error"):
            vectorizer.vectorize_text("test")

    def test_vectorize_text_retry_logic(self, vectorizer, mock_client):
        """Test retry logic for failed requests."""
        # Mock failed then successful response
        mock_response = Mock()
        mock_response.data = [Mock()]
        mock_response.data[0].embedding = np.random.rand(1024).tolist()

        mock_client.embed.side_effect = [EmbeddingError("Retry error"), mock_response]

        result = vectorizer.vectorize_text("test")
        assert isinstance(result, np.ndarray)
        assert mock_client.embed.call_count == 2

    def test_vectorize_text_max_retries_exceeded(self, vectorizer, mock_client):
        """Test that retries are limited."""
        mock_client.embed.side_effect = EmbeddingError("Persistent error")

        with pytest.raises(EmbeddingError, match="Failed after 5 attempts"):
            vectorizer.vectorize_text("test")

        assert mock_client.embed.call_count == 5

    def test_batch_vectorize_texts_async(self, vectorizer, mock_client):
        """Test async batch vectorization."""
        # Mock async response
        async def mock_embed_async(requests):
            mock_response = Mock()
            mock_response.data = [Mock()]
            mock_response.data[0].embedding = np.random.rand(1024).tolist()
            return [mock_response] * len(requests)

        mock_client.embed_batch_async = mock_embed_async

        texts = ["text1", "text2", "text3"]
        result = asyncio.run(vectorizer.batch_vectorize_async(texts))

        assert len(result) == 3
        assert all(isinstance(vec, np.ndarray) for vec in result)
        assert all(vec.shape == (1024,) for vec in result)

    def test_get_embedding_dimension(self, vectorizer):
        """Test getting embedding dimension."""
        assert vectorizer.get_embedding_dimension() == 1024

    def test_get_model_info(self, vectorizer):
        """Test getting model information."""
        info = vectorizer.get_model_info()
        assert info['model'] == "Qwen/Qwen3-Embedding-0.6B"
        assert info['dimension'] == 1024
        assert info['max_sequence_length'] == 512

    def test_close_client(self, vectorizer, mock_client):
        """Test closing the client."""
        vectorizer.close()
        mock_client.close.assert_called_once()


class TestSimilaritySearch:
    """Test SimilaritySearch functionality."""

    @pytest.fixture
    def mock_vectorizer(self):
        """Create a mock vectorizer."""
        vectorizer = Mock()
        vectorizer.vectorize_midi_file = Mock(return_value=np.random.rand(1024))
        vectorizer.vectorize_chord_sequence = Mock(return_value=np.random.rand(1024))
        return vectorizer

    @pytest.fixture
    def similarity_search(self, mock_vectorizer):
        """Create similarity search with mocked vectorizer."""
        return SimilaritySearch(mock_vectorizer)

    def test_cosine_similarity_identical(self):
        """Test cosine similarity of identical vectors."""
        vectorizer = QwenEmbeddingVectorizer()
        vec1 = np.array([1.0, 0.0, 0.0])
        vec2 = np.array([1.0, 0.0, 0.0])

        similarity = vectorizer._SimilaritySearch__class__().cosine_similarity(vec1, vec2)
        assert abs(similarity - 1.0) < 1e-6

    def test_cosine_similarity_orthogonal(self):
        """Test cosine similarity of orthogonal vectors."""
        vectorizer = QwenEmbeddingVectorizer()
        vec1 = np.array([1.0, 0.0, 0.0])
        vec2 = np.array([0.0, 1.0, 0.0])

        similarity = vectorizer._SimilaritySearch__class__().cosine_similarity(vec1, vec2)
        assert abs(similarity - 0.0) < 1e-6

    def test_cosine_similarity_zero_vector(self):
        """Test cosine similarity with zero vector."""
        vectorizer = QwenEmbeddingVectorizer()
        vec1 = np.array([1.0, 0.0, 0.0])
        vec2 = np.array([0.0, 0.0, 0.0])

        similarity = vectorizer._SimilaritySearch__class__().cosine_similarity(vec1, vec2)
        assert similarity == 0.0

    def test_find_similar_midi_files(self, similarity_search, mock_vectorizer):
        """Test finding similar MIDI files."""
        mock_vectorizer.vectorize_midi_file.side_effect = [
            np.array([1.0, 0.0, 0.0]),  # Query
            np.array([0.9, 0.1, 0.0]),  # Similar
            np.array([0.1, 0.9, 0.0]),  # Different
        ]

        midi_files = ["file1.mid", "file2.mid", "file3.mid"]
        similar = similarity_search.find_similar_midi_files(midi_files, "query.mid", threshold=0.8)

        assert len(similar) == 1
        assert similar[0][0] == "file2.mid"

    def test_find_similar_chord_sequences(self, similarity_search, mock_vectorizer):
        """Test finding similar chord sequences."""
        mock_vectorizer.vectorize_chord_sequence.side_effect = [
            np.array([1.0, 0.0, 0.0]),  # Query
            np.array([0.9, 0.1, 0.0]),  # Similar
            np.array([0.1, 0.9, 0.0]),  # Different
        ]

        chord_sequences = [[], [], []]
        similar = similarity_search.find_similar_chord_sequences(chord_sequences, [], threshold=0.8)

        assert len(similar) == 1
        assert similar[0][0] == 1


class TestCreateQwenVectorizer:
    """Test the create_qwen_vectorizer convenience function."""

    def test_create_with_default_config(self):
        """Test creating vectorizer with default config."""
        with patch('chordmaster.vectorizers.qwen_vectorizer.QwenEmbeddingVectorizer') as mock_class:
            vectorizer = create_qwen_vectorizer()
            mock_class.assert_called_once()
            assert vectorizer is not None

    def test_create_with_custom_config(self):
        """Test creating vectorizer with custom config."""
        config = {
            'base_url': 'http://localhost:8000/v1',
            'model': 'Qwen/Qwen2-7B',
            'embedding_dim': 1536
        }

        with patch('chordmaster.vectorizers.qwen_vectorizer.QwenEmbeddingVectorizer') as mock_class:
            vectorizer = create_qwen_vectorizer(config)
            mock_class.assert_called_once()
            assert vectorizer is not None


class TestErrorHandling:
    """Test comprehensive error handling scenarios."""

    def test_invalid_midi_file_path(self):
        """Test handling of invalid MIDI file path."""
        vectorizer = QwenEmbeddingVectorizer()

        with patch.object(vectorizer, '_generate_embedding', return_value=np.random.rand(1024)):
            with pytest.raises(EmbeddingError, match="MIDI file not found"):
                vectorizer.vectorize_midi_file("nonexistent.mid")

    def test_midi_preprocessing_failure(self):
        """Test handling of MIDI preprocessing failure."""
        vectorizer = QwenEmbeddingVectorizer()

        with patch.object(vectorizer._text_processor.midi_processor, 'preprocess_midi_file',
                         return_value=ProcessedText(text="Error: Failed to parse")):
            with pytest.raises(EmbeddingError, match="Failed to preprocess MIDI file"):
                vectorizer.vectorize_midi_file("test.mid")

    def test_network_timeout_handling(self):
        """Test handling of network timeouts."""
        vectorizer = QwenEmbeddingVectorizer()

        # Mock client to raise timeout error
        vectorizer._client.embed.side_effect = EmbeddingError("Request timeout")

        with pytest.raises(EmbeddingError, match="Request timeout"):
            vectorizer.vectorize_text("test")

    def test_invalid_embedding_response(self):
        """Test handling of invalid embedding response."""
        vectorizer = QwenEmbeddingVectorizer()

        # Mock empty response
        mock_response = Mock()
        mock_response.data = []
        vectorizer._client.embed.return_value = mock_response

        with pytest.raises(EmbeddingError, match="No embedding data returned"):
            vectorizer.vectorize_text("test")

    def test_dimension_mismatch_handling(self):
        """Test handling of embedding dimension mismatch."""
        vectorizer = QwenEmbeddingVectorizer()

        # Mock response with wrong dimension
        mock_response = Mock()
        mock_response.data = [Mock()]
        mock_response.data[0].embedding = np.random.rand(768).tolist()  # Wrong dimension
        vectorizer._client.embed.return_value = mock_response

        # Should not raise error, just log warning
        result = vectorizer.vectorize_text("test")
        assert result.shape == (768,)  # Should use actual dimension


class TestBatchProcessing:
    """Test batch processing functionality."""

    def test_batch_vectorize_midi_files(self):
        """Test batch MIDI file vectorization."""
        vectorizer = QwenEmbeddingVectorizer()

        with patch.object(vectorizer, 'vectorize_midi_file') as mock_vectorize:
            mock_vectorize.side_effect = [
                np.random.rand(1024),
                EmbeddingError("File not found"),
                np.random.rand(1024)
            ]

            midi_files = ["file1.mid", "file2.mid", "file3.mid"]
            results = vectorizer.batch_vectorize_midi_files(midi_files)

            assert len(results) == 3
            assert isinstance(results[0], np.ndarray)
            assert np.all(results[1] == 0)  # Zero vector for failed file
            assert isinstance(results[2], np.ndarray)

    def test_batch_vectorize_chord_sequences(self):
        """Test batch chord sequence vectorization."""
        vectorizer = QwenEmbeddingVectorizer()

        with patch.object(vectorizer, 'vectorize_chord_sequence') as mock_vectorize:
            mock_vectorize.side_effect = [
                np.random.rand(1024),
                np.random.rand(1024),
                EmbeddingError("Processing failed")
            ]

            chord_sequences = [[], [], []]
            results = vectorizer.batch_vectorize_chord_sequences(chord_sequences)

            assert len(results) == 3
            assert isinstance(results[0], np.ndarray)
            assert isinstance(results[1], np.ndarray)
            assert np.all(results[2] == 0)  # Zero vector for failed sequence

    def test_batch_processing_with_different_contexts(self):
        """Test batch processing with different contexts."""
        vectorizer = QwenEmbeddingVectorizer()

        with patch.object(vectorizer, 'vectorize_chord_sequence') as mock_vectorize:
            mock_vectorize.return_value = np.random.rand(1024)

            chord_sequences = [[], []]
            contexts = [{"tempo": 120}, {"tempo": 90, "key": "C"}]

            results = vectorizer.batch_vectorize_chord_sequences(chord_sequences, contexts)
            assert len(results) == 2
            assert mock_vectorize.call_count == 2


class TestConfigurationValidation:
    """Test configuration loading and validation."""

    def test_config_from_dict(self):
        """Test creating config from dictionary."""
        config_dict = {
            'base_url': 'http://localhost:8000/v1',
            'model': 'Qwen/Qwen2-7B',
            'embedding_dim': 1536,
            'batch_size': 5,
            'timeout': 120.0
        }

        config = QwenVectorizerConfig(**config_dict)
        assert config.base_url == 'http://localhost:8000/v1'
        assert config.model == 'Qwen/Qwen2-7B'
        assert config.embedding_dim == 1536
        assert config.batch_size == 5
        assert config.timeout == 120.0

    def test_invalid_config_values(self):
        """Test validation of invalid configuration values."""
        with pytest.raises(ValueError):
            QwenVectorizerConfig(timeout=-1.0)

        with pytest.raises(ValueError):
            QwenVectorizerConfig(max_retries=-1)

        with pytest.raises(ValueError):
            QwenVectorizerConfig(batch_size=0)

    def test_config_equality(self):
        """Test configuration equality comparison."""
        config1 = QwenVectorizerConfig(base_url="http://localhost:8000/v1")
        config2 = QwenVectorizerConfig(base_url="http://localhost:8000/v1")
        config3 = QwenVectorizerConfig(base_url="http://localhost:9000/v1")

        assert config1 == config2
        assert config1 != config3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])