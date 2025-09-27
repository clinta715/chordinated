"""
Vector Stores Package

This package provides vector database implementations and abstractions for
storing and retrieving MIDI vector embeddings with support for multiple
database backends including Qdrant and ChromaDB.
"""

from .base import VectorDatabaseInterface, SearchResult, VectorData
from .qdrant_client import QdrantClientWrapper
from .factory import VectorStoreFactory

__all__ = [
    'VectorDatabaseInterface',
    'SearchResult',
    'VectorData',
    'QdrantClientWrapper',
    'VectorStoreFactory'
]

