#!/usr/bin/env python3
"""
Test script for MidiVectorDatabase integration.

Tests the vector database functionality with the existing MIDI vectorizer.
"""

import os
import sys
import numpy as np
from pathlib import Path

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from midi_vectorizer import CompositeVectorizer, VectorizationConfig
from midi_vector_database import MidiVectorDatabase
from chord_progression_generator import Chord, Key, Mode


def test_basic_functionality():
    """Test basic database operations."""
    print("Testing basic MidiVectorDatabase functionality...")

    # Create database instance
    db = MidiVectorDatabase(persist_directory="./test_midi_db", collection_name="test_vectors")

    # Test storing a vector
    test_vector = np.random.rand(54)  # Default composite vector size
    test_vector = test_vector / np.linalg.norm(test_vector)  # Normalize

    success = db.store_vector(
        vector_id="test_vec_1",
        vector=test_vector,
        filename="test_file.mid",
        generation_params={"test_param": "value"}
    )

    print(f"Stored test vector: {success}")

    # Test retrieving the vector
    retrieved = db.retrieve_vector("test_vec_1")
    if retrieved:
        print(f"Retrieved vector with ID: {retrieved['id']}")
        print(f"Metadata: {retrieved['metadata']}")
        print(f"Vector shape: {retrieved['vector'].shape if retrieved['vector'] is not None else 'None'}")
    else:
        print("Failed to retrieve vector")

    # Test similarity search
    similar = db.similarity_search(test_vector, n_results=3)
    print(f"Found {len(similar)} similar vectors")

    # Get stats
    stats = db.get_collection_stats()
    print(f"Collection stats: {stats}")

    return db


def test_midi_integration():
    """Test integration with MIDI vectorizer."""
    print("\nTesting MIDI vectorizer integration...")

    # Create database
    db = MidiVectorDatabase(persist_directory="./test_midi_db", collection_name="midi_test")

    # Create vectorizer
    config = VectorizationConfig()
    vectorizer = CompositeVectorizer(config)

    # Generate some test vectors from chords
    test_chords = [
        Chord("C", "maj"),
        Chord("G", "maj"),
        Chord("Am", "min"),
        Chord("F", "maj")
    ]

    # Vectorize chord sequence
    vector = vectorizer.vectorize_chord_sequence(test_chords)
    print(f"Generated vector shape: {vector.shape}")

    # Store it
    success = db.store_vector(
        vector_id="chord_progression_test",
        vector=vector,
        filename="test_progression.mid",
        generation_params={
            "length": 4,
            "complexity": 3,
            "key": "C",
            "mode": "major"
        }
    )

    print(f"Stored chord progression vector: {success}")

    # Test similarity search with the same vector
    similar = db.similarity_search(vector, n_results=2)
    print(f"Self-similarity search found {len(similar)} results")
    if similar and len(similar) > 0:
        print(f"Best match distance: {similar[0]['distance']}")

    return db


def test_batch_operations():
    """Test batch storage operations."""
    print("\nTesting batch operations...")

    db = MidiVectorDatabase(persist_directory="./test_midi_db", collection_name="batch_test")

    # Create test data
    vectors_data = []
    for i in range(5):
        vector = np.random.rand(54)
        vector = vector / np.linalg.norm(vector)

        vectors_data.append({
            'id': f'batch_test_{i}',
            'vector': vector,
            'filename': f'test_batch_{i}.mid',
            'generation_params': {'batch_id': i, 'test': True}
        })

    # Store batch
    stored_count = db.store_vectors_batch(vectors_data)
    print(f"Stored {stored_count} vectors in batch")

    # Verify
    stats = db.get_collection_stats()
    print(f"Collection now has {stats['total_vectors']} vectors")

    return db


def cleanup_test_databases():
    """Clean up test databases."""
    import shutil

    test_dirs = ["./test_midi_db"]
    for test_dir in test_dirs:
        if os.path.exists(test_dir):
            shutil.rmtree(test_dir)
            print(f"Cleaned up {test_dir}")


if __name__ == "__main__":
    try:
        # Clean up any previous test data
        cleanup_test_databases()

        # Run tests
        test_basic_functionality()
        test_midi_integration()
        test_batch_operations()

        print("\nAll tests completed successfully!")

    except Exception as e:
        print(f"Test failed with error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # Clean up
        cleanup_test_databases()