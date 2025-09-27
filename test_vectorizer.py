"""
Test script for MIDI vectorizer functionality.
"""

import sys
import os
import numpy as np

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from midi_vectorizer import (
    VectorizationConfig, MidiChordParser, ChordVectorizer,
    ChromaVectorizer, TemporalVectorizer, CompositeVectorizer,
    SimilarityComparator
)
from chord_progression_generator_fixed import Chord

def test_vectorizers():
    """Test individual vectorizer components."""

    print("Testing MIDI Vectorizer Components")
    print("=" * 50)

    # Test chord vectorizer
    print("\n1. Testing ChordVectorizer...")
    config = VectorizationConfig()
    chord_vectorizer = ChordVectorizer(config)

    # Create sample chords
    test_chords = [
        Chord('C', 'maj'),
        Chord('G', 'maj'),
        Chord('A', 'min'),
        Chord('F', 'maj')
    ]

    chord_vector = chord_vectorizer.vectorize_chords(test_chords)
    print(f"Chord vector shape: {chord_vector.shape}")
    print(f"Chord vector norm: {np.linalg.norm(chord_vector):.3f}")
    print(f"Chord vector: {chord_vector}")

    # Test composite vectorizer with chords only
    print("\n2. Testing CompositeVectorizer with chord sequence...")
    composite_vectorizer = CompositeVectorizer(config)
    composite_vector = composite_vectorizer.vectorize_chord_sequence(test_chords)
    print(f"Composite vector shape: {composite_vector.shape}")
    print(f"Composite vector norm: {np.linalg.norm(composite_vector):.3f}")

    # Test similarity
    print("\n3. Testing Similarity Comparison...")
    comparator = SimilarityComparator(composite_vectorizer)

    # Similar sequence
    similar_chords = [
        Chord('C', 'maj'),
        Chord('G', 'maj'),
        Chord('A', 'min'),
        Chord('F', 'maj')
    ]

    # Different sequence
    different_chords = [
        Chord('D', 'min'),
        Chord('A', 'min'),
        Chord('E', 'min'),
        Chord('D', 'min')
    ]

    sim_same = comparator.compare_chord_sequences(test_chords, test_chords)
    sim_similar = comparator.compare_chord_sequences(test_chords, similar_chords)
    sim_different = comparator.compare_chord_sequences(test_chords, different_chords)

    print(f"Same sequence similarity: {sim_same:.3f}")
    print(f"Similar sequence similarity: {sim_similar:.3f}")
    print(f"Different sequence similarity: {sim_different:.3f}")

    print("\nTest completed successfully!")

if __name__ == "__main__":
    test_vectorizers()