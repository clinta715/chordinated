"""
ChordMaster Vectorizers Package

Provides vectorization services for MIDI files and chord sequences using
both traditional audio features and modern embedding models.
"""

from .midi_vectorizer import (
    VectorizationConfig,
    MidiFeatures,
    MidiChordParser,
    ChordVectorizer,
    ChromaVectorizer,
    TemporalVectorizer,
    CompositeVectorizer,
    SimilarityComparator,
    find_similar_files,
    vectorize_generated_progression
)

from .qwen_vectorizer import (
    QwenVectorizerConfig,
    QwenEmbeddingVectorizer,
    SimilaritySearch,
    create_qwen_vectorizer,
    vectorize_with_qwen
)

__version__ = "1.0.0"
__all__ = [
    # Traditional vectorizers
    "VectorizationConfig",
    "MidiFeatures",
    "MidiChordParser",
    "ChordVectorizer",
    "ChromaVectorizer",
    "TemporalVectorizer",
    "CompositeVectorizer",
    "SimilarityComparator",
    "find_similar_files",
    "vectorize_generated_progression",

    # Qwen vectorizers
    "QwenVectorizerConfig",
    "QwenEmbeddingVectorizer",
    "SimilaritySearch",
    "create_qwen_vectorizer",
    "vectorize_with_qwen"
]