# ChordMaster API Documentation

## Overview

This document provides comprehensive API documentation for the ChordMaster system, including all major classes, methods, parameters, and usage examples. The system is organized into several key modules:

- **Chord Progression Generation** (`chord_progression_generator.py`)
- **Vector Database** (`midi_vector_database.py`)
- **MIDI Vectorization** (`midi_vectorizer.py`)
- **Analysis Tools** (various analysis scripts)

## Table of Contents

1. [Core Classes](#core-classes)
2. [Chord Generation API](#chord-generation-api)
3. [Vector Database API](#vector-database-api)
4. [MIDI Vectorization API](#midi-vectorization-api)
5. [Analysis and Utility APIs](#analysis-and-utility-apis)
6. [Configuration Objects](#configuration-objects)
7. [Error Handling](#error-handling)

## Core Classes

### ChordProgressionGenerator

Main class for generating chord progressions using Markov chains with harmonic constraints.

#### Class Definition
```python
class ChordProgressionGenerator:
    """Main chord progression generation engine with harmonic constraints."""
```

#### Methods

##### `__init__(config: Optional[GenerationConfig] = None)`
Initialize the generator with optional configuration.

**Parameters:**
- `config` (GenerationConfig, optional): Configuration object for generation parameters

**Returns:**
- None

**Example:**
```python
from chordmaster.generator import ChordProgressionGenerator, GenerationConfig

config = GenerationConfig(
    length=8,
    complexity=3,
    randomness_factor=0.5
)
generator = ChordProgressionGenerator(config)
```

##### `generate(length: int = None, complexity: int = None, key: Key = None, randomness_factor: float = None) -> List[Chord]`
Generate a chord progression with specified parameters.

**Parameters:**
- `length` (int, optional): Number of chords (4-32). Uses config default if None
- `complexity` (int, optional): Complexity level (1-5). Uses config default if None
- `key` (Key, optional): Key object. Uses config default if None
- `randomness_factor` (float, optional): Randomness (0.0-1.0). Uses config default if None

**Returns:**
- `List[Chord]`: Generated chord progression

**Example:**
```python
chords = generator.generate(
    length=8,
    complexity=3,
    key=Key('C', Mode.MAJOR),
    randomness_factor=0.5
)
```

##### `set_starting_chord(chord: Chord) -> None`
Set the starting chord for generation.

**Parameters:**
- `chord` (Chord): Starting chord object

**Returns:**
- None

##### `apply_constraints(constraints: List[str]) -> None`
Apply custom constraint rules.

**Parameters:**
- `constraints` (List[str]): List of constraint names

**Returns:**
- None

### MidiVectorDatabase

Vector database implementation using ChromaDB for MIDI file storage and similarity search.

#### Class Definition
```python
class MidiVectorDatabase:
    """Vector database for MIDI files using ChromaDB."""
```

#### Methods

##### `__init__(persist_directory: str = "./midi_vectors_db", collection_name: str = "midi_vectors")`
Initialize the database with persistence settings.

**Parameters:**
- `persist_directory` (str): Directory for database storage
- `collection_name` (str): Name of the ChromaDB collection

**Example:**
```python
db = MidiVectorDatabase(
    persist_directory="./my_midi_db",
    collection_name="chord_progressions"
)
```

##### `store_vector(vector_id: str, vector: np.ndarray, filename: str, generation_params: Optional[Dict[str, Any]] = None, document: Optional[str] = None) -> bool`
Store a single vector with metadata.

**Parameters:**
- `vector_id` (str): Unique identifier for the vector
- `vector` (np.ndarray): Vector embedding to store
- `filename` (str): Original MIDI filename
- `generation_params` (Dict[str, Any], optional): Additional metadata
- `document` (str, optional): Associated document text

**Returns:**
- `bool`: True if successful, False otherwise

**Example:**
```python
import numpy as np
from chordmaster.vectorizers import CompositeVectorizer

vectorizer = CompositeVectorizer()
vector = vectorizer.vectorize_midi_file("progression.mid")

success = db.store_vector(
    vector_id="prog_001",
    vector=vector,
    filename="progression.mid",
    generation_params={"key": "C", "mode": "major"}
)
```

##### `store_vectors_batch(vectors_data: List[Dict[str, Any]]) -> int`
Store multiple vectors in a batch operation.

**Parameters:**
- `vectors_data` (List[Dict]): List of vector data dictionaries

**Returns:**
- `int`: Number of successfully stored vectors

**Example:**
```python
vectors_data = [
    {
        'id': 'prog_001',
        'vector': vector_001,
        'filename': 'progression_001.mid'
    },
    {
        'id': 'prog_002',
        'vector': vector_002,
        'filename': 'progression_002.mid'
    }
]

stored_count = db.store_vectors_batch(vectors_data)
```

##### `similarity_search(query_vector: np.ndarray, n_results: int = 5, where: Optional[Dict[str, Any]] = None, include_metadata: bool = True, include_document: bool = False) -> List[Dict[str, Any]]`
Perform similarity search against stored vectors.

**Parameters:**
- `query_vector` (np.ndarray): Query vector for search
- `n_results` (int): Number of results to return (default: 5)
- `where` (Dict[str, Any], optional): Metadata filters
- `include_metadata` (bool): Include metadata in results (default: True)
- `include_document` (bool): Include documents in results (default: False)

**Returns:**
- `List[Dict]`: Search results with similarity scores and metadata

**Example:**
```python
results = db.similarity_search(
    query_vector=query_embedding,
    n_results=10,
    where={"key": "C", "complexity": {"$gte": "3"}},
    include_metadata=True
)

for result in results:
    print(f"ID: {result['id']}, Distance: {result['distance']:.3f}")
    print(f"Metadata: {result['metadata']}")
```

##### `retrieve_vector(vector_id: str, include_metadata: bool = True, include_document: bool = False) -> Optional[Dict[str, Any]]`
Retrieve a specific vector by ID.

**Parameters:**
- `vector_id` (str): Vector ID to retrieve
- `include_metadata` (bool): Include metadata (default: True)
- `include_document` (bool): Include document (default: False)

**Returns:**
- `Dict[str, Any]` or None: Vector data if found

##### `get_collection_stats() -> Dict[str, Any]`
Get database statistics.

**Returns:**
- `Dict[str, Any]`: Collection statistics including total vectors

##### `delete_vector(vector_id: str) -> bool`
Delete a vector by ID.

**Parameters:**
- `vector_id` (str): Vector ID to delete

**Returns:**
- `bool`: True if successful, False otherwise

##### `reset_collection() -> None`
Reset the entire collection (deletes all data).

**Returns:**
- None

### CompositeVectorizer

Combines multiple vectorization approaches into composite embeddings.

#### Class Definition
```python
class CompositeVectorizer:
    """Combines multiple vectorizers into composite representation."""
```

#### Methods

##### `__init__(config: Optional[VectorizationConfig] = None)`
Initialize with vectorization configuration.

**Parameters:**
- `config` (VectorizationConfig, optional): Configuration object

##### `vectorize_midi_file(midi_file: str) -> np.ndarray`
Create composite vector from MIDI file.

**Parameters:**
- `midi_file` (str): Path to MIDI file

**Returns:**
- `np.ndarray`: Composite vector embedding

**Example:**
```python
vectorizer = CompositeVectorizer()
vector = vectorizer.vectorize_midi_file("my_progression.mid")
print(f"Vector shape: {vector.shape}")
```

##### `vectorize_chord_sequence(chords: List[Chord]) -> np.ndarray`
Create vector from chord sequence only.

**Parameters:**
- `chords` (List[Chord]): List of Chord objects

**Returns:**
- `np.ndarray`: Chord sequence embedding

### SimilarityComparator

Computes similarity between vectors using cosine similarity.

#### Class Definition
```python
class SimilarityComparator:
    """Computes similarity between MIDI file vectors."""
```

#### Methods

##### `cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float`
Calculate cosine similarity between two vectors.

**Parameters:**
- `vec1` (np.ndarray): First vector
- `vec2` (np.ndarray): Second vector

**Returns:**
- `float`: Similarity score (0.0-1.0)

**Example:**
```python
comparator = SimilarityComparator()
similarity = comparator.cosine_similarity(vector1, vector2)
print(f"Similarity: {similarity:.3f}")
```

##### `compare_midi_files(midi_file1: str, midi_file2: str) -> float`
Compare two MIDI files using their vector representations.

**Parameters:**
- `midi_file1` (str): Path to first MIDI file
- `midi_file2` (str): Path to second MIDI file

**Returns:**
- `float`: Similarity score

##### `batch_compare(midi_files: List[str]) -> np.ndarray`
Compute similarity matrix for multiple MIDI files.

**Parameters:**
- `midi_files` (List[str]): List of MIDI file paths

**Returns:**
- `np.ndarray`: Similarity matrix

## Configuration Objects

### GenerationConfig

Configuration for chord progression generation.

```python
@dataclass
class GenerationConfig:
    length: int = 8
    complexity: int = 3
    key: Key = field(default_factory=lambda: Key())
    tempo: int = 120
    allow_modulation: bool = False
    randomness_factor: float = 0.5
    use_extensions: bool = False
    start_degree: int = 1
    transition_order: int = 5
    seed: Optional[int] = None
```

### VectorizationConfig

Configuration for MIDI vectorization.

```python
@dataclass
class VectorizationConfig:
    chord_embedding_dim: int = 32
    max_sequence_length: int = 32
    chroma_bins: int = 12
    temporal_features: List[str] = field(default_factory=lambda: ['duration', 'tempo', 'rhythm'])
    aggregation_method: str = 'concat'  # 'mean', 'max', 'concat'
    normalize_vectors: bool = True
```

### Key

Represents a musical key with root and mode.

```python
@dataclass
class Key:
    root: str = 'C'  # 'C', 'D', etc.
    mode: Mode = Mode.MAJOR

    @property
    def root_midi(self) -> int: ...
    @property
    def scale_notes(self) -> List[str]: ...
```

### Chord

Represents a musical chord with root, quality, and extensions.

```python
@dataclass
class Chord:
    root: str  # 'C', 'D', etc.
    quality: str  # 'maj', 'min', 'dim', etc.
    extensions: List[str] = field(default_factory=list)
    inversion: int = 0

    @property
    def root_midi(self) -> int: ...
```

### Mode

Enumeration of supported musical modes.

```python
class Mode(Enum):
    MAJOR = "major"
    DORIAN = "dorian"
    PHRYGIAN = "phrygian"
    LYDIAN = "lydian"
    MIXOLYDIAN = "mixolydian"
    LOCRIAN = "locrian"
    HARMONIC_MINOR = "harmonic_minor"
    MINOR = "minor"
```

## Analysis and Utility APIs

### MidiChordParser

Parses MIDI files to extract chord sequences.

```python
class MidiChordParser:
    def parse_midi_to_chords(self, midi_file: str) -> List[Chord]: ...
    def _extract_chords_from_part(self, part) -> List[Chord]: ...
    def _pitches_to_chord(self, pitches: List[int]) -> Optional[Chord]: ...
    def _intervals_to_quality(self, intervals: List[int]) -> str: ...
```

### ChordVectorizer

Creates vector embeddings for chord sequences.

```python
class ChordVectorizer:
    def vectorize_chords(self, chords: List[Chord]) -> np.ndarray: ...
    def _build_chord_vocabulary(self) -> Dict[str, int]: ...
```

### ChromaVectorizer

Extracts chroma vectors from MIDI files.

```python
class ChromaVectorizer:
    def vectorize_chroma(self, midi_file: str) -> np.ndarray: ...
```

### TemporalVectorizer

Extracts temporal features from MIDI files.

```python
class TemporalVectorizer:
    def vectorize_temporal(self, midi_file: str) -> np.ndarray: ...
```

### ModeTransitionMatrixBuilder

Builds transition matrices from chord sequence data.

```python
class ModeTransitionMatrixBuilder:
    def __init__(self, sample_database: Dict[str, List[List[ScaleDegreeChord]]]): ...
    def build_from_data(self, chord_sequences: List[List[Chord]], max_order: int = 5): ...
    def get_next_chord_probabilities(self, current_state: Tuple[Chord, ...]) -> Dict[Chord, float]: ...
```

### ModeAwareHarmonicConstraintChecker

Enforces harmonic constraints based on musical mode.

```python
class ModeAwareHarmonicConstraintChecker:
    def __init__(self, complexity: int, mode: Mode): ...
    def _load_mode_constraints(self) -> List[str]: ...
    def is_valid_transition(self, from_degree: ScaleDegreeChord, to_degree: ScaleDegreeChord) -> bool: ...
```

## Error Handling

### Common Exceptions

- **ValueError**: Invalid parameter values or configurations
- **FileNotFoundError**: Missing MIDI files or database directories
- **RuntimeError**: Database initialization or vectorization failures
- **ImportError**: Missing required dependencies

### Error Handling Patterns

```python
try:
    # API operation
    chords = generator.generate(length=8, complexity=3)
except ValueError as e:
    print(f"Invalid parameters: {e}")
    # Handle error appropriately

try:
    # Database operation
    results = db.similarity_search(query_vector, n_results=10)
except RuntimeError as e:
    print(f"Database error: {e}")
    # Handle database issues

try:
    # File operation
    vector = vectorizer.vectorize_midi_file("missing_file.mid")
except FileNotFoundError:
    print("MIDI file not found")
    # Handle missing files
```

## Usage Examples

### Complete Workflow Example

```python
from chordmaster.generator import *
from chordmaster.vector_stores import MidiVectorDatabase
from chordmaster.vectorizers import CompositeVectorizer, SimilarityComparator
import numpy as np

# 1. Generate chord progression
config = GenerationConfig(
    length=8,
    complexity=3,
    key=Key('C', Mode.MAJOR),
    randomness_factor=0.5,
    use_extensions=True
)

generator = ChordProgressionGenerator(config)
chords = generator.generate()
print(f"Generated: {[str(c) for c in chords]}")

# 2. Vectorize the progression
vectorizer = CompositeVectorizer()
vector = vectorizer.vectorize_chord_sequence(chords)
print(f"Vector shape: {vector.shape}")

# 3. Store in database
db = MidiVectorDatabase("./my_chord_db", "progressions")
success = db.store_vector(
    vector_id="my_progression",
    vector=vector,
    filename="generated_progression.mid",
    generation_params={
        "length": 8,
        "complexity": 3,
        "key": "C",
        "mode": "major"
    }
)

# 4. Find similar progressions
similar = db.similarity_search(vector, n_results=5, include_metadata=True)
print(f"Found {len(similar)} similar progressions")

for result in similar:
    print(f"ID: {result['id']}, Distance: {result['distance']:.3f}")
    print(f"Metadata: {result['metadata']}")

# 5. Compare with other progressions
comparator = SimilarityComparator(vectorizer)

# Compare with another generated progression
chords2 = generator.generate(length=8, complexity=4)
vector2 = vectorizer.vectorize_chord_sequence(chords2)
similarity = comparator.cosine_similarity(vector, vector2)
print(f"Similarity between progressions: {similarity:.3f}")
```

### Batch Processing Example

```python
from chordmaster.cli.tools.batch_cli import generate_batch_progressions

# Generate multiple progressions with different parameters
combinations = [
    ('C', 'major', 4, 1, 0.0),
    ('D', 'minor', 8, 2, 0.3),
    ('A', 'dorian', 16, 3, 0.7),
    ('G', 'mixolydian', 32, 5, 0.5),
]

progressions = generate_batch_progressions(combinations)

# Vectorize and store all progressions
db = MidiVectorDatabase("./batch_db", "batch_progressions")
vectorizer = CompositeVectorizer()

for i, (chords, params) in enumerate(progressions):
    vector = vectorizer.vectorize_chord_sequence(chords)
    db.store_vector(
        vector_id=f"batch_{i:03d}",
        vector=vector,
        filename=f"batch_progression_{i:03d}.mid",
        generation_params=params
    )

print(f"Stored {len(progressions)} progressions in database")
```

### Advanced Similarity Search

```python
# Advanced similarity search with metadata filtering
results = db.similarity_search(
    query_vector=query_vector,
    n_results=20,
    where={
        # Filter by musical properties
        "mode": {"$in": ["major", "dorian", "mixolydian"]},
        "complexity": {"$gte": "3"},
        "randomness": {"$lte": "0.6"},
        # Filter by technical properties
        "length": {"$gte": "8"},
    },
    include_metadata=True
)

# Group results by mode
from collections import defaultdict
by_mode = defaultdict(list)

for result in results:
    mode = result['metadata'].get('mode', 'unknown')
    by_mode[mode].append(result)

print(f"Found progressions in {len(by_mode)} different modes:")
for mode, mode_results in by_mode.items():
    print(f"  {mode}: {len(mode_results)} progressions")
```

This API documentation covers the core functionality and usage patterns for the ChordMaster system. For more detailed examples and advanced use cases, refer to the individual module docstrings and the provided example scripts.