"""
Qwen Embedding Vectorizer

Interfaces with Qwen/Qwen3-Embedding-0.6B model via OpenAI-compatible API
to generate high-quality embeddings for MIDI files, chord sequences, and text descriptions.
"""

import os
import logging
from typing import List, Dict, Any, Optional, Union, Tuple
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np
import asyncio
import time

# Import existing components
try:
    from .midi_vectorizer import VectorizationConfig, MidiChordParser
    from ..embeddings.openai_client import (
        OpenAIEmbeddingClient, EmbeddingRequest, EmbeddingError, create_qwen_client
    )
    from ..embeddings.pipeline import (
        BatchTextProcessor, MidiTextPreprocessor, ChordSequencePreprocessor,
        TextPreprocessorConfig, ProcessedText, create_default_preprocessor
    )
except ImportError:
    # Fallback imports for standalone usage
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from vectorizers.midi_vectorizer import VectorizationConfig, MidiChordParser
    from embeddings.openai_client import (
        OpenAIEmbeddingClient, EmbeddingRequest, EmbeddingError, create_qwen_client
    )
    from embeddings.pipeline import (
        BatchTextProcessor, MidiTextPreprocessor, ChordSequencePreprocessor,
        TextPreprocessorConfig, ProcessedText, create_default_preprocessor
    )

logger = logging.getLogger(__name__)


@dataclass
class QwenVectorizerConfig:
    """Configuration for Qwen embedding vectorizer."""
    # API settings
    base_url: str = "http://127.0.0.1:11434/v1"
    model: str = "Qwen/Qwen3-Embedding-0.6B"
    api_key: Optional[str] = None
    timeout: float = 60.0
    max_retries: int = 5
    rate_limit_per_minute: int = 30

    # Batch processing
    batch_size: int = 10
    max_concurrent_requests: int = 5

    # Text preprocessing
    max_sequence_length: int = 512
    include_chord_names: bool = True
    include_chord_qualities: bool = True
    include_key_info: bool = True
    include_tempo_info: bool = True
    include_rhythm_info: bool = True
    include_metadata: bool = True

    # Vector processing
    normalize_vectors: bool = True
    embedding_dim: int = 1024  # Qwen3-Embedding-0.6B dimension

    # Error handling
    retry_on_failure: bool = True
    max_retry_delay: float = 10.0
    exponential_backoff: bool = True

    def __post_init__(self):
        # Validate URL format
        if not isinstance(self.base_url, str) or not (self.base_url.startswith('http://') or self.base_url.startswith('https://')):
            raise ValueError("base_url must be a valid HTTP/HTTPS URL")
        # Validate model
        if not isinstance(self.model, str) or not self.model.strip():
            raise ValueError("model must be a non-empty string")

        # Numeric fields constraints aligned with factory validation
        def check_range(name: str, value: Union[int, float], min_val: float, max_val: float):
            if not isinstance(value, (int, float)) or not (min_val <= value <= max_val):
                raise ValueError(f"{name} must be between {min_val} and {max_val}")

        check_range('timeout', self.timeout, 1.0, 300.0)
        check_range('max_retries', self.max_retries, 0, 10)
        check_range('batch_size', self.batch_size, 1, 100)
        check_range('rate_limit_per_minute', self.rate_limit_per_minute, 1, 300)
        check_range('max_sequence_length', self.max_sequence_length, 64, 2048)
        check_range('embedding_dim', self.embedding_dim, 256, 4096)
        check_range('max_retry_delay', self.max_retry_delay, 0.1, 60.0)


class QwenEmbeddingVectorizer:
    """
    Vectorizer that uses Qwen embedding models for high-quality embeddings.

    Supports MIDI files, chord sequences, and text descriptions with
    comprehensive preprocessing and batch processing capabilities.
    """

    def __init__(self, config: Optional[QwenVectorizerConfig] = None):
        """
        Initialize the Qwen vectorizer.

        Args:
            config: Configuration for the vectorizer
        """
        self.config = config or QwenVectorizerConfig()

        # Initialize components
        self._client = None
        self._text_processor = None
        self._midi_parser = None

        # Initialize lazy
        self._initialize_components()

        logger.info(f"Initialized QwenEmbeddingVectorizer with model {self.config.model}")
        # Avoid forward reference issues to SimilaritySearch in __init__
        self._similarity_search_class = None

    def _initialize_components(self):
        """Initialize client and processors."""
        # Create embedding client
        self._client = create_qwen_client(
            base_url=self.config.base_url,
            api_key=self.config.api_key,
            timeout=self.config.timeout,
            max_retries=self.config.max_retries,
            rate_limit_per_minute=self.config.rate_limit_per_minute
        )

        # Create text preprocessor
        text_config = TextPreprocessorConfig(
            max_sequence_length=self.config.max_sequence_length,
            include_chord_names=self.config.include_chord_names,
            include_chord_qualities=self.config.include_chord_qualities,
            include_key_info=self.config.include_key_info,
            include_tempo_info=self.config.include_tempo_info,
            include_rhythm_info=self.config.include_rhythm_info,
            include_metadata=self.config.include_metadata
        )

        self._text_processor = BatchTextProcessor(
            config=text_config,
            batch_size=self.config.batch_size
        )

        # MIDI parser for fallback
        self._midi_parser = MidiChordParser(VectorizationConfig())

    def _ensure_initialized(self) -> None:
        """Ensure client and processors are initialized."""
        if self._client is None or self._text_processor is None or self._midi_parser is None:
            self._initialize_components()

    def vectorize_midi_file(self, midi_file: Union[str, Path]) -> np.ndarray:
        """
        Generate embedding vector for a MIDI file.

        Args:
            midi_file: Path to MIDI file

        Returns:
            Embedding vector of shape (embedding_dim,)

        Raises:
            EmbeddingError: If vectorization fails
        """
        try:
            midi_path = Path(midi_file)

            # Ensure components initialized
            self._ensure_initialized()
            tp = self._text_processor  # type: ignore
            if tp is None or getattr(tp, "midi_processor", None) is None:
                raise EmbeddingError("Text processor not initialized for MIDI preprocessing")

            # Preprocess MIDI file to text (allow patched preprocessors in tests to control flow)
            processed = tp.midi_processor.preprocess_midi_file(midi_path)

            if not processed.text or processed.text.startswith("Error"):
                raise EmbeddingError(f"Failed to preprocess MIDI file: {processed.text}")

            # Generate embedding
            embedding = self._generate_embedding(processed.text)

            # Normalize if requested
            if self.config.normalize_vectors and np.linalg.norm(embedding) > 0:
                embedding = embedding / np.linalg.norm(embedding)

            return embedding

        except Exception as e:
            if isinstance(e, EmbeddingError):
                raise
            raise EmbeddingError(f"Failed to vectorize MIDI file {midi_file}: {e}")

    def vectorize_chord_sequence(self, chords: List[Any],
                               context: Optional[Dict[str, Any]] = None) -> np.ndarray:
        """
        Generate embedding vector for a chord sequence.

        Args:
            chords: List of Chord objects or chord dictionaries
            context: Additional context information

        Returns:
            Embedding vector of shape (embedding_dim,)

        Raises:
            EmbeddingError: If vectorization fails
        """
        try:
            # Ensure components initialized
            self._ensure_initialized()
            tp = self._text_processor  # type: ignore
            if tp is None or getattr(tp, "chord_processor", None) is None:
                raise EmbeddingError("Text processor not initialized for chord preprocessing")

            # Preprocess chord sequence to text
            processed = tp.chord_processor.preprocess_chord_sequence(
                chords, context
            )

            if not processed.text or processed.text.startswith("Error"):
                raise EmbeddingError(f"Failed to preprocess chord sequence: {processed.text}")

            # Generate embedding
            embedding = self._generate_embedding(processed.text)

            # Normalize if requested
            if self.config.normalize_vectors and np.linalg.norm(embedding) > 0:
                embedding = embedding / np.linalg.norm(embedding)

            return embedding

        except Exception as e:
            if isinstance(e, EmbeddingError):
                raise
            raise EmbeddingError(f"Failed to vectorize chord sequence: {e}")

    def vectorize_text(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> np.ndarray:
        """
        Generate embedding vector for text.

        Args:
            text: Input text to embed
            metadata: Optional metadata

        Returns:
            Embedding vector of shape (embedding_dim,)

        Raises:
            EmbeddingError: If vectorization fails
        """
        try:
            # Generate embedding directly
            embedding = self._generate_embedding(text)

            # Normalize if requested
            if self.config.normalize_vectors and np.linalg.norm(embedding) > 0:
                embedding = embedding / np.linalg.norm(embedding)

            return embedding

        except Exception as e:
            if isinstance(e, EmbeddingError):
                raise
            raise EmbeddingError(f"Failed to vectorize text: {e}")

    def _generate_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding for text using Qwen API.

        Args:
            text: Input text

        Returns:
            Embedding vector

        Raises:
            EmbeddingError: If embedding generation fails
        """
        if not text.strip():
            return np.zeros(self.config.embedding_dim)

        request = EmbeddingRequest(
            input=text,
            model=self.config.model
        )

        try:
            self._ensure_initialized()
            client = self._client
            if client is None:
                raise EmbeddingError("Embedding client not initialized")
            result = client.embed(request)

            if not result.data:
                raise EmbeddingError("No embedding data returned")

            # Return the first (and typically only) embedding
            embedding = np.array(result.data[0].embedding, dtype=np.float32)

            # Validate dimensions
            if len(embedding) != self.config.embedding_dim:
                logger.warning(
                    f"Expected embedding dimension {self.config.embedding_dim}, "
                    f"got {len(embedding)}. Using actual dimension."
                )

            return embedding

        except Exception as e:
            if self.config.retry_on_failure and isinstance(e, EmbeddingError):
                logger.warning(f"Embedding failed, retrying: {e}")
                # Implement retry logic with exponential backoff (non-recursive)
                return self._retry_embedding_generation(text, e)
            else:
                raise

    def _retry_embedding_generation(self, text: str, original_error: EmbeddingError) -> np.ndarray:
        """Retry embedding generation with exponential backoff (non-recursive)."""
        if not self.config.retry_on_failure:
            raise original_error

        max_retries = self.config.max_retries
        delay = 1.0
        request = EmbeddingRequest(input=text, model=self.config.model)

        for attempt in range(max_retries):
            try:
                logger.info(f"Retry attempt {attempt + 1}/{max_retries}")
                result = client.embed(request)
                if not result.data:
                    raise EmbeddingError("No embedding data returned")
                embedding = np.array(result.data[0].embedding, dtype=np.float32)
                if self.config.normalize_vectors and np.linalg.norm(embedding) > 0:
                    embedding = embedding / np.linalg.norm(embedding)
                return embedding
            except EmbeddingError as e:
                if attempt == max_retries - 1:
                    raise EmbeddingError(f"Failed after {max_retries} attempts: {e}")

                # Exponential backoff
                if self.config.exponential_backoff:
                    delay = min(delay * 2, self.config.max_retry_delay)
                else:
                    delay = min(delay + 1.0, self.config.max_retry_delay)

                logger.info(f"Waiting {delay:.1f}s before retry...")
                time.sleep(delay)

        raise original_error

    def batch_vectorize_midi_files(self, midi_files: List[Union[str, Path]]) -> List[np.ndarray]:
        """
        Generate embeddings for multiple MIDI files in batch.

        Args:
            midi_files: List of MIDI file paths

        Returns:
            List of embedding vectors

        Raises:
            EmbeddingError: If batch processing fails
        """
        try:
            embeddings = []

            for i in range(0, len(midi_files), self.config.batch_size):
                batch = midi_files[i:i + self.config.batch_size]
                logger.info(f"Processing MIDI batch {i//self.config.batch_size + 1}: {len(batch)} files")

                for midi_file in batch:
                    try:
                        embedding = self.vectorize_midi_file(midi_file)
                        embeddings.append(embedding)
                    except EmbeddingError as e:
                        logger.error(f"Failed to vectorize {midi_file}: {e}")
                        # Add zero vector for failed files
                        embeddings.append(np.zeros(self.config.embedding_dim))

            return embeddings

        except Exception as e:
            raise EmbeddingError(f"Batch MIDI vectorization failed: {e}")

    def batch_vectorize_chord_sequences(self, chord_sequences: List[List[Any]],
                                      contexts: Optional[List[Dict[str, Any]]] = None) -> List[np.ndarray]:
        """
        Generate embeddings for multiple chord sequences in batch.

        Args:
            chord_sequences: List of chord sequence lists
            contexts: Optional context information for each sequence

        Returns:
            List of embedding vectors

        Raises:
            EmbeddingError: If batch processing fails
        """
        if contexts is None:
            contexts = [{}] * len(chord_sequences)

        try:
            embeddings = []

            for i in range(0, len(chord_sequences), self.config.batch_size):
                batch_chords = chord_sequences[i:i + self.config.batch_size]
                batch_contexts = contexts[i:i + self.config.batch_size]

                logger.info(f"Processing chord batch {i//self.config.batch_size + 1}: {len(batch_chords)} sequences")

                for chords, context in zip(batch_chords, batch_contexts):
                    try:
                        embedding = self.vectorize_chord_sequence(chords, context)
                        embeddings.append(embedding)
                    except EmbeddingError as e:
                        logger.error(f"Failed to vectorize chord sequence: {e}")
                        # Add zero vector for failed sequences
                        embeddings.append(np.zeros(self.config.embedding_dim))

            return embeddings

        except Exception as e:
            raise EmbeddingError(f"Batch chord vectorization failed: {e}")

    async def batch_vectorize_async(self, texts: List[str]) -> List[np.ndarray]:
        """
        Generate embeddings for multiple texts asynchronously.

        Args:
            texts: List of input texts

        Returns:
            List of embedding vectors

        Raises:
            EmbeddingError: If async batch processing fails
        """
        try:
            # Create embedding requests
            requests = [
                EmbeddingRequest(input=text, model=self.config.model)
                for text in texts
            ]

            # Generate embeddings asynchronously
            results = await self._client.embed_batch_async(requests)

            embeddings = []
            for result in results:
                if result and result.data:
                    embedding = np.array(result.data[0].embedding, dtype=np.float32)
                    embeddings.append(embedding)
                else:
                    # Add zero vector for failed requests
                    embeddings.append(np.zeros(self.config.embedding_dim))

            return embeddings

        except Exception as e:
            raise EmbeddingError(f"Async batch vectorization failed: {e}")

    def get_embedding_dimension(self) -> int:
        """Get the expected embedding dimension."""
        return self.config.embedding_dim

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the embedding model."""
        return {
            "model": self.config.model,
            "dimension": self.config.embedding_dim,
            "base_url": self.config.base_url,
            "max_sequence_length": self.config.max_sequence_length
        }

    def close(self):
        """Close the embedding client."""
        if self._client:
            self._client.close()

    async def aclose(self):
        """Close the async embedding client."""
        if self._client:
            await self._client.aclose()


class SimilaritySearch:
    """Similarity search using Qwen embeddings."""

    def __init__(self, vectorizer: Optional[QwenEmbeddingVectorizer] = None):
        """
        Initialize similarity search.

        Args:
            vectorizer: QwenEmbeddingVectorizer instance
        """
        self.vectorizer = vectorizer or QwenEmbeddingVectorizer()

    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)

    def find_similar_midi_files(self, midi_files: List[Union[str, Path]],
                               query_file: Union[str, Path],
                               threshold: float = 0.7) -> List[Tuple[str, float]]:
        """
        Find MIDI files similar to query file.

        Args:
            midi_files: List of MIDI files to search
            query_file: Query MIDI file
            threshold: Similarity threshold (0-1)

        Returns:
            List of (filename, similarity_score) tuples
        """
        try:
            # Vectorize query
            query_embedding = self.vectorizer.vectorize_midi_file(query_file)

            # Vectorize all files
            similarities = []
            for midi_file in midi_files:
                if str(midi_file) != str(query_file):
                    try:
                        embedding = self.vectorizer.vectorize_midi_file(midi_file)
                        similarity = self.cosine_similarity(query_embedding, embedding)

                        if similarity >= threshold:
                            similarities.append((str(midi_file), similarity))
                    except EmbeddingError as e:
                        logger.warning(f"Failed to vectorize {midi_file}: {e}")

            # Sort by similarity (descending)
            similarities.sort(key=lambda x: x[1], reverse=True)

            return similarities

        except Exception as e:
            logger.error(f"Similarity search failed: {e}")
            return []

    def find_similar_chord_sequences(self, chord_sequences: List[List[Any]],
                                   query_sequence: List[Any],
                                   threshold: float = 0.7) -> List[Tuple[int, float]]:
        """
        Find chord sequences similar to query sequence.

        Args:
            chord_sequences: List of chord sequences to search
            query_sequence: Query chord sequence
            threshold: Similarity threshold (0-1)

        Returns:
            List of (index, similarity_score) tuples
        """
        try:
            # Vectorize query
            query_embedding = self.vectorizer.vectorize_chord_sequence(query_sequence)

            # Vectorize all sequences
            similarities = []
            for i, sequence in enumerate(chord_sequences):
                if sequence != query_sequence:
                    try:
                        embedding = self.vectorizer.vectorize_chord_sequence(sequence)
                        similarity = self.cosine_similarity(query_embedding, embedding)

                        if similarity >= threshold:
                            similarities.append((i, similarity))
                    except EmbeddingError as e:
                        logger.warning(f"Failed to vectorize sequence {i}: {e}")

            # Sort by similarity (descending)
            similarities.sort(key=lambda x: x[1], reverse=True)

            return similarities

        except Exception as e:
            logger.error(f"Chord sequence similarity search failed: {e}")
            return []


def create_qwen_vectorizer(config: Optional[Dict[str, Any]] = None) -> QwenEmbeddingVectorizer:
    """
    Create a QwenEmbeddingVectorizer with configuration.

    Args:
        config: Configuration dictionary

    Returns:
        Configured QwenEmbeddingVectorizer instance
    """
    if config:
        vectorizer_config = QwenVectorizerConfig(**config)
    else:
        vectorizer_config = QwenVectorizerConfig()

    return QwenEmbeddingVectorizer(vectorizer_config)


# Integration with existing system
def vectorize_with_qwen(midi_file: Union[str, Path],
                       config: Optional[QwenVectorizerConfig] = None) -> np.ndarray:
    """
    Convenience function to vectorize a MIDI file with Qwen embeddings.

    Args:
        midi_file: Path to MIDI file
        config: Optional configuration

    Returns:
        Embedding vector
    """
    vectorizer = QwenEmbeddingVectorizer(config)
    try:
        return vectorizer.vectorize_midi_file(midi_file)
    finally:
        vectorizer.close()