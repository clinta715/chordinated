"""
MIDI Vectorization System for ChordMaster Project

This module provides comprehensive vectorization of MIDI files focusing on chord progressions,
with features for chord sequence embeddings, chroma vectors, and temporal aspects.
Supports similarity comparison using cosine similarity for normalized vector spaces.

Integrates with existing music21 usage in the chord progression generator.
"""

import sys
import os
import numpy as np
from typing import List, Dict, Tuple, Optional, Union, Any
from dataclasses import dataclass, field
from collections import defaultdict, Counter
import math

# Import from existing chord_progression_generator.py
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from chord_progression_generator import (
        Chord, Key, Mode, QUALITY_INTERVALS, MODE_INTERVALS, midi_to_note
    )
except ImportError:
    # Fallback for when run from different location
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    from chord_progression_generator import (
        Chord, Key, Mode, QUALITY_INTERVALS, MODE_INTERVALS, midi_to_note
    )

# Import music21 for MIDI processing
try:
    from music21 import converter, chord as m21_chord, stream, note, tempo
except ImportError:
    print("music21 library is required. Install with: pip install music21")
    sys.exit(1)

from .base import VectorizerInterface

@dataclass
class VectorizationConfig:
    """Configuration for vectorization parameters."""
    chord_embedding_dim: int = 32
    max_sequence_length: int = 32
    chroma_bins: int = 12
    temporal_features: List[str] = field(default_factory=lambda: ['duration', 'tempo', 'rhythm'])
    aggregation_method: str = 'concat'  # 'mean', 'max', 'concat'
    normalize_vectors: bool = True


@dataclass
class MidiFeatures:
    """Container for extracted MIDI features."""
    chords: List[Chord] = field(default_factory=list)
    chroma_vector: np.ndarray = field(default_factory=lambda: np.zeros(12))
    temporal_vector: np.ndarray = field(default_factory=lambda: np.zeros(10))
    duration: float = 0.0
    tempo: float = 120.0


class MidiChordParser:
    """Parses MIDI files to extract chord sequences using music21."""

    def __init__(self, config: Optional[VectorizationConfig] = None):
        self.config = config or VectorizationConfig()

    def parse_midi_to_chords(self, midi_file: str) -> List[Chord]:
        """
        Parse MIDI file and extract chord sequence.

        Args:
            midi_file: Path to MIDI file

        Returns:
            List of Chord objects representing the progression
        """
        try:
            # Load MIDI file
            score = converter.parse(midi_file)

            # Extract chord sequence
            chords = []
            if isinstance(score, stream.Score):
                parts = score.parts
            else:
                # If it's a single Part, treat it as the only part
                parts = [score]

            for part in parts:
                chords.extend(self._extract_chords_from_part(part))

            return chords

        except Exception as e:
            print(f"Error parsing MIDI file {midi_file}: {e}")
            return []

    def _extract_chords_from_part(self, part) -> List[Chord]:
        """Extract chords from a single part."""
        chords = []

        # Get all notes and chords at each offset
        offset_groups = defaultdict(list)

        for element in part.flatten():
            if isinstance(element, (note.Note, m21_chord.Chord)):
                offset_groups[element.offset].append(element)

        # Convert simultaneous notes to chords
        for offset, elements in sorted(offset_groups.items()):
            if len(elements) > 1:
                # Multiple notes/chords at same time
                pitches = []
                for elem in elements:
                    if isinstance(elem, note.Note):
                        pitches.append(elem.pitch.midi)
                    elif isinstance(elem, m21_chord.Chord):
                        pitches.extend([p.midi for p in elem.pitches])

                if pitches:
                    chord_obj = self._pitches_to_chord(pitches)
                    if chord_obj:
                        chords.append(chord_obj)
            elif elements:
                # Single note or chord
                elem = elements[0]
                if isinstance(elem, m21_chord.Chord):
                    pitches = [p.midi for p in elem.pitches]
                    chord_obj = self._pitches_to_chord(pitches)
                    if chord_obj:
                        chords.append(chord_obj)

        return chords

    def _pitches_to_chord(self, pitches: List[int]) -> Optional[Chord]:
        """Convert MIDI pitches to Chord object."""
        if not pitches:
            return None

        # Sort pitches
        pitches = sorted(set(pitches))

        # Find root (lowest pitch)
        root_midi = pitches[0] % 12
        root_note = midi_to_note(pitches[0])

        # Calculate intervals from root
        intervals = [(p - pitches[0]) % 12 for p in pitches]

        # Determine chord quality
        quality = self._intervals_to_quality(intervals)

        return Chord(root_note, quality)

    def _intervals_to_quality(self, intervals: List[int]) -> str:
        """Map intervals to chord quality string."""
        # Common chord qualities by interval pattern
        quality_map = {
            (0, 4, 7): 'maj',
            (0, 3, 7): 'min',
            (0, 4, 7, 10): '7',
            (0, 3, 7, 10): 'min7',
            (0, 4, 7, 11): 'maj7',
            (0, 3, 6): 'dim',
            (0, 4, 8): 'aug',
            (0, 5, 7): 'sus4',
            (0, 2, 7): 'sus2',
        }

        intervals_tuple = tuple(sorted(set(intervals)))
        return quality_map.get(intervals_tuple, 'maj')  # Default to major


class ChordVectorizer:
    """Creates vector embeddings for chord sequences."""

    def __init__(self, config: Optional[VectorizationConfig] = None):
        self.config = config or VectorizationConfig()
        self.chord_vocabulary = self._build_chord_vocabulary()

    def _build_chord_vocabulary(self) -> Dict[str, int]:
        """Build vocabulary of possible chords."""
        vocab = {}
        roots = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        qualities = ['maj', 'min', 'dim', 'aug', 'sus4', 'sus2', '7', 'maj7', 'min7']

        idx = 0
        for root in roots:
            for quality in qualities:
                vocab[f"{root}{quality}"] = idx
                idx += 1

        return vocab

    def vectorize_chords(self, chords: List[Chord]) -> np.ndarray:
        """
        Convert chord sequence to vector embedding.

        Args:
            chords: List of Chord objects

        Returns:
            Vector embedding of shape (embedding_dim,)
        """
        if not chords:
            return np.zeros(self.config.chord_embedding_dim)

        # Convert chords to indices
        chord_indices = []
        for chord in chords[:self.config.max_sequence_length]:
            chord_str = str(chord)
            idx = self.chord_vocabulary.get(chord_str, 0)
            chord_indices.append(idx)

        # Pad or truncate to fixed length
        while len(chord_indices) < self.config.max_sequence_length:
            chord_indices.append(0)

        chord_indices = chord_indices[:self.config.max_sequence_length]

        # Simple embedding: one-hot style with compression
        embedding = np.zeros(self.config.chord_embedding_dim)
        for i, idx in enumerate(chord_indices):
            # Use sinusoidal encoding for position and chord index
            pos_encoded = np.sin(2 * np.pi * i / self.config.max_sequence_length)
            chord_encoded = np.cos(2 * np.pi * idx / len(self.chord_vocabulary))
            # Add position and chord information to embedding
            embedding[i % self.config.chord_embedding_dim] += pos_encoded
            embedding[(i + idx) % self.config.chord_embedding_dim] += chord_encoded

        # Normalize
        if np.linalg.norm(embedding) > 0:
            embedding = embedding / np.linalg.norm(embedding)

        return embedding


class ChromaVectorizer:
    """Extracts chroma vectors (pitch class distributions) from MIDI."""

    def __init__(self, config: Optional[VectorizationConfig] = None):
        self.config = config or VectorizationConfig()

    def vectorize_chroma(self, midi_file: str) -> np.ndarray:
        """
        Extract chroma vector from MIDI file.

        Args:
            midi_file: Path to MIDI file

        Returns:
            12-dimensional chroma vector
        """
        try:
            score = converter.parse(midi_file)

            # Extract all pitches
            pitches = []
            if isinstance(score, stream.Score):
                parts = score.parts
            else:
                # If it's a single Part, treat it as the only part
                parts = [score]

            for part in parts:
                for element in part.flatten():
                    if isinstance(element, note.Note):
                        pitches.append(element.pitch.midi % 12)
                    elif isinstance(element, m21_chord.Chord):
                        pitches.extend([p.midi % 12 for p in element.pitches])

            # Count pitch classes
            chroma = np.zeros(12)
            for pitch_class in pitches:
                chroma[pitch_class] += 1

            # Normalize
            total = np.sum(chroma)
            if total > 0:
                chroma = chroma / total

            return chroma

        except Exception as e:
            print(f"Error extracting chroma from {midi_file}: {e}")
            return np.zeros(12)


class TemporalVectorizer:
    """Extracts temporal features from MIDI files."""

    def __init__(self, config: Optional[VectorizationConfig] = None):
        self.config = config or VectorizationConfig()

    def vectorize_temporal(self, midi_file: str) -> np.ndarray:
        """
        Extract temporal features from MIDI file.

        Args:
            midi_file: Path to MIDI file

        Returns:
            Vector of temporal features
        """
        try:
            score = converter.parse(midi_file)

            # Extract tempo
            tempo_mark = score.flatten().getElementsByClass(tempo.MetronomeMark)
            tempo_bpm = 120.0
            if tempo_mark:
                tempo_bpm = float(tempo_mark[0].number)

            # Extract note durations
            durations = []
            offsets = []

            if isinstance(score, stream.Score):
                parts = score.parts
            else:
                # If it's a single Part, treat it as the only part
                parts = [score]

            for part in parts:
                for element in part.flatten():
                    if isinstance(element, (note.Note, m21_chord.Chord)):
                        durations.append(float(element.duration.quarterLength))
                        offsets.append(float(element.offset))

            # Calculate temporal features
            features = []

            if durations:
                # Duration statistics
                features.extend([
                    np.mean(durations),
                    np.std(durations),
                    np.min(durations),
                    np.max(durations),
                ])

                # Rhythm regularity (coefficient of variation)
                if np.mean(durations) > 0:
                    features.append(np.std(durations) / np.mean(durations))
                else:
                    features.append(0.0)

            else:
                features.extend([0.0] * 5)

            # Tempo
            features.append(tempo_bpm / 200.0)  # Normalize

            # Pad to fixed size
            while len(features) < 10:
                features.append(0.0)

            return np.array(features[:10])

        except Exception as e:
            print(f"Error extracting temporal features from {midi_file}: {e}")
            return np.zeros(10)


class CompositeVectorizer:
    """Combines multiple vectorizers into composite representation."""

    def __init__(self, config: Optional[VectorizationConfig] = None):
        self.config = config or VectorizationConfig()
        self.chord_vectorizer = ChordVectorizer(self.config)
        self.chroma_vectorizer = ChromaVectorizer(self.config)
        self.temporal_vectorizer = TemporalVectorizer(self.config)

    def vectorize_midi_file(self, midi_file: str) -> np.ndarray:
        """
        Create composite vector representation of MIDI file.

        Args:
            midi_file: Path to MIDI file

        Returns:
            Composite vector embedding
        """
        # Extract features
        parser = MidiChordParser(self.config)
        chords = parser.parse_midi_to_chords(midi_file)

        chord_vector = self.chord_vectorizer.vectorize_chords(chords)
        chroma_vector = self.chroma_vectorizer.vectorize_chroma(midi_file)
        temporal_vector = self.temporal_vectorizer.vectorize_temporal(midi_file)

        # Combine vectors
        if self.config.aggregation_method == 'concat':
            composite = np.concatenate([chord_vector, chroma_vector, temporal_vector])
        elif self.config.aggregation_method == 'mean':
            # Weighted average
            weights = [0.5, 0.3, 0.2]  # Chord, chroma, temporal weights
            composite = (weights[0] * chord_vector +
                        weights[1] * chroma_vector +
                        weights[2] * temporal_vector)
        else:  # 'max'
            composite = np.maximum(chord_vector, np.maximum(chroma_vector, temporal_vector))

        # Normalize final vector
        if self.config.normalize_vectors and np.linalg.norm(composite) > 0:
            composite = composite / np.linalg.norm(composite)

        return composite

    def vectorize_chord_sequence(self, chords: List[Chord]) -> np.ndarray:
        """
        Create vector representation from chord sequence only.

        Args:
            chords: List of Chord objects

        Returns:
            Vector embedding
        """
        chord_vector = self.chord_vectorizer.vectorize_chords(chords)

        # For chord-only, return the chord vector (normalized)
        if np.linalg.norm(chord_vector) > 0:
            chord_vector = chord_vector / np.linalg.norm(chord_vector)

        return chord_vector


class SimilarityComparator:
    """Computes similarity between MIDI file vectors using cosine similarity."""

    def __init__(self, vectorizer: Optional[CompositeVectorizer] = None):
        self.vectorizer = vectorizer or CompositeVectorizer()

    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)

    def compare_midi_files(self, midi_file1: str, midi_file2: str) -> float:
        """
        Compare two MIDI files using their vector representations.

        Args:
            midi_file1: Path to first MIDI file
            midi_file2: Path to second MIDI file

        Returns:
            Similarity score (0-1, higher = more similar)
        """
        vec1 = self.vectorizer.vectorize_midi_file(midi_file1)
        vec2 = self.vectorizer.vectorize_midi_file(midi_file2)

        return self.cosine_similarity(vec1, vec2)

    def compare_chord_sequences(self, chords1: List[Chord], chords2: List[Chord]) -> float:
        """
        Compare two chord sequences.

        Args:
            chords1: First chord sequence
            chords2: Second chord sequence

        Returns:
            Similarity score (0-1, higher = more similar)
        """
        vec1 = self.vectorizer.vectorize_chord_sequence(chords1)
        vec2 = self.vectorizer.vectorize_chord_sequence(chords2)

        return self.cosine_similarity(vec1, vec2)

    def batch_compare(self, midi_files: List[str]) -> np.ndarray:
        """
        Compute similarity matrix for batch of MIDI files.

        Args:
            midi_files: List of MIDI file paths

        Returns:
            Similarity matrix of shape (n_files, n_files)
        """
        n_files = len(midi_files)
        similarity_matrix = np.zeros((n_files, n_files))

        # Vectorize all files
        vectors = []
        for midi_file in midi_files:
            vec = self.vectorizer.vectorize_midi_file(midi_file)
            vectors.append(vec)

        # Compute pairwise similarities
        for i in range(n_files):
            for j in range(n_files):
                if i == j:
                    similarity_matrix[i, j] = 1.0  # Self-similarity
                else:
                    similarity_matrix[i, j] = self.cosine_similarity(vectors[i], vectors[j])

        return similarity_matrix


def find_similar_files(midi_files: List[str], target_file: str,
                      similarity_threshold: float = 0.7) -> List[Tuple[str, float]]:
    """
    Find MIDI files similar to target file.

    Args:
        midi_files: List of MIDI files to search
        target_file: Target MIDI file
        similarity_threshold: Minimum similarity score

    Returns:
        List of (filename, similarity_score) tuples, sorted by similarity
    """
    comparator = SimilarityComparator()

    similarities = []
    target_vec = comparator.vectorizer.vectorize_midi_file(target_file)

    for midi_file in midi_files:
        if midi_file != target_file:
            vec = comparator.vectorizer.vectorize_midi_file(midi_file)
            sim = comparator.cosine_similarity(target_vec, vec)
            if sim >= similarity_threshold:
                similarities.append((midi_file, sim))

    # Sort by similarity (descending)
    similarities.sort(key=lambda x: x[1], reverse=True)

    return similarities


# Integration with existing chord generator
def vectorize_generated_progression(chords: List[Chord],
                                  config: Optional[VectorizationConfig] = None) -> np.ndarray:
    """
    Vectorize a chord progression generated by the existing system.

    Args:
        chords: Generated chord sequence
        config: Vectorization configuration

    Returns:
        Vector embedding of the progression
    """
    vectorizer = CompositeVectorizer(config or VectorizationConfig())
    return vectorizer.vectorize_chord_sequence(chords)


if __name__ == "__main__":
    # Example usage
    config = VectorizationConfig()
    vectorizer = CompositeVectorizer(config)
    comparator = SimilarityComparator(vectorizer)

    # Example: Compare two generated MIDI files
    # (Assuming we have MIDI files from the generator)
    midi_files = [
        "chord_prog_20250916_230852_L8_C3_KC_R0.5_55552a64.mid",
        "chord_prog_20250916_230901_L4_C1_KC_R0.5_ba95dbb1.mid",
        "chord_prog_20250916_230907_L32_C5_KC_R0.5_5212ca02.mid"
    ]

    print("MIDI Vectorization Example")
    print("=" * 50)

    # Vectorize each file
    for midi_file in midi_files:
        if os.path.exists(midi_file):
            vec = vectorizer.vectorize_midi_file(midi_file)
            print(f"{midi_file}: vector shape {vec.shape}, norm {np.linalg.norm(vec):.3f}")

    # Batch similarity comparison
    if all(os.path.exists(f) for f in midi_files):
        similarity_matrix = comparator.batch_compare(midi_files)
        print("\nSimilarity Matrix:")
        print(similarity_matrix)