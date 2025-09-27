"""
MIDI Vector Database using VectorStore Abstraction Layer

This module provides a vector database implementation for storing and querying
MIDI file vectors with metadata support. Uses the VectorStore abstraction layer
to support multiple database backends (ChromaDB, Qdrant, etc.).
"""

import os
import re
import numpy as np
from typing import List, Dict, Tuple, Optional, Any, Union, Literal
from dataclasses import dataclass, field
from pathlib import Path
import logging

# Import vector store components
try:
    from chordmaster.vector_stores.factory import VectorStoreFactory
    from chordmaster.vector_stores.base import VectorData, SearchResult
    VECTOR_STORE_AVAILABLE = True
except ImportError:
    VECTOR_STORE_AVAILABLE = False

# Import Qwen vectorizer for default operations and testing
try:
    from chordmaster.vectorizers.qwen_vectorizer import QwenEmbeddingVectorizer  # noqa: F401
except Exception:
    QwenEmbeddingVectorizer = None  # type: ignore
logger = logging.getLogger(__name__)


@dataclass
class GenerationParameters:
    """Container for MIDI generation parameters parsed from filename."""
    length: Optional[int] = None
    complexity: Optional[int] = None
    key: Optional[str] = None
    mode: Optional[str] = None
    randomness: Optional[float] = None
    timestamp: Optional[str] = None
    hash_id: Optional[str] = None


class MidiVectorDatabase:
    """
    Vector database for MIDI files using the VectorStore abstraction layer.

    Stores vectors with metadata including filename and generation parameters,
    supports similarity search, and provides persistence across multiple backends.
    """

    def __init__(self, persist_directory: str = "./midi_vectors_db",
                 collection_name: str = "midi_vectors",
                 provider: str = "chromadb"):
        """
        Initialize the MIDI vector database.

        Args:
            persist_directory: Directory to store the database
            collection_name: Name of the collection
            provider: Database provider ('chromadb', 'qdrant', 'hybrid')
        """
        self.persist_directory = Path(persist_directory)
        self.collection_name = collection_name
        self.provider = provider

        # Vector store instance (lazy initialization)
        self.vector_store: Optional[Any] = None

        # Create directory if it doesn't exist
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        # Ensure legacy attributes exist to avoid AttributeError in fallbacks
        self.client: Optional[Any] = None
        self.collection: Optional[Any] = None

        # Initialize vector store
        self._initialize_vector_store()

    def _initialize_vector_store(self):
        """Initialize the vector store using the factory."""
        if not VECTOR_STORE_AVAILABLE:
            logger.error("Vector store components not available. Please install chordmaster.")
            return

        # Build configuration first (propagate unsupported provider errors)
        config = self._create_provider_config()

        try:
            # Create vector store using factory
            self.vector_store = VectorStoreFactory.create_vector_store(
                provider=self.provider,
                config=config,
                collection_name=self.collection_name
            )
            logger.info(f"Initialized vector store with provider '{self.provider}'")
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
            # Propagate connection/creation errors so tests can assert failures
            raise

    def _create_provider_config(self) -> Dict[str, Any]:
        """Create configuration for the selected provider."""
        if self.provider == "chromadb":
            return {
                'chromadb_config': {
                    'persist_directory': str(self.persist_directory),
                    'collection_name': self.collection_name,
                    'batch_size': 100
                }
            }
        elif self.provider == "qdrant":
            return {
                'qdrant_config': {
                    'url': 'http://127.0.0.1:6333',
                    'collection_name': self.collection_name,
                    'vector_size': 1024,  # Default to 1024D for Qwen
                    'batch_size': 100,
                    'max_retries': 3,
                    'timeout': 30
                }
            }
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def _initialize_legacy_fallback(self):
        """Initialize legacy ChromaDB implementation as fallback."""
        try:
            import chromadb
            from chromadb.config import Settings

            self.client = chromadb.PersistentClient(
                path=str(self.persist_directory),
                settings=Settings(allow_reset=True)
            )

            # Get or create collection
            try:
                self.collection = self.client.get_collection(
                    name=self.collection_name
                )
            except Exception:
                # Collection doesn't exist, create it
                self.collection = self.client.create_collection(
                    name=self.collection_name,
                    metadata={"hnsw:space": "cosine"}
                )

            logger.warning("Using legacy ChromaDB implementation as fallback")

        except Exception as e:
            logger.error(f"Failed to initialize legacy fallback: {e}")
            self.client = None
            self.collection = None

    def _parse_generation_params(self, filename: str) -> GenerationParameters:
        """
        Parse generation parameters from MIDI filename.

        Expected format: chord_prog_YYYYMMDD_HHMMSS_L{length}_C{complexity}_K{key}_M{mode}_R{randomness}_{hash}.mid

        Args:
            filename: MIDI filename

        Returns:
            GenerationParameters object
        """
        params = GenerationParameters()

        # Extract timestamp and hash
        timestamp_match = re.search(r'chord_prog_(\d{8}_\d{6})', filename)
        if timestamp_match:
            params.timestamp = timestamp_match.group(1)

        hash_match = re.search(r'_([a-f0-9]{6,})\.mid$', filename)
        if hash_match:
            params.hash_id = hash_match.group(1)

        # Extract parameters using regex
        # Length (L followed by number)
        length_match = re.search(r'_L(\d+)_', filename)
        if length_match:
            params.length = int(length_match.group(1))

        # Complexity (C followed by number)
        complexity_match = re.search(r'_C(\d+)_', filename)
        if complexity_match:
            params.complexity = int(complexity_match.group(1))

        # Key (K followed by key name)
        key_match = re.search(r'_K([^_]+)_', filename)
        if key_match:
            params.key = key_match.group(1)

        # Mode (M followed by mode name)
        mode_match = re.search(r'_M([^_]+)_', filename)
        if mode_match:
            params.mode = mode_match.group(1)

        # Randomness (R followed by float)
        randomness_match = re.search(r'_R([\d.]+)_', filename)
        if randomness_match:
            params.randomness = float(randomness_match.group(1))

        return params

    def _params_to_metadata(self, filename: str, generation_params: Optional[Dict[str, Any]] = None) -> Dict[str, str]:
        """
        Convert filename and generation parameters to metadata dict.

        Args:
            filename: Original MIDI filename
            generation_params: Additional generation parameters (optional)

        Returns:
            Metadata dictionary (all values as strings)
        """
        # Parse parameters from filename
        parsed_params = self._parse_generation_params(filename)

        # Start with filename
        metadata: Dict[str, str] = {"filename": filename}

        # Add parsed parameters (convert to strings)
        if parsed_params.length is not None:
            metadata["length"] = str(parsed_params.length)
        if parsed_params.complexity is not None:
            metadata["complexity"] = str(parsed_params.complexity)
        if parsed_params.key is not None:
            metadata["key"] = parsed_params.key
        if parsed_params.mode is not None:
            metadata["mode"] = parsed_params.mode
        if parsed_params.randomness is not None:
            metadata["randomness"] = str(parsed_params.randomness)
        if parsed_params.timestamp is not None:
            metadata["timestamp"] = parsed_params.timestamp
        if parsed_params.hash_id is not None:
            metadata["hash_id"] = parsed_params.hash_id

        # Add any additional generation parameters
        if generation_params:
            for key, value in generation_params.items():
                if key not in metadata:  # Don't overwrite parsed values
                    metadata[key] = str(value)

        return metadata

    def store_vector(self, vector_id: str, vector: np.ndarray,
                     filename: str, generation_params: Optional[Dict[str, Any]] = None,
                     document: Optional[str] = None) -> bool:
        """
        Store a single vector with metadata.

        Args:
            vector_id: Unique identifier for the vector
            vector: Vector embedding (numpy array)
            filename: Original MIDI filename
            generation_params: Additional generation parameters
            document: Optional document text to associate with vector

        Returns:
            True if successful, False otherwise
        """
        if self.vector_store:
            try:
                # Use new vector store abstraction
                metadata = self._params_to_metadata(filename, generation_params)
                return self.vector_store.store_vector(vector_id, vector, metadata, document)
            except Exception as e:
                logger.error(f"Error storing vector with new API: {e}")
                # Fall back to legacy implementation
                return self._store_vector_legacy(vector_id, vector, filename, generation_params, document)
        else:
            # Use legacy implementation
            return self._store_vector_legacy(vector_id, vector, filename, generation_params, document)

    def _store_vector_legacy(self, vector_id: str, vector: np.ndarray,
                             filename: str, generation_params: Optional[Dict[str, Any]] = None,
                             document: Optional[str] = None) -> bool:
        """Legacy ChromaDB implementation for backward compatibility."""
        if self.collection is None:
            logger.error("Collection not initialized")
            return False

        try:
            # Ensure vector is numpy array and normalize
            if not isinstance(vector, np.ndarray):
                vector = np.array(vector)

            # Normalize vector (assuming L2 normalization for cosine similarity)
            norm = np.linalg.norm(vector)
            if norm > 0:
                vector = vector / norm

            # Convert to list for ChromaDB
            vector_list = vector.tolist()

            # Create metadata
            metadata = self._params_to_metadata(filename, generation_params)

            # Store vector
            self.collection.add(
                ids=[vector_id],
                embeddings=[vector_list],
                metadatas=[metadata],
                documents=[document] if document else None
            )

            return True

        except Exception as e:
            logger.error(f"Error storing vector {vector_id}: {e}")
            return False

    def store_vectors_batch(self, vectors_data: List[Dict[str, Any]]) -> int:
        """
        Store multiple vectors in batch.

        Args:
            vectors_data: List of dicts with keys: 'id', 'vector', 'filename',
                         'generation_params' (optional), 'document' (optional)

        Returns:
            Number of successfully stored vectors
        """
        if self.vector_store:
            try:
                # Convert to new format
                vector_data_objects = []
                for item in vectors_data:
                    metadata = self._params_to_metadata(item['filename'], item.get('generation_params'))
                    vector_data = VectorData(
                        id=item['id'],
                        vector=np.array(item['vector']),
                        metadata=metadata,
                        document=item.get('document')
                    )
                    vector_data_objects.append(vector_data)

                return self.vector_store.store_vectors_batch(vector_data_objects)

            except Exception as e:
                logger.error(f"Error storing batch with new API: {e}")
                # Fall back to legacy implementation
                return self._store_vectors_batch_legacy(vectors_data)
        else:
            # Use legacy implementation
            return self._store_vectors_batch_legacy(vectors_data)

    def _store_vectors_batch_legacy(self, vectors_data: List[Dict[str, Any]]) -> int:
        """Legacy batch storage implementation."""
        if self.collection is None:
            logger.error("Collection not initialized")
            return 0

        successful_count = 0
        batch_size = 100

        for i in range(0, len(vectors_data), batch_size):
            batch = vectors_data[i:i+batch_size]

            try:
                ids = []
                embeddings = []
                metadatas = []
                documents = []

                for item in batch:
                    vector_id = item['id']
                    vector = item['vector']
                    filename = item['filename']
                    generation_params = item.get('generation_params')
                    document = item.get('document')

                    # Process vector
                    if not isinstance(vector, np.ndarray):
                        vector = np.array(vector)

                    # Normalize
                    norm = np.linalg.norm(vector)
                    if norm > 0:
                        vector = vector / norm

                    # Convert to list
                    vector_list = vector.tolist()

                    # Create metadata
                    metadata = self._params_to_metadata(filename, generation_params)

                    # Add to batch
                    ids.append(vector_id)
                    embeddings.append(vector_list)
                    metadatas.append(metadata)
                    if document:
                        documents.append(document)
                    else:
                        documents.append(None)

                # Store batch
                self.collection.add(
                    ids=ids,
                    embeddings=embeddings,
                    metadatas=metadatas,
                    documents=documents
                )

                successful_count += len(batch)

            except Exception as e:
                logger.error(f"Error storing batch {i//batch_size}: {e}")
                continue

        return successful_count

    def retrieve_vector(self, vector_id: str, include_metadata: bool = True,
                        include_document: bool = False) -> Optional[Dict[str, Any]]:
        """
        Retrieve a vector by ID.

        Args:
            vector_id: Vector ID to retrieve
            include_metadata: Whether to include metadata
            include_document: Whether to include document

        Returns:
            Dict with vector data or None if not found
        """
        if self.vector_store:
            try:
                result = self.vector_store.retrieve_vector(vector_id, include_metadata, include_document)
                if result:
                    # Support both VectorData objects and dict-shaped results
                    try:
                        res_id = getattr(result, 'id', None) if not isinstance(result, dict) else result.get('id')
                        vector = getattr(result, 'vector', None) if not isinstance(result, dict) else result.get('vector')
                        metadata = getattr(result, 'metadata', None) if not isinstance(result, dict) else result.get('metadata')
                        document = getattr(result, 'document', None) if not isinstance(result, dict) else result.get('document')

                        # Ensure vector is numpy array if present
                        if vector is not None and not isinstance(vector, np.ndarray):
                            vector = np.array(vector)

                        return {
                            'id': res_id,
                            'vector': vector,
                            'metadata': metadata if include_metadata else {},
                            'document': document if include_document else None
                        }
                    except Exception:
                        # Fall back to legacy implementation on unexpected shapes
                        return self._retrieve_vector_legacy(vector_id, include_metadata, include_document)
            except Exception as e:
                logger.error(f"Error retrieving vector with new API: {e}")
                # Fall back to legacy implementation
                return self._retrieve_vector_legacy(vector_id, include_metadata, include_document)
        else:
            return self._retrieve_vector_legacy(vector_id, include_metadata, include_document)

    def _retrieve_vector_legacy(self, vector_id: str, include_metadata: bool = True,
                                include_document: bool = False) -> Optional[Dict[str, Any]]:
        """Legacy retrieval implementation."""
        if self.collection is None:
            logger.error("Collection not initialized")
            return None

        try:
            include = ["embeddings"]
            if include_metadata:
                include.append("metadatas")
            if include_document:
                include.append("documents")

            result = self.collection.get(ids=[vector_id], include=include)

            if result.get('ids') and len(result['ids']) > 0:
                data = {
                    'id': result['ids'][0],
                    'vector': np.array(result['embeddings'][0]) if result.get('embeddings') else None
                }

                if include_metadata and result.get('metadatas'):
                    data['metadata'] = result['metadatas'][0]

                if include_document and result.get('documents'):
                    data['document'] = result['documents'][0] if result['documents'] else None

                return data

        except Exception as e:
            logger.error(f"Error retrieving vector {vector_id}: {e}")
            return None

        return None

    def similarity_search(self, query_vector: np.ndarray, n_results: int = 5,
                          where: Optional[Dict[str, Any]] = None,
                          include_metadata: bool = True,
                          include_document: bool = False) -> List[Dict[str, Any]]:
        """
        Perform similarity search.

        Args:
            query_vector: Query vector (numpy array)
            n_results: Number of results to return
            where: Metadata filters
            include_metadata: Whether to include metadata in results
            include_document: Whether to include documents in results

        Returns:
            List of similar vectors with metadata
        """
        if self.vector_store:
            try:
                results = self.vector_store.similarity_search(
                    query_vector, n_results, where, include_metadata, include_document
                )

                # Convert SearchResult objects or dicts to dict format
                formatted_results: List[Dict[str, Any]] = []
                for result in results:
                    if isinstance(result, dict):
                        res_id = result.get('id')
                        score = result.get('score')
                        metadata = result.get('metadata', {}) if include_metadata else {}
                        formatted_result = {
                            'id': res_id,
                            'distance': round(1.0 - float(score), 2) if score is not None else None,
                            'metadata': metadata,
                        }
                        if include_document and isinstance(metadata, dict) and 'document' in metadata:
                            formatted_result['document'] = metadata['document']
                    else:
                        res_id = getattr(result, 'id', None)
                        score = getattr(result, 'score', None)
                        metadata = getattr(result, 'metadata', {}) if include_metadata else {}
                        formatted_result = {
                            'id': res_id,
                            'distance': round(1.0 - float(score), 2) if score is not None else None,
                            'metadata': metadata,
                        }
                        if include_document and isinstance(metadata, dict) and 'document' in metadata:
                            formatted_result['document'] = metadata['document']

                    formatted_results.append(formatted_result)

                return formatted_results

            except Exception as e:
                logger.error(f"Error performing similarity search with new API: {e}")
                # Fall back to legacy implementation
                return self._similarity_search_legacy(query_vector, n_results, where, include_metadata, include_document)
        else:
            return self._similarity_search_legacy(query_vector, n_results, where, include_metadata, include_document)

    def _similarity_search_legacy(self, query_vector: np.ndarray, n_results: int = 5,
                                  where: Optional[Dict[str, Any]] = None,
                                  include_metadata: bool = True,
                                  include_document: bool = False) -> List[Dict[str, Any]]:
        """Legacy similarity search implementation."""
        if self.collection is None:
            logger.error("Collection not initialized")
            return []

        try:
            # Ensure query vector is numpy array and normalize
            if not isinstance(query_vector, np.ndarray):
                query_vector = np.array(query_vector)

            norm = np.linalg.norm(query_vector)
            if norm > 0:
                query_vector = query_vector / norm

            # Convert to list
            query_list = query_vector.tolist()

            # Build include list
            include = ["distances"]
            if include_metadata:
                include.append("metadatas")
            if include_document:
                include.append("documents")

            # Perform query
            results = self.collection.query(
                query_embeddings=[query_list],
                n_results=n_results,
                where=where,
                include=include
            )

            # Format results
            formatted_results = []
            if results.get('ids') and results.get('ids')[0] and len(results['ids'][0]) > 0:
                for i, vector_id in enumerate(results['ids'][0]):
                    result = {
                        'id': vector_id,
                        'distance': results['distances'][0][i] if results.get('distances') else None
                    }

                    if include_metadata and results.get('metadatas') and results.get('metadatas')[0]:
                        result['metadata'] = results['metadatas'][0][i]

                    if include_document and results.get('documents') and results.get('documents')[0]:
                        result['document'] = results['documents'][0][i]

                    formatted_results.append(result)

            return formatted_results

        except Exception as e:
            logger.error(f"Error performing similarity search: {e}")
            return []

    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the collection.

        Returns:
            Dict with collection statistics
        """
        if self.vector_store:
            try:
                return self.vector_store.get_collection_stats()
            except Exception as e:
                logger.error(f"Error getting collection stats with new API: {e}")
                # Fall back to legacy implementation
                return self._get_collection_stats_legacy()
        else:
            return self._get_collection_stats_legacy()

    def _get_collection_stats_legacy(self) -> Dict[str, Any]:
        """Legacy collection stats implementation."""
        if self.collection is None:
            logger.error("Collection not initialized")
            return {}

        try:
            count = self.collection.count()
            return {
                'total_vectors': count,
                'collection_name': self.collection_name,
                'persist_directory': str(self.persist_directory),
                'provider': 'chromadb_legacy'
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {}

    def delete_vector(self, vector_id: str) -> bool:
        """
        Delete a vector by ID.

        Args:
            vector_id: Vector ID to delete

        Returns:
            True if successful, False otherwise
        """
        if self.vector_store:
            try:
                return self.vector_store.delete_vector(vector_id)
            except Exception as e:
                logger.error(f"Error deleting vector with new API: {e}")
                # Fall back to legacy implementation
                return self._delete_vector_legacy(vector_id)
        else:
            return self._delete_vector_legacy(vector_id)

    def delete_vectors_batch(self, vector_ids: List[str]) -> int:
        """
        Delete multiple vectors by ID in batch.

        Args:
            vector_ids: List of vector IDs to delete

        Returns:
            Number of successfully deleted vectors
        """
        if self.vector_store:
            try:
                return self.vector_store.delete_vectors_batch(vector_ids)
            except Exception as e:
                logger.error(f"Error deleting vectors batch with new API: {e}")
                # Fall back to legacy implementation

        # Legacy deletion path
        if self.collection is None:
            logger.error("Collection not initialized")
            return 0

        success_count = 0
        for vid in vector_ids:
            try:
                self.collection.delete(ids=[vid])
                success_count += 1
            except Exception as e:
                logger.error(f"Error deleting vector {vid}: {e}")
                continue

        return success_count

    def _delete_vector_legacy(self, vector_id: str) -> bool:
        """Legacy deletion implementation."""
        if self.collection is None:
            logger.error("Collection not initialized")
            return False

        try:
            self.collection.delete(ids=[vector_id])
            return True
        except Exception as e:
            logger.error(f"Error deleting vector {vector_id}: {e}")
            return False

    def reset_collection(self):
        """Reset the entire collection (removes all data)."""
        if self.vector_store:
            try:
                return self.vector_store.reset_collection()
            except Exception as e:
                logger.error(f"Error resetting collection with new API: {e}")
                # Fall back to legacy implementation
                self._reset_collection_legacy()
        else:
            self._reset_collection_legacy()

    def _reset_collection_legacy(self):
        """Legacy collection reset implementation."""
        if self.client is None:
            logger.error("Client not initialized")
            return

        try:
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            logger.error(f"Error resetting collection: {e}")

    def close(self):
        """Close the database connection."""
        if self.vector_store:
            self.vector_store.close()

    def store_midi_vector(self, midi_file: str, vectorizer=None):
        """
        Convenience method to vectorize a MIDI file and store it.

        Args:
            midi_file: Path to MIDI file
            vectorizer: Vectorizer instance (creates default if None)

        Returns:
            True if successful, False otherwise
        """
        if vectorizer is None:
            # Prefer Qwen vectorizer when available (tests patch midi_vector_database.QwenEmbeddingVectorizer)
            if QwenEmbeddingVectorizer is not None:
                vectorizer = QwenEmbeddingVectorizer()
            else:
                from midi_vectorizer import CompositeVectorizer
                vectorizer = CompositeVectorizer()

        try:
            # Generate vector ID from filename
            vector_id = Path(midi_file).stem

            # Vectorize the MIDI file
            vector = vectorizer.vectorize_midi_file(midi_file)

            # Store the vector
            return self.store_vector(vector_id, vector, Path(midi_file).name)

        except Exception as e:
            logger.error(f"Error storing MIDI vector for {midi_file}: {e}")
            return False

    def batch_store_midi_vectors(self, midi_files, vectorizer=None):
        """
        Convenience method to vectorize and store multiple MIDI files.

        Args:
            midi_files: List of MIDI file paths
            vectorizer: Vectorizer instance (creates default if None)

        Returns:
            Number of successfully stored vectors
        """
        if vectorizer is None:
            # Prefer Qwen vectorizer when available (tests patch midi_vector_database.QwenEmbeddingVectorizer)
            if QwenEmbeddingVectorizer is not None:
                vectorizer = QwenEmbeddingVectorizer()
            else:
                from midi_vectorizer import CompositeVectorizer
                vectorizer = CompositeVectorizer()

        vectors_data = []

        for midi_file in midi_files:
            try:
                # Generate vector ID from filename
                vector_id = Path(midi_file).stem

                # Vectorize the MIDI file
                vector = vectorizer.vectorize_midi_file(midi_file)

                # Prepare data for batch storage
                vectors_data.append({
                    'id': vector_id,
                    'vector': vector,
                    'filename': Path(midi_file).name
                })

            except Exception as e:
                logger.error(f"Error processing {midi_file}: {e}")
                continue

        # Store in batch
        return self.store_vectors_batch(vectors_data)

    def find_similar_midi_files(self, query_midi_file: str, n_results: int = 5, vectorizer=None):
        """
        Find MIDI files similar to a query MIDI file.

        Args:
            query_midi_file: Path to query MIDI file
            n_results: Number of similar files to return
            vectorizer: Vectorizer instance (creates default if None)

        Returns:
            List of similar MIDI files with metadata and distances
        """
        if vectorizer is None:
            # Prefer Qwen vectorizer when available (tests patch midi_vector_database.QwenEmbeddingVectorizer)
            if QwenEmbeddingVectorizer is not None:
                vectorizer = QwenEmbeddingVectorizer()
            else:
                from midi_vectorizer import CompositeVectorizer
                vectorizer = CompositeVectorizer()

        try:
            # Vectorize the query file
            query_vector = vectorizer.vectorize_midi_file(query_midi_file)

            # Perform similarity search
            return self.similarity_search(query_vector, n_results=n_results)

        except Exception as e:
            logger.error(f"Error finding similar files for {query_midi_file}: {e}")
            return []

    def find_similar_chord_progression(self, chords: List[Any], n_results: int = 5, vectorizer=None):
        """
        Find MIDI files with chord progressions similar to the given chords.

        Args:
            chords: List of Chord objects
            n_results: Number of similar progressions to return
            vectorizer: Vectorizer instance (creates default if None)

        Returns:
            List of similar chord progressions with metadata and distances
        """
        if vectorizer is None:
            # Prefer Qwen vectorizer when available (tests patch midi_vector_database.QwenEmbeddingVectorizer)
            if QwenEmbeddingVectorizer is not None:
                vectorizer = QwenEmbeddingVectorizer()
            else:
                from midi_vectorizer import CompositeVectorizer
                vectorizer = CompositeVectorizer()

        try:
            # Vectorize the chord sequence
            query_vector = vectorizer.vectorize_chord_sequence(chords)

            # Perform similarity search
            return self.similarity_search(query_vector, n_results=n_results)

        except Exception as e:
            logger.error(f"Error finding similar chord progressions: {e}")
            return []

    # Enhanced methods for different embedding types
    def store_qwen_embedding(self, vector_id: str, vector: np.ndarray,
                             filename: str, generation_params: Optional[Dict[str, Any]] = None,
                             document: Optional[str] = None) -> bool:
        """
        Store a Qwen embedding (1024D) with enhanced metadata.

        Args:
            vector_id: Unique identifier for the vector
            vector: Qwen embedding vector (1024D)
            filename: Original MIDI filename
            generation_params: Additional generation parameters
            document: Optional document text

        Returns:
            True if successful, False otherwise
        """
        if self.vector_store:
            try:
                # Add Qwen-specific metadata
                enhanced_params = {
                    **(generation_params or {}),
                    'embedding_provider': 'qwen',
                    'vector_dim': 1024,
                    'model_type': 'qwen_embedding'
                }

                metadata = self._params_to_metadata(filename, enhanced_params)
                return self.vector_store.store_qwen_embedding(vector_id, vector, metadata, document)
            except Exception as e:
                logger.error(f"Error storing Qwen embedding: {e}")
                return False
        else:
            # Fall back to regular storage with Qwen metadata
            enhanced_params = {
                **(generation_params or {}),
                'embedding_provider': 'qwen',
                'vector_dim': 1024,
                'model_type': 'qwen_embedding'
            }

            return self.store_vector(vector_id, vector, filename, enhanced_params, document)

    def store_hybrid_embedding(self, vector_id: str, qwen_vector: np.ndarray,
                               traditional_vector: np.ndarray, filename: str,
                               generation_params: Optional[Dict[str, Any]] = None,
                               document: Optional[str] = None) -> bool:
        """
        Store a hybrid embedding combining Qwen and traditional vectors.

        Args:
            vector_id: Unique identifier for the vector
            qwen_vector: Qwen embedding vector (1024D)
            traditional_vector: Traditional embedding vector (54D)
            filename: Original MIDI filename
            generation_params: Additional generation parameters
            document: Optional document text

        Returns:
            True if successful, False otherwise
        """
        if self.vector_store:
            try:
                # Add hybrid-specific metadata
                enhanced_params = {
                    **(generation_params or {}),
                    'embedding_provider': 'hybrid',
                    'qwen_dim': len(qwen_vector),
                    'traditional_dim': len(traditional_vector),
                    'model_type': 'hybrid_embedding'
                }

                metadata = self._params_to_metadata(filename, enhanced_params)
                return self.vector_store.store_hybrid_embedding(vector_id, qwen_vector, traditional_vector, metadata, document)
            except Exception as e:
                logger.error(f"Error storing hybrid embedding: {e}")
                return False
        else:
            # Fall back to concatenated storage
            try:
                hybrid_vector = np.concatenate([qwen_vector, traditional_vector])

                enhanced_params = {
                    **(generation_params or {}),
                    'embedding_provider': 'hybrid',
                    'vector_dim': len(hybrid_vector),
                    'qwen_dim': len(qwen_vector),
                    'traditional_dim': len(traditional_vector),
                    'model_type': 'hybrid_embedding'
                }

                return self.store_vector(vector_id, hybrid_vector, filename, enhanced_params, document)
            except Exception as e:
                logger.error(f"Error storing hybrid embedding: {e}")
                return False

    def search_by_embedding_provider(self, query_vector: np.ndarray, provider: str,
                                     n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for vectors from a specific embedding provider.

        Args:
            query_vector: Query vector
            provider: Embedding provider ('qwen', 'traditional', 'hybrid')
            n_results: Number of results to return

        Returns:
            List of similar vectors with metadata
        """
        if self.vector_store:
            try:
                results = self.vector_store.search_by_embedding_provider(query_vector, provider, n_results)

                # Convert SearchResult objects to dict format
                formatted_results = []
                for result in results:
                    formatted_result = {
                        'id': result.id if hasattr(result, 'id') else result.get('id'),
                        'distance': (1.0 - float(getattr(result, 'score', result.get('score'))))
                        if (hasattr(result, 'score') or ('score' in result)) else None,
                        'metadata': getattr(result, 'metadata', result.get('metadata', {})),
                    }
                    formatted_results.append(formatted_result)

                return formatted_results

            except Exception as e:
                logger.error(f"Error searching by provider: {e}")
                return []
        else:
            # Fall back to regular search with metadata filter
            return self.similarity_search(query_vector, n_results, {'embedding_provider': provider})

    def migrate_to_qdrant(self, qdrant_url: str = "http://127.0.0.1:6333",
                          batch_size: int = 100) -> Dict[str, int]:
        """
        Migrate data from current database to Qdrant.

        Args:
            qdrant_url: Qdrant server URL
            batch_size: Batch size for migration

        Returns:
            Dictionary with migration statistics
        """
        if self.provider == "qdrant":
            logger.warning("Already using Qdrant, no migration needed")
            return {'migrated': 0, 'failed': 0, 'total': 0}

        if not VECTOR_STORE_AVAILABLE:
            logger.error("Vector store components not available for migration")
            return {'migrated': 0, 'failed': 0, 'total': 0}

        try:
            # Create Qdrant configuration
            qdrant_config = {
                'qdrant_config': {
                    'url': qdrant_url,
                    'collection_name': self.collection_name,
                    'vector_size': 1078,  # Support both 1024D and 54D vectors (1024 + 54 = 1078)
                    'batch_size': batch_size,
                    'max_retries': 3,
                    'timeout': 30
                }
            }

            # Create Qdrant vector store
            qdrant_store = VectorStoreFactory.create_vector_store(
                provider='qdrant',
                config=qdrant_config,
                collection_name=self.collection_name
            )

            # Get total count from current database
            stats = self.get_collection_stats()
            total_count = stats.get('total_vectors', 0)

            if total_count == 0:
                logger.info("No vectors to migrate")
                return {'migrated': 0, 'failed': 0, 'total': 0}

            logger.info(f"Starting migration of {total_count} vectors to Qdrant")

            # Migration logic would depend on the current provider
            # For now, this is a placeholder
            logger.warning("Migration not yet implemented for legacy databases")
            return {'migrated': 0, 'failed': 0, 'total': total_count}

        except Exception as e:
            logger.error(f"Error during migration: {e}")
            return {'migrated': 0, 'failed': total_count, 'total': total_count}

    def get_provider_info(self) -> Dict[str, Any]:
        """Get information about the current database provider."""
        if self.vector_store:
            return {
                'provider': self.provider,
                'collection_name': self.collection_name,
                'persist_directory': str(self.persist_directory),
                'supports_qwen': True,
                'supports_hybrid': True,
                'supports_migration': True
            }
        else:
            return {
                'provider': 'chromadb_legacy',
                'collection_name': self.collection_name,
                'persist_directory': str(self.persist_directory),
                'supports_qwen': False,
                'supports_hybrid': False,
                'supports_migration': False
            }