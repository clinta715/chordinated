"""
Vector Database Abstraction Layer

Provides a unified interface for vector database operations across different
backend implementations (Qdrant, ChromaDB, etc.).
"""

import abc
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """Standardized search result format."""
    id: str
    score: float
    metadata: Dict[str, Any]
    vector: Optional[np.ndarray] = None

    def __post_init__(self):
        """Convert vector to numpy array if provided as list."""
        if self.vector is not None and not isinstance(self.vector, np.ndarray):
            self.vector = np.array(self.vector)


@dataclass
class VectorData:
    """Container for vector data with metadata."""
    id: str
    vector: np.ndarray
    metadata: Dict[str, Any]
    document: Optional[str] = None

    def __post_init__(self):
        """Ensure vector is numpy array."""
        if not isinstance(self.vector, np.ndarray):
            self.vector = np.array(self.vector)


class VectorDatabaseInterface(abc.ABC):
    """
    Abstract base class for vector database operations.

    Provides a unified interface for storing, retrieving, and searching
    vector embeddings across different database backends.
    """

    def __init__(self, collection_name: str = "default"):
        """
        Initialize the vector database interface.

        Args:
            collection_name: Name of the default collection
        """
        self.collection_name = collection_name

    @abc.abstractmethod
    def store_vector(self, vector_id: str, vector: np.ndarray,
                    metadata: Dict[str, Any], document: Optional[str] = None) -> bool:
        """
        Store a single vector with metadata.

        Args:
            vector_id: Unique identifier for the vector
            vector: Vector embedding (numpy array)
            metadata: Associated metadata dictionary
            document: Optional text document

        Returns:
            True if successful, False otherwise
        """
        pass

    @abc.abstractmethod
    def store_vectors_batch(self, vectors_data: List[VectorData]) -> int:
        """
        Store multiple vectors in batch.

        Args:
            vectors_data: List of VectorData objects

        Returns:
            Number of successfully stored vectors
        """
        pass

    @abc.abstractmethod
    def retrieve_vector(self, vector_id: str, include_metadata: bool = True,
                       include_document: bool = False) -> Optional[VectorData]:
        """
        Retrieve a vector by ID.

        Args:
            vector_id: Vector ID to retrieve
            include_metadata: Whether to include metadata
            include_document: Whether to include document

        Returns:
            VectorData object or None if not found
        """
        pass

    @abc.abstractmethod
    def similarity_search(self, query_vector: np.ndarray, n_results: int = 5,
                         metadata_filter: Optional[Dict[str, Any]] = None,
                         include_metadata: bool = True,
                         include_document: bool = False) -> List[SearchResult]:
        """
        Perform similarity search.

        Args:
            query_vector: Query vector (numpy array)
            n_results: Number of results to return
            metadata_filter: Optional metadata filters
            include_metadata: Whether to include metadata in results
            include_document: Whether to include documents in results

        Returns:
            List of SearchResult objects ordered by similarity
        """
        pass

    @abc.abstractmethod
    def delete_vector(self, vector_id: str) -> bool:
        """
        Delete a vector by ID.

        Args:
            vector_id: Vector ID to delete

        Returns:
            True if successful, False otherwise
        """
        pass

    @abc.abstractmethod
    def delete_vectors_batch(self, vector_ids: List[str]) -> int:
        """
        Delete multiple vectors by IDs.

        Args:
            vector_ids: List of vector IDs to delete

        Returns:
            Number of successfully deleted vectors
        """
        pass

    @abc.abstractmethod
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the collection.

        Returns:
            Dictionary with collection statistics
        """
        pass

    @abc.abstractmethod
    def reset_collection(self) -> bool:
        """
        Reset the entire collection (removes all data).

        Returns:
            True if successful, False otherwise
        """
        pass

    @abc.abstractmethod
    def close(self):
        """Close the database connection."""
        pass

    # Convenience methods (default implementations)

    def store_midi_vector(self, midi_file: str, vector: np.ndarray,
                         generation_params: Optional[Dict[str, Any]] = None) -> bool:
        """
        Convenience method to store a MIDI vector with filename-based metadata.

        Args:
            midi_file: Path to MIDI file
            vector: Vector embedding
            generation_params: Optional generation parameters

        Returns:
            True if successful, False otherwise
        """
        # Extract metadata from filename
        metadata = self._extract_midi_metadata(midi_file, generation_params)

        vector_id = Path(midi_file).stem

        return self.store_vector(vector_id, vector, metadata)

    def store_midi_vectors_batch(self, midi_vectors: List[Tuple[str, np.ndarray]],
                                generation_params_list: Optional[List[Dict[str, Any]]] = None) -> int:
        """
        Convenience method to store multiple MIDI vectors.

        Args:
            midi_vectors: List of (midi_file, vector) tuples
            generation_params_list: Optional list of generation parameters

        Returns:
            Number of successfully stored vectors
        """
        vectors_data = []

        for i, (midi_file, vector) in enumerate(midi_vectors):
            # Extract metadata
            gen_params = generation_params_list[i] if generation_params_list else None
            metadata = self._extract_midi_metadata(midi_file, gen_params)

            vectors_data.append(VectorData(
                id=Path(midi_file).stem,
                vector=vector,
                metadata=metadata
            ))

        return self.store_vectors_batch(vectors_data)

    def find_similar_midi_files(self, query_midi_file: str, query_vector: np.ndarray,
                               n_results: int = 5) -> List[SearchResult]:
        """
        Find MIDI files similar to a query.

        Args:
            query_midi_file: Path to query MIDI file
            query_vector: Query vector
            n_results: Number of results to return

        Returns:
            List of similar MIDI files with metadata
        """
        return self.similarity_search(query_vector, n_results=n_results)

    def _extract_midi_metadata(self, midi_file: str,
                              generation_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Extract metadata from MIDI filename and generation parameters.

        Args:
            midi_file: Path to MIDI file
            generation_params: Optional generation parameters

        Returns:
            Dictionary with extracted metadata
        """
        import re

        filename = Path(midi_file).name
        metadata = {"filename": filename}

        # Parse generation parameters from filename
        # Expected format: chord_prog_YYYYMMDD_HHMMSS_L{length}_C{complexity}_K{key}_M{mode}_R{randomness}_{hash}.mid

        # Extract timestamp and hash
        timestamp_match = re.search(r'chord_prog_(\d{8}_\d{6})', filename)
        if timestamp_match:
            metadata["timestamp"] = timestamp_match.group(1)

        hash_match = re.search(r'_([a-f0-9]{6,})\.mid$', filename)
        if hash_match:
            metadata["hash_id"] = hash_match.group(1)

        # Extract parameters using regex
        length_match = re.search(r'_L(\d+)_', filename)
        if length_match:
            metadata["length"] = str(length_match.group(1))

        complexity_match = re.search(r'_C(\d+)_', filename)
        if complexity_match:
            metadata["complexity"] = str(complexity_match.group(1))

        key_match = re.search(r'_K([^_]+)_', filename)
        if key_match:
            metadata["key"] = key_match.group(1)

        mode_match = re.search(r'_M([^_]+)_', filename)
        if mode_match:
            metadata["mode"] = mode_match.group(1)

        randomness_match = re.search(r'_R([\d.]+)_', filename)
        if randomness_match:
            metadata["randomness"] = str(randomness_match.group(1))

        # Add any additional generation parameters
        if generation_params:
            for key, value in generation_params.items():
                if key not in metadata:  # Don't overwrite parsed values
                    metadata[key] = str(value)

        return metadata

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


class VectorDatabaseError(Exception):
    """Base exception for vector database operations."""
    pass


class ConnectionError(VectorDatabaseError):
    """Exception for connection-related errors."""
    pass


class CollectionError(VectorDatabaseError):
    """Exception for collection-related errors."""
    pass


class SearchError(VectorDatabaseError):
    """Exception for search-related errors."""
    pass


class ValidationError(VectorDatabaseError):
    """Exception for validation errors."""
    pass
