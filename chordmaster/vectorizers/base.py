"""
Vectorizer Base Interface

Defines the base interface for all vectorizers in the ChordMaster system.
"""

import abc
from typing import Any, Union
from pathlib import Path
import numpy as np


class VectorizerInterface(abc.ABC):
    """
    Base interface for all vectorizers.

    All vectorizers must implement this interface to ensure consistent
    behavior across different vectorization approaches.
    """

    @abc.abstractmethod
    def vectorize_midi_file(self, midi_file: Union[str, Path]) -> np.ndarray:
        """
        Generate embedding vector for a MIDI file.

        Args:
            midi_file: Path to MIDI file

        Returns:
            Embedding vector as numpy array
        """
        pass

    @abc.abstractmethod
    def vectorize_chord_sequence(self, chords: Any) -> np.ndarray:
        """
        Generate embedding vector for a chord sequence.

        Args:
            chords: Chord sequence (implementation specific format)

        Returns:
            Embedding vector as numpy array
        """
        pass

    @abc.abstractmethod
    def vectorize_text(self, text: str, metadata: Any = None) -> np.ndarray:
        """
        Generate embedding vector for text.

        Args:
            text: Input text
            metadata: Optional metadata

        Returns:
            Embedding vector as numpy array
        """
        pass

    @abc.abstractmethod
    def get_embedding_dimension(self) -> int:
        """
        Get the dimensionality of embedding vectors.

        Returns:
            Embedding dimension
        """
        pass

    @abc.abstractmethod
    def get_model_info(self) -> dict:
        """
        Get information about the vectorizer model.

        Returns:
            Dictionary with model information
        """
        pass


class SimilaritySearchInterface(abc.ABC):
    """
    Interface for similarity search functionality.
    """

    @abc.abstractmethod
    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two vectors.

        Args:
            vec1: First vector
            vec2: Second vector

        Returns:
            Similarity score (0-1)
        """
        pass

    @abc.abstractmethod
    def find_similar_midi_files(self, midi_files: list, query_file: Union[str, Path],
                               threshold: float = 0.7) -> list:
        """
        Find MIDI files similar to query file.

        Args:
            midi_files: List of MIDI files to search
            query_file: Query MIDI file
            threshold: Similarity threshold

        Returns:
            List of (filename, similarity_score) tuples
        """
        pass

    @abc.abstractmethod
    def find_similar_chord_sequences(self, chord_sequences: list, query_sequence: Any,
                                   threshold: float = 0.7) -> list:
        """
        Find chord sequences similar to query sequence.

        Args:
            chord_sequences: List of chord sequences to search
            query_sequence: Query chord sequence
            threshold: Similarity threshold

        Returns:
            List of (index, similarity_score) tuples
        """
        pass