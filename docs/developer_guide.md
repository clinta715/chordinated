# ChordMaster Developer Guide

## Introduction

This developer guide provides comprehensive information for developers who want to understand the internal architecture, extend the system, or contribute to the ChordMaster project. It covers code organization, extension points, testing strategies, and performance considerations.

## Table of Contents

1. [Code Organization](#code-organization)
2. [Architecture Patterns](#architecture-patterns)
3. [Extension Points](#extension-points)
4. [Testing Strategies](#testing-strategies)
5. [Performance Considerations](#performance-considerations)
6. [Contributing Guidelines](#contributing-guidelines)
7. [Debugging and Profiling](#debugging-and-profiling)

## Code Organization

### Module Structure

The ChordMaster codebase is organized into several key modules:

```
chordmaster/
├── chord_progression_generator.py    # Main generation engine
├── midi_vector_database.py           # ChromaDB integration
├── midi_vectorizer.py                # Vectorization system
├── batch_generator.py                # Batch processing utilities
├── analysis_script.py                # Analysis tools
├── test_vectorizer.py                # Vectorizer tests
├── test_midi_vector_database.py      # Database tests
├── validate_midi_pipeline.py         # Pipeline validation
├── architecture_design.md            # Architecture documentation
├── docs/                             # Documentation
│   ├── api.md                       # API documentation
│   ├── user_guide.md                # User guide
│   └── developer_guide.md           # This file
└── midi_files/                       # Generated MIDI files
```

### Core Dependencies

```python
# Core dependencies
music21>=8.0.0          # MIDI processing and music theory
chromadb>=0.4.0         # Vector database and similarity search
numpy>=1.21.0           # Numerical computations

# Optional dependencies
matplotlib>=3.5.0       # Visualization
seaborn>=0.11.0         # Advanced plotting
fastapi>=0.68.0         # Web API (future)
uvicorn>=0.15.0         # ASGI server (future)
```

## Architecture Patterns

### Separation of Concerns

ChordMaster follows a clear separation of concerns pattern:

#### 1. Generation Layer (`chord_progression_generator.py`)
- **Responsibility**: Chord progression generation using Markov chains
- **Key Classes**:
  - `ChordProgressionGenerator`: Main generation interface
  - `ModeTransitionMatrixBuilder`: Transition matrix construction
  - `ModeAwareHarmonicConstraintChecker`: Harmonic validation
  - `GenerationConfig`: Configuration management

#### 2. Vectorization Layer (`midi_vectorizer.py`)
- **Responsibility**: Converting MIDI files and chord sequences to vector embeddings
- **Key Classes**:
  - `CompositeVectorizer`: Multi-modal vectorization
  - `ChordVectorizer`: Chord sequence embedding
  - `ChromaVectorizer`: Chroma feature extraction
  - `TemporalVectorizer`: Temporal feature extraction

#### 3. Storage Layer (`midi_vector_database.py`)
- **Responsibility**: Persistent storage and similarity search
- **Key Classes**:
  - `MidiVectorDatabase`: ChromaDB wrapper
  - `GenerationParameters`: Metadata container

#### 4. Analysis Layer (various scripts)
- **Responsibility**: MIDI analysis and batch processing
- **Key Classes**: Various utility classes for specific analysis tasks

### Design Patterns

#### Factory Pattern
Used for creating vectorizers and database connections:

```python
class CompositeVectorizer:
    """Factory for combining multiple vectorization strategies."""

    def __init__(self, config: Optional[VectorizationConfig] = None):
        self.config = config or VectorizationConfig()
        self.chord_vectorizer = ChordVectorizer(self.config)
        self.chroma_vectorizer = ChromaVectorizer(self.config)
        self.temporal_vectorizer = TemporalVectorizer(self.config)
```

#### Strategy Pattern
Used for different vectorization and similarity strategies:

```python
class VectorizationConfig:
    """Strategy configuration for vectorization approaches."""

    aggregation_method: str = 'concat'  # 'mean', 'max', 'concat'
    # ... other strategy parameters
```

#### Observer Pattern
Used for constraint checking and validation:

```python
class ModeAwareHarmonicConstraintChecker:
    """Observer pattern for harmonic constraint validation."""

    def is_valid_transition(self, from_degree: ScaleDegreeChord,
                           to_degree: ScaleDegreeChord) -> bool:
        # Observes and validates chord transitions
        pass
```

### Data Flow Architecture

```mermaid
graph TD
    A[User Input] --> B[Configuration]
    B --> C[Chord Generator]
    C --> D[Markov Engine]
    D --> E[Constraint Checker]
    E --> F[Vectorization]
    F --> G[Database Storage]
    G --> H[Similarity Search]

    I[Batch Processor] --> C
    J[MIDI Analyzer] --> F
    K[Validation Tools] --> E
```

## Extension Points

### Adding New Musical Modes

#### 1. Define New Mode
```python
# In chord_progression_generator.py
class Mode(Enum):
    # Existing modes...
    CUSTOM_MODE = "custom_mode"

# Add intervals for new mode
MODE_INTERVALS = {
    # Existing intervals...
    Mode.CUSTOM_MODE: [0, 2, 3, 6, 7, 9, 11],  # Custom intervals
}

# Add quality mappings
MODE_QUALITIES = {
    # Existing qualities...
    Mode.CUSTOM_MODE: ['maj', 'min', 'min', 'maj', 'maj', 'min', 'dim'],
}
```

#### 2. Extend Constraint System
```python
class CustomModeConstraintChecker(ModeAwareHarmonicConstraintChecker):
    def _load_mode_constraints(self) -> List[str]:
        constraints = super()._load_mode_constraints()
        constraints.append('custom_mode_specific_rules')
        return constraints

    def is_valid_transition(self, from_degree: ScaleDegreeChord,
                           to_degree: ScaleDegreeChord) -> bool:
        # Add custom validation for your mode
        if self.mode == Mode.CUSTOM_MODE:
            # Custom validation logic
            pass
        return super().is_valid_transition(from_degree, to_degree)
```

#### 3. Add Sample Progressions
```python
# Add to SAMPLE_CHORD_PROGRESSIONS
SAMPLE_CHORD_PROGRESSIONS = {
    # Existing progressions...
    Mode.CUSTOM_MODE: [
        [ScaleDegreeChord(1, 'maj'), ScaleDegreeChord(4, 'maj')],
        [ScaleDegreeChord(1, 'maj'), ScaleDegreeChord(5, 'min'), ScaleDegreeChord(6, 'maj')],
    ],
}
```

### Adding New Chord Qualities

#### 1. Define Quality Intervals
```python
# Add to QUALITY_INTERVALS
QUALITY_INTERVALS = {
    # Existing qualities...
    'custom7': [0, 4, 7, 10, 14],  # Custom chord intervals
    'altered': [0, 4, 6, 8, 10],    # Altered dominant
}
```

#### 2. Update Vectorizer Vocabulary
```python
class ChordVectorizer:
    def _build_chord_vocabulary(self) -> Dict[str, int]:
        vocab = {}
        roots = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        qualities = ['maj', 'min', 'dim', 'aug', 'sus4', 'sus2', '7', 'maj7', 'min7', 'custom7', 'altered']

        idx = 0
        for root in roots:
            for quality in qualities:
                vocab[f"{root}{quality}"] = idx
                idx += 1

        return vocab
```

### Adding New Vectorization Features

#### 1. Create New Vectorizer
```python
class CustomVectorizer:
    """Custom vectorization strategy."""

    def __init__(self, config: Optional[VectorizationConfig] = None):
        self.config = config or VectorizationConfig()

    def vectorize(self, midi_file: str) -> np.ndarray:
        # Custom vectorization logic
        features = self.extract_custom_features(midi_file)
        return np.array(features)

    def extract_custom_features(self, midi_file: str) -> List[float]:
        # Extract your custom features
        return [feature1, feature2, feature3]
```

#### 2. Integrate with Composite Vectorizer
```python
class CompositeVectorizer:
    def __init__(self, config: Optional[VectorizationConfig] = None):
        self.config = config or VectorizationConfig()
        self.chord_vectorizer = ChordVectorizer(self.config)
        self.chroma_vectorizer = ChromaVectorizer(self.config)
        self.temporal_vectorizer = TemporalVectorizer(self.config)
        self.custom_vectorizer = CustomVectorizer(self.config)  # New vectorizer

    def vectorize_midi_file(self, midi_file: str) -> np.ndarray:
        # Existing vectorizers...
        chord_vector = self.chord_vectorizer.vectorize_chords(chords)
        chroma_vector = self.chroma_vectorizer.vectorize_chroma(midi_file)
        temporal_vector = self.temporal_vectorizer.vectorize_temporal(midi_file)
        custom_vector = self.custom_vectorizer.vectorize(midi_file)

        # Combine with new vector
        if self.config.aggregation_method == 'concat':
            composite = np.concatenate([chord_vector, chroma_vector, temporal_vector, custom_vector])
        # ... other aggregation methods

        return composite
```

### Adding New Similarity Metrics

#### 1. Create Custom Comparator
```python
class CustomSimilarityComparator:
    """Custom similarity measurement strategy."""

    def __init__(self, vectorizer: CompositeVectorizer):
        self.vectorizer = vectorizer

    def custom_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Implement your custom similarity metric."""
        # Example: weighted Euclidean distance
        weights = np.array([1.0, 0.8, 0.6, 0.4])  # Different weights for different features
        diff = vec1 - vec2
        weighted_diff = diff * weights[:len(diff)]
        distance = np.sqrt(np.sum(weighted_diff ** 2))
        return 1.0 / (1.0 + distance)  # Convert to similarity

    def compare_midi_files(self, midi_file1: str, midi_file2: str) -> float:
        vec1 = self.vectorizer.vectorize_midi_file(midi_file1)
        vec2 = self.vectorizer.vectorize_midi_file(midi_file2)
        return self.custom_similarity(vec1, vec2)
```

#### 2. Extend Existing Comparator
```python
class SimilarityComparator:
    def __init__(self, vectorizer: Optional[CompositeVectorizer] = None):
        self.vectorizer = vectorizer or CompositeVectorizer()

    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Existing cosine similarity."""
        return self._cosine_similarity(vec1, vec2)

    def custom_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """New custom similarity metric."""
        return self._custom_similarity(vec1, vec2)

    def get_best_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> Tuple[str, float]:
        """Choose best similarity method."""
        cosine_sim = self.cosine_similarity(vec1, vec2)
        custom_sim = self.custom_similarity(vec1, vec2)

        if cosine_sim > custom_sim:
            return ("cosine", cosine_sim)
        else:
            return ("custom", custom_sim)
```

## Testing Strategies

### Unit Testing

#### Testing Individual Components
```python
import unittest
from chord_progression_generator import Chord, Key, Mode, ChordProgressionGenerator

class TestChordProgressionGenerator(unittest.TestCase):
    def setUp(self):
        self.generator = ChordProgressionGenerator()

    def test_chord_generation_basic(self):
        """Test basic chord generation functionality."""
        chords = self.generator.generate(length=4, complexity=1)
        self.assertEqual(len(chords), 4)
        self.assertIsInstance(chords[0], Chord)

    def test_chord_generation_with_key(self):
        """Test generation with specific key."""
        key = Key('C', Mode.MAJOR)
        chords = self.generator.generate(length=4, key=key)

        # Verify all chords are in the correct key
        for chord in chords:
            self.assertIn(chord.root, ['C', 'D', 'E', 'F', 'G', 'A', 'B'])

    def test_constraint_enforcement(self):
        """Test that harmonic constraints are enforced."""
        # This would test that invalid transitions are avoided
        pass
```

#### Testing Vectorization
```python
import unittest
import numpy as np
from midi_vectorizer import CompositeVectorizer, ChordVectorizer

class TestVectorization(unittest.TestCase):
    def setUp(self):
        self.vectorizer = CompositeVectorizer()

    def test_vector_normalization(self):
        """Test that vectors are properly normalized."""
        # Create test chord sequence
        chords = [
            Chord('C', 'maj'),
            Chord('F', 'maj'),
            Chord('G', 'maj')
        ]

        vector = self.vectorizer.vectorize_chord_sequence(chords)
        norm = np.linalg.norm(vector)

        # Vector should be normalized (L2 norm = 1)
        self.assertAlmostEqual(norm, 1.0, places=5)

    def test_vector_consistency(self):
        """Test that identical inputs produce identical vectors."""
        chords1 = [Chord('C', 'maj'), Chord('F', 'maj')]
        chords2 = [Chord('C', 'maj'), Chord('F', 'maj')]

        vector1 = self.vectorizer.vectorize_chord_sequence(chords1)
        vector2 = self.vectorizer.vectorize_chord_sequence(chords2)

        np.testing.assert_array_almost_equal(vector1, vector2)
```

### Integration Testing

#### Testing Complete Workflows
```python
class TestIntegration(unittest.TestCase):
    def test_generation_to_storage_workflow(self):
        """Test complete workflow from generation to storage."""
        from midi_vector_database import MidiVectorDatabase

        # Generate progression
        generator = ChordProgressionGenerator()
        chords = generator.generate(length=4, complexity=2)

        # Vectorize
        vector = self.vectorizer.vectorize_chord_sequence(chords)

        # Store in database
        db = MidiVectorDatabase("./test_db", "test_collection")
        success = db.store_vector("test_prog", vector, "test.mid")

        self.assertTrue(success)

        # Retrieve and verify
        retrieved = db.retrieve_vector("test_prog")
        self.assertIsNotNone(retrieved)

    def test_similarity_search_workflow(self):
        """Test similarity search with generated progressions."""
        db = MidiVectorDatabase("./test_db", "test_collection")

        # Generate and store multiple progressions
        for i in range(5):
            chords = generator.generate(length=4, complexity=2, seed=i)
            vector = self.vectorizer.vectorize_chord_sequence(chords)
            db.store_vector(f"prog_{i}", vector, f"prog_{i}.mid")

        # Test similarity search
        query_chords = generator.generate(length=4, complexity=2, seed=0)
        query_vector = self.vectorizer.vectorize_chord_sequence(query_chords)

        results = db.similarity_search(query_vector, n_results=3)
        self.assertEqual(len(results), 3)
```

### Performance Testing

#### Benchmarking
```python
import time
import cProfile
from memory_profiler import profile

class PerformanceTests:
    def benchmark_generation(self):
        """Benchmark chord generation performance."""
        generator = ChordProgressionGenerator()

        start_time = time.time()
        for _ in range(100):
            chords = generator.generate(length=16, complexity=4)
        end_time = time.time()

        avg_time = (end_time - start_time) / 100
        print(f"Average generation time: {avg_time:.4f} seconds")

    def benchmark_vectorization(self):
        """Benchmark vectorization performance."""
        vectorizer = CompositeVectorizer()

        # Profile vectorization
        pr = cProfile.Profile()
        pr.enable()

        for _ in range(50):
            vector = vectorizer.vectorize_midi_file("test_file.mid")

        pr.disable()
        pr.print_stats(sort='cumulative')

    @profile
    def benchmark_database_operations(self):
        """Benchmark database operations with memory profiling."""
        db = MidiVectorDatabase("./test_db", "test_collection")

        # Test batch operations
        vectors_data = []
        for i in range(100):
            vector = np.random.random(128)  # Mock vector
            vectors_data.append({
                'id': f'vec_{i}',
                'vector': vector,
                'filename': f'test_{i}.mid'
            })

        stored_count = db.store_vectors_batch(vectors_data)
        print(f"Stored {stored_count} vectors")
```

## Performance Considerations

### Memory Management

#### Vector Memory Usage
```python
# Monitor memory usage during vector operations
import psutil
import os

def get_memory_usage():
    """Get current memory usage in MB."""
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024

class MemoryEfficientVectorDatabase:
    def store_vectors_batch_chunked(self, vectors_data: List[Dict], chunk_size: int = 100):
        """Store vectors in chunks to manage memory."""
        total_stored = 0

        for i in range(0, len(vectors_data), chunk_size):
            chunk = vectors_data[i:i+chunk_size]

            # Clear memory after processing
            if i > 0:
                del vectors_data[i-chunk_size:i]

            # Process chunk
            stored = self.store_vectors_batch(chunk)
            total_stored += stored

            # Log memory usage
            memory_mb = get_memory_usage()
            print(f"Processed chunk {i//chunk_size}, Memory: {memory_mb:.1f} MB")

        return total_stored
```

#### Database Performance
```python
class OptimizedVectorDatabase(MidiVectorDatabase):
    def optimized_similarity_search(self, query_vector: np.ndarray,
                                   n_results: int = 5,
                                   where: Optional[Dict] = None,
                                   batch_size: int = 1000) -> List[Dict]:
        """
        Optimized similarity search with batching for large databases.
        """
        if not where:
            # For large databases, use pre-filtering
            # This is a simplified example
            all_ids = self._get_all_ids()

            # Pre-filter by metadata if possible
            candidate_ids = self._filter_candidates(all_ids, where)

            # Process in batches
            all_results = []
            for i in range(0, len(candidate_ids), batch_size):
                batch_ids = candidate_ids[i:i+batch_size]
                batch_results = self._batch_similarity_search(query_vector, batch_ids)
                all_results.extend(batch_results)

            # Sort and return top results
            all_results.sort(key=lambda x: x['distance'])
            return all_results[:n_results]

        else:
            # Use standard search for filtered queries
            return self.similarity_search(query_vector, n_results, where)
```

### Scalability Considerations

#### Database Scaling
```python
class ScalableVectorDatabase:
    def __init__(self, base_directory: str, max_collection_size: int = 10000):
        self.base_directory = Path(base_directory)
        self.max_collection_size = max_collection_size
        self.collections: Dict[str, MidiVectorDatabase] = {}

    def store_vector_auto_scale(self, vector_id: str, vector: np.ndarray,
                               filename: str, metadata: Dict = None) -> bool:
        """Store vector with automatic collection scaling."""
        # Determine which collection to use
        collection_id = self._get_collection_for_vector(vector_id)

        # Create collection if needed
        if collection_id not in self.collections:
            collection_dir = self.base_directory / f"collection_{collection_id}"
            self.collections[collection_id] = MidiVectorDatabase(
                str(collection_dir), f"vectors_{collection_id}"
            )

        # Store in appropriate collection
        return self.collections[collection_id].store_vector(vector_id, vector, filename, metadata)

    def _get_collection_for_vector(self, vector_id: str) -> str:
        """Determine collection ID based on vector characteristics."""
        # Simple hash-based distribution
        import hashlib
        hash_obj = hashlib.md5(vector_id.encode())
        hash_int = int(hash_obj.hexdigest()[:8], 16)
        collection_id = hash_int % (self.max_collection_size // 1000)
        return f"{collection_id:03d}"
```

#### Parallel Processing
```python
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Callable

class ParallelProcessor:
    def __init__(self, max_workers: int = None):
        self.max_workers = max_workers or min(32, os.cpu_count() + 4)

    def parallel_vectorize(self, midi_files: List[str],
                          vectorizer: CompositeVectorizer) -> List[np.ndarray]:
        """Vectorize multiple files in parallel."""
        vectors = [None] * len(midi_files)

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_index = {
                executor.submit(vectorizer.vectorize_midi_file, midi_file): i
                for i, midi_file in enumerate(midi_files)
            }

            # Collect results as they complete
            for future in as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    vectors[index] = future.result()
                except Exception as e:
                    print(f"Error processing {midi_files[index]}: {e}")

        return vectors

    def parallel_similarity_search(self, db: MidiVectorDatabase,
                                  query_vectors: List[np.ndarray],
                                  n_results: int = 5) -> List[List[Dict]]:
        """Perform multiple similarity searches in parallel."""
        results = [None] * len(query_vectors)

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_index = {
                executor.submit(db.similarity_search, qv, n_results): i
                for i, qv in enumerate(query_vectors)
            }

            for future in as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    results[index] = future.result()
                except Exception as e:
                    print(f"Error in similarity search {index}: {e}")

        return results
```

## Contributing Guidelines

### Code Style

#### PEP 8 Compliance
```python
# Use descriptive variable names
chord_progression_length = 16  # Not: cpl = 16

# Use meaningful function names
def generate_chord_progression_with_constraints(length: int, complexity: int) -> List[Chord]:
    # Not: def gen_cp(l, c)

# Constants in UPPER_CASE
MAX_SEQUENCE_LENGTH = 32
DEFAULT_COMPLEXITY = 3
```

#### Type Hints
```python
from typing import List, Dict, Optional, Tuple, Union

def process_chord_sequence(chords: List[Chord],
                          config: Optional[Dict[str, Any]] = None) -> np.ndarray:
    """Process chord sequence with optional configuration.

    Args:
        chords: List of Chord objects to process
        config: Optional configuration dictionary

    Returns:
        Numpy array containing processed vector

    Raises:
        ValueError: If chord sequence is invalid
    """
    pass
```

#### Documentation
```python
class ChordVectorizer:
    """Creates vector embeddings for chord sequences.

    This class implements multiple strategies for converting chord sequences
    into numerical vectors suitable for similarity comparison and machine
    learning applications.

    Attributes:
        config: VectorizationConfig object containing parameters
        vocabulary: Dictionary mapping chord strings to indices

    Examples:
        >>> vectorizer = ChordVectorizer()
        >>> chords = [Chord('C', 'maj'), Chord('F', 'maj')]
        >>> vector = vectorizer.vectorize_chords(chords)
        >>> print(vector.shape)
        (32,)
    """

    def __init__(self, config: Optional[VectorizationConfig] = None):
        """Initialize vectorizer with configuration.

        Args:
            config: Optional configuration object
        """
        pass
```

### Version Control

#### Git Workflow
```bash
# Feature branch workflow
git checkout main
git pull origin main
git checkout -b feature/new-chord-quality

# Make changes
# ... edit files ...

# Commit changes
git add .
git commit -m "Add support for custom chord quality

- Added new chord quality intervals
- Updated vectorizer vocabulary
- Added tests for new quality
- Updated documentation"

# Push and create pull request
git push origin feature/new-chord-quality
```

#### Commit Message Format
```bash
# Good commit messages
"Add support for 9th and 11th chord extensions"
"Fix vector normalization in ChromaVectorizer"
"Refactor constraint checking for better performance"
"Add comprehensive tests for MIDI vectorization"

# Avoid vague messages
"Update code"
"Fix bug"
"Add feature"
```

### Testing Requirements

#### Test Coverage
```python
# Aim for high test coverage
def test_new_chord_quality():
    """Test new chord quality implementation."""
    # Test basic functionality
    chord = Chord('C', 'custom7')
    self.assertEqual(str(chord), 'Ccustom7')

    # Test vectorization
    vectorizer = ChordVectorizer()
    vector = vectorizer.vectorize_chords([chord])
    self.assertEqual(vector.shape, (32,))

    # Test database storage and retrieval
    db = MidiVectorDatabase("./test_db", "test")
    test_vector = np.random.random(128)
    success = db.store_vector("test", test_vector, "test.mid")
    self.assertTrue(success)
```

#### Integration Tests
```python
def test_full_pipeline_integration():
    """Test complete pipeline from generation to similarity search."""
    # 1. Generate progression
    generator = ChordProgressionGenerator()
    chords = generator.generate(length=8, complexity=3)

    # 2. Vectorize
    vectorizer = CompositeVectorizer()
    vector = vectorizer.vectorize_chord_sequence(chords)

    # 3. Store in database
    db = MidiVectorDatabase("./integration_test_db", "integration_test")
    success = db.store_vector("integration_test", vector, "test.mid")
    self.assertTrue(success)

    # 4. Search for similar
    results = db.similarity_search(vector, n_results=1)
    self.assertEqual(len(results), 1)

    # 5. Verify self-similarity
    self.assertAlmostEqual(results[0]['distance'], 0.0, places=5)
```

## Debugging and Profiling

### Debug Logging

#### Structured Logging
```python
import logging
from typing import Optional

class DebuggableChordGenerator:
    def __init__(self, debug_level: str = "INFO"):
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(getattr(logging, debug_level))

        # Create console handler
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)

    def generate(self, length: int = 8, complexity: int = 3) -> List[Chord]:
        self.logger.info(f"Starting generation: length={length}, complexity={complexity}")

        # Generation logic with debug logging
        self.logger.debug("Building transition matrix")
        matrix = self._build_transition_matrix()

        self.logger.debug("Selecting starting chord")
        start_chord = self._select_start_chord()

        chords = [start_chord]
        self.logger.debug(f"Added starting chord: {start_chord}")

        for i in range(1, length):
            next_chord = self._select_next_chord(chords, matrix)
            chords.append(next_chord)
            self.logger.debug(f"Added chord {i+1}: {next_chord}")

        self.logger.info(f"Generation complete: {len(chords)} chords")
        return chords
```

### Performance Profiling

#### Using cProfile
```python
import cProfile
import pstats
from io import StringIO

def profile_chord_generation():
    """Profile chord generation performance."""
    generator = ChordProgressionGenerator()

    # Profile multiple generations
    pr = cProfile.Profile()
    pr.enable()

    for _ in range(100):
        chords = generator.generate(length=16, complexity=4)

    pr.disable()

    # Analyze results
    s = StringIO()
    ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
    ps.print_stats()

    print(s.getvalue())

# Run profiling
profile_chord_generation()
```

#### Memory Profiling
```python
from memory_profiler import profile
import tracemalloc

class MemoryAwareGenerator:
    @profile
    def generate_with_memory_profiling(self, length: int = 16):
        """Generate progression with memory profiling."""
        tracemalloc.start()

        # Generation code
        chords = self._generate_internal(length)

        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        print(f"Current memory: {current / 1024 / 1024:.2f} MB")
        print(f"Peak memory: {peak / 1024 / 1024:.2f} MB")

        return chords

    def _generate_internal(self, length: int):
        # Clear intermediate variables to save memory
        transition_matrix = self._build_transition_matrix()
        chords = []

        for i in range(length):
            if i == 0:
                chord = self._select_start_chord()
            else:
                chord = self._select_next_chord(chords, transition_matrix)

            chords.append(chord)

            # Clear matrix after use to save memory
            if i == length // 2:
                del transition_matrix

        return chords
```

### Error Handling and Diagnostics

#### Comprehensive Error Reporting
```python
class DiagnosticGenerator:
    def __init__(self):
        self.diagnostics = []

    def generate_with_diagnostics(self, length: int, complexity: int) -> Dict:
        """Generate with comprehensive diagnostics."""
        start_time = time.time()
        self.diagnostics = []

        try:
            self._log_diagnostic("Starting generation", {
                'length': length,
                'complexity': complexity
            })

            # Step 1: Build transition matrix
            matrix_start = time.time()
            transition_matrix = self._build_transition_matrix()
            matrix_time = time.time() - matrix_start
            self._log_diagnostic("Transition matrix built", {
                'build_time': matrix_time,
                'matrix_size': len(transition_matrix)
            })

            # Step 2: Generate progression
            chords = []
            generation_start = time.time()

            for i in range(length):
                chord_start = time.time()
                chord = self._select_chord_step(i, chords, transition_matrix)
                chords.append(chord)
                chord_time = time.time() - chord_start

                self._log_diagnostic(f"Chord {i+1} generated", {
                    'chord': str(chord),
                    'generation_time': chord_time
                })

            generation_time = time.time() - generation_start

            total_time = time.time() - start_time
            self._log_diagnostic("Generation complete", {
                'total_time': total_time,
                'generation_time': generation_time,
                'chords_generated': len(chords)
            })

            return {
                'success': True,
                'chords': chords,
                'diagnostics': self.diagnostics,
                'total_time': total_time
            }

        except Exception as e:
            self._log_diagnostic("Generation failed", {
                'error': str(e),
                'error_type': type(e).__name__,
                'partial_chords': len(chords) if 'chords' in locals() else 0
            })

            return {
                'success': False,
                'error': str(e),
                'diagnostics': self.diagnostics
            }

    def _log_diagnostic(self, message: str, data: Dict):
        """Log diagnostic information."""
        self.diagnostics.append({
            'timestamp': time.time(),
            'message': message,
            'data': data
        })
```

This developer guide provides comprehensive information for extending and contributing to the ChordMaster project. For specific implementation details, refer to the individual module docstrings and the API documentation.