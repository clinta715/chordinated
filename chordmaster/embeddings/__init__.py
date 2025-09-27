"""
ChordMaster Embeddings Package

Provides embedding services for MIDI files, chord sequences, and text data
using various embedding models including Qwen/Qwen3-Embedding-0.6B.
"""

from .openai_client import (
    OpenAIEmbeddingClient,
    EmbeddingRequest,
    EmbeddingResponse,
    EmbeddingResult,
    EmbeddingError,
    create_qwen_client
)

from .pipeline import (
    TextPreprocessorConfig,
    ProcessedText,
    MidiTextPreprocessor,
    ChordSequencePreprocessor,
    BatchTextProcessor,
    create_default_preprocessor
)

__version__ = "1.0.0"
__all__ = [
    # Client classes
    "OpenAIEmbeddingClient",
    "EmbeddingRequest",
    "EmbeddingResponse",
    "EmbeddingResult",
    "EmbeddingError",
    "create_qwen_client",

    # Pipeline classes
    "TextPreprocessorConfig",
    "ProcessedText",
    "MidiTextPreprocessor",
    "ChordSequencePreprocessor",
    "BatchTextProcessor",
    "create_default_preprocessor"
]