"""
ChromaDB Client Implementation

Provides a ChromaDB implementation of VectorDatabaseInterface for backward compatibility.
"""

import os
import time
import logging
from typing import Dict, List, Optional, Any, Union, Tuple
from pathlib import Path
from dataclasses import dataclass
import numpy as np
"""
ChromaDB Client Implementation

Provides a ChromaDB implementation of VectorDatabaseInterface for backward compatibility.
"""

import os
import time
import logging
from typing import Dict, List, Optional, Any, Union, Tuple
from pathlib import Path
import numpy as np

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ChromaDBConfig:
    """Configuration for ChromaDB client connection and operations."""
    persist_directory: str = "./chroma_db"
    collection_name: str = "midi_vectors"
    distance: str = "cosine"
    batch_size: int = 100


# Import here to avoid circular imports
from .base import VectorDatabaseInterface, VectorData, SearchResult, VectorDatabaseError, ConnectionError, CollectionError, SearchError, ValidationError


class ChromaDBVectorDatabase(VectorDatabaseInterface):
    """
    ChromaDB implementation of VectorDatabaseInterface for backward compatibility.

    Supports existing 54D traditional vectors and maintains compatibility with
    the existing MIDI analysis workflow.
    """

    def __init__(self, config: ChromaDBConfig, collection_name: str = "default"):
        """
        Initialize ChromaDB vector database.

        Args:
            config: ChromaDB configuration object
            collection_name: Name of the collection to use
        """
        super().__init__(collection_name)
        if not CHROMADB_AVAILABLE:
            raise ImportError("ChromaDB not available. Install with: pip install chromadb")

        self.config = config
        self.client = None
        self.collection = None
        self.embedding_providers = {}  # Track embedding providers by vector ID

        # Initialize ChromaDB client
        self._initialize_client()

    def _initialize_client(self):
        """Initialize ChromaDB client and collection."""
        try:
            # Create directory if it doesn't exist
            persist_dir = Path(self.config.persist_directory)
            persist_dir.mkdir(parents=True, exist_ok=True)

            # Initialize ChromaDB client
            self.client = chromadb.PersistentClient(
                path=str(persist_dir),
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
                    metadata={"hnsw:space": "cosine"}  # Cosine similarity for normalized vectors
                )

            logger.info(f"Initialized ChromaDB collection '{self.collection_name}'")

        except Exception as e:
            raise ConnectionError(f"Failed to initialize ChromaDB client: {e}")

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

            # Create metadata with embedding provider
            enhanced_metadata = {
                **metadata,
                'embedding_provider': self._get_embedding_provider_from_metadata(metadata),
                'vector_dim': len(vector),
                'created_at': time.time()
            }

            # Store vector
            self.collection.add(
                ids=[vector_id],
                embeddings=[vector_list],
                metadatas=[enhanced_metadata],
                documents=[document] if document else None
            )

            self.embedding_providers[vector_id] = enhanced_metadata['embedding_provider']
            logger.debug(f"Successfully stored vector {vector_id}")
            return True

        except Exception as e:
            logger.error(f"Error storing vector {vector_id}: {e}")
            raise VectorDatabaseError(f"Failed to store vector: {e}")

    def store_vectors_batch(self, vectors_data: List[VectorData]) -> int:
        """
        Store multiple vectors in batch.

        Args:
            vectors_data: List of VectorData objects

        Returns:
            Number of successfully stored vectors
        """
        if self.collection is None:
            logger.error("Collection not initialized")
            return 0

        if not vectors_data:
            return 0

        try:
            # Process in batches to avoid memory issues
            batch_size = self.config.batch_size
            successful_count = 0

            for i in range(0, len(vectors_data), batch_size):
                batch = vectors_data[i:i+batch_size]

                try:
                    ids = []
                    embeddings = []
                    metadatas = []
                    documents = []

                    for vector_data in batch:
                        # Process vector
                        if not isinstance(vector_data.vector, np.ndarray):
                            vector_data.vector = np.array(vector_data.vector)

                        # Normalize
                        norm = np.linalg.norm(vector_data.vector)
                        if norm > 0:
                            vector_data.vector = vector_data.vector / norm

                        # Convert to list
                        vector_list = vector_data.vector.tolist()

                        # Create metadata
                        enhanced_metadata = {
                            **vector_data.metadata,
                            'embedding_provider': self._get_embedding_provider_from_metadata(vector_data.metadata),
                            'vector_dim': len(vector_data.vector),
                            'created_at': time.time()
                        }

                        # Add to batch
                        ids.append(vector_data.id)
                        embeddings.append(vector_list)
                        metadatas.append(enhanced_metadata)
                        documents.append(vector_data.document)

                    # Store batch
                    self.collection.add(
                        ids=ids,
                        embeddings=embeddings,
                        metadatas=metadatas,
                        documents=documents
                    )

                    successful_count += len(batch)

                    # Track embedding providers
                    for vector_data in batch:
                        self.embedding_providers[vector_data.id] = enhanced_metadata['embedding_provider']

                    logger.debug(f"Successfully stored batch {i//batch_size + 1}")

                except Exception as e:
                    logger.error(f"Error storing batch {i//batch_size}: {e}")
                    continue

            logger.info(f"Successfully stored {successful_count} vectors in batch")
            return successful_count

        except Exception as e:
            logger.error(f"Error in batch storage: {e}")
            raise VectorDatabaseError(f"Batch storage failed: {e}")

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
                data = VectorData(
                    id=result['ids'][0],
                    vector=np.array(result['embeddings'][0]) if result.get('embeddings') else np.array([]),
                    metadata=result['metadatas'][0] if include_metadata and result.get('metadatas') else {},
                    document=result['documents'][0] if include_document and result.get('documents') and result['documents'][0] else None
                )
                return data

        except Exception as e:
            logger.error(f"Error retrieving vector {vector_id}: {e}")
            raise VectorDatabaseError(f"Failed to retrieve vector: {e}")

        return None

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
                where=metadata_filter,
                include=include
            )

            # Convert to SearchResult objects
            search_results = []
            if results.get('ids') and results.get('ids')[0] and len(results['ids'][0]) > 0:
                for i, vector_id in enumerate(results['ids'][0]):
                    search_result = SearchResult(
                        id=vector_id,
                        score=1.0 - results['distances'][0][i] if results.get('distances') else 0.0,  # Convert distance to similarity
                        metadata=results['metadatas'][0][i] if include_metadata and results.get('metadatas') and results.get('metadatas')[0] else {},
                        vector=None  # ChromaDB doesn't return vectors by default
                    )

                    if include_document and results.get('documents') and results.get('documents')[0]:
                        search_result.metadata['document'] = results['documents'][0][i]

                    search_results.append(search_result)

            return search_results

        except Exception as e:
            logger.error(f"Error performing similarity search: {e}")
            raise SearchError(f"Similarity search failed: {e}")

    def delete_vector(self, vector_id: str) -> bool:
        """
        Delete a vector by ID.

        Args:
            vector_id: Vector ID to delete

        Returns:
            True if successful, False otherwise
        """
        if self.collection is None:
            logger.error("Collection not initialized")
            return False

        try:
            self.collection.delete(ids=[vector_id])
            self.embedding_providers.pop(vector_id, None)
            logger.debug(f"Successfully deleted vector {vector_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting vector {vector_id}: {e}")
            raise VectorDatabaseError(f"Failed to delete vector: {e}")

    def delete_vectors_batch(self, vector_ids: List[str]) -> int:
        """
        Delete multiple vectors by IDs.

        Args:
            vector_ids: List of vector IDs to delete

        Returns:
            Number of successfully deleted vectors
        """
        if self.collection is None:
            logger.error("Collection not initialized")
            return 0

        try:
            self.collection.delete(ids=vector_ids)

            # Remove from tracking
            for vector_id in vector_ids:
                self.embedding_providers.pop(vector_id, None)

            logger.info(f"Successfully deleted {len(vector_ids)} vectors in batch")
            return len(vector_ids)

        except Exception as e:
            logger.error(f"Error in batch deletion: {e}")
            raise VectorDatabaseError(f"Batch deletion failed: {e}")

    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the collection.

        Returns:
            Dictionary with collection statistics
        """
        if self.collection is None:
            logger.error("Collection not initialized")
            return {}

        try:
            count = self.collection.count()
            return {
                'total_vectors': count,
                'collection_name': self.collection_name,
                'database_type': 'chromadb',
                'embedding_providers': list(set(self.embedding_providers.values()))
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            raise CollectionError(f"Failed to get collection statistics: {e}")

    def reset_collection(self) -> bool:
        """
        Reset the entire collection (removes all data).

        Returns:
            True if successful, False otherwise
        """
        if self.client is None:
            logger.error("Client not initialized")
            return False

        try:
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            self.embedding_providers.clear()
            logger.info(f"Successfully reset collection '{self.collection_name}'")
            return True
        except Exception as e:
            logger.error(f"Error resetting collection: {e}")
            raise CollectionError(f"Failed to reset collection: {e}")

    def close(self):
        """Close the database connection."""
        # ChromaDB handles persistence automatically, no explicit close needed
        pass

    def _get_embedding_provider_from_metadata(self, metadata: Dict[str, Any]) -> str:
        """Extract embedding provider from metadata."""
        # Check for explicit provider field
        if 'embedding_provider' in metadata:
            return metadata['embedding_provider']

        # Infer from vector dimension or other metadata
        if 'vector_dim' in metadata:
            if metadata['vector_dim'] == 1024:
                return 'qwen'
            elif metadata['vector_dim'] == 54:
                return 'traditional'
            else:
                return 'hybrid'

        # Default fallback
        return 'traditional'  # ChromaDB is primarily used for traditional vectors

    # Enhanced methods for different embedding types
    def store_traditional_embedding(self, vector_id: str, vector: np.ndarray,
                                  metadata: Dict[str, Any], document: Optional[str] = None) -> bool:
        """
        Store a traditional embedding (54D) with enhanced metadata.

        Args:
            vector_id: Unique identifier for the vector
            vector: Traditional embedding vector (54D)
            metadata: Associated metadata dictionary
            document: Optional text document

        Returns:
            True if successful, False otherwise
        """
        # Ensure metadata indicates traditional provider
        enhanced_metadata = {
            **metadata,
            'embedding_provider': 'traditional',
            'vector_dim': 54,
            'model_type': 'traditional_embedding'
        }

        return self.store_vector(vector_id, vector, enhanced_metadata, document)

    def search_by_embedding_provider(self, query_vector: np.ndarray, provider: str,
                                   n_results: int = 5) -> List[SearchResult]:
        """
        Search for vectors from a specific embedding provider.

        Args:
            query_vector: Query vector
            provider: Embedding provider ('qwen', 'traditional', 'hybrid')
            n_results: Number of results to return

        Returns:
            List of SearchResult objects
        """
        metadata_filter = {'embedding_provider': provider}
        return self.similarity_search(query_vector, n_results, metadata_filter)

    def get_embedding_providers(self) -> Dict[str, str]:
        """Get mapping of vector IDs to embedding providers."""
        return self.embedding_providers.copy()