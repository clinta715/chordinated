# ChordMaster User Guide

## Introduction

Welcome to ChordMaster! This comprehensive guide will help you get started with generating chord progressions, managing your MIDI vector database, and performing similarity searches. Whether you're a musician looking for inspiration or a developer building music applications, ChordMaster provides powerful tools for chord progression analysis and generation.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Chord Progression Generation](#chord-progression-generation)
3. [Working with the Vector Database](#working-with-the-vector-database)
4. [Similarity Search and Analysis](#similarity-search-and-analysis)
5. [MIDI File Processing](#midi-file-processing)
6. [Batch Operations](#batch-operations)
7. [Advanced Features](#advanced-features)
8. [Troubleshooting](#troubleshooting)

## Quick Start

### Installation

1. **Install Dependencies**
   ```bash
   pip install music21 chromadb numpy
   ```

2. **Verify Installation**
   ```python
   from chordmaster.generator import ChordProgressionGenerator, Key, Mode
   from chordmaster.vector_stores import MidiVectorDatabase
   from chordmaster.vectorizers import CompositeVectorizer

   print("ChordMaster successfully installed!")
   ```

3. **Generate Your First Progression**
   ```python
   # Create a generator
   generator = ChordProgressionGenerator()

   # Generate a progression in C major
   chords = generator.generate(
       length=8,
       complexity=3,
       key=Key('C', Mode.MAJOR),
       randomness_factor=0.5
   )

   print(f"Generated progression: {[str(chord) for chord in chords]}")
   ```

## Chord Progression Generation

### Basic Generation

ChordMaster uses advanced Markov chain algorithms with harmonic constraints to generate musically coherent progressions. The chord progression generation system is now fully functional and stable, with all previously identified bugs resolved.

You can control various aspects of the generation process:

#### Simple Generation
```python
from chordmaster.generator import ChordProgressionGenerator, Key, Mode

# Create generator with default settings
generator = ChordProgressionGenerator()

# Generate in different keys and modes
chords_c_major = generator.generate(
    length=4,
    key=Key('C', Mode.MAJOR)
)

chords_a_minor = generator.generate(
    length=8,
    key=Key('A', Mode.MINOR)
)

chords_g_dorian = generator.generate(
    length=16,
    key=Key('G', Mode.DORIAN)
)
```

#### Advanced Generation with Custom Parameters
```python
from chordmaster.generator import GenerationConfig

# Create custom configuration
config = GenerationConfig(
    length=16,              # 16 chords long
    complexity=4,           # Higher complexity level
    tempo=120,              # 120 BPM
    allow_modulation=True,  # Allow key changes
    randomness_factor=0.3,  # Moderate randomness
    use_extensions=True,    # Include 7th, 9th chords
    start_degree=1,         # Start on tonic
    transition_order=5,     # 5th order Markov chains
    seed=42                 # Reproducible results
)

generator = ChordProgressionGenerator(config)
chords = generator.generate()
```

### Understanding Parameters

#### Length (4-32)
Controls the number of chords in your progression:
- **4-8**: Short phrases, good for simple loops
- **12-16**: Standard song verse/chorus length
- **20-32**: Extended progressions for complex compositions

#### Complexity (1-5)
Determines the sophistication of harmonic relationships:
- **1**: Basic circle of fifths, simple transitions
- **2**: Voice leading rules, moderate complexity
- **3**: Cadence enforcement, authentic progressions
- **4**: Secondary dominants, advanced harmony
- **5**: Full modulation, extended chords, jazz harmony

#### Randomness Factor (0.0-1.0)
Controls how much variation is introduced:
- **0.0**: Deterministic, based purely on training data
- **0.3**: Light randomization, mostly follows patterns
- **0.7**: High creativity, more unexpected transitions
- **1.0**: Maximum randomness, less predictable

#### Musical Modes
Choose from 8 different musical modes:

```python
# Classical and familiar
Mode.MAJOR          # Happy, bright progressions
Mode.MINOR          # Melancholy, emotional progressions

# Jazz and contemporary
Mode.DORIAN         # Funky, groovy feel
Mode.MIXOLYDIAN     # Bluesy, rock-oriented

# Exotic and tense
Mode.PHRYGIAN       # Spanish, flamenco sound
Mode.LOCRIAN        # Tense, unstable progressions

# Dreamy and bright
Mode.LYDIAN         # Ethereal, floating quality

# Classical with tension
Mode.HARMONIC_MINOR # Dramatic, classical progressions
```

### Working with Generated Progressions

#### Converting to MIDI
Generated progressions are automatically exported to MIDI format:

```python
# Generate and export progression
chords = generator.generate(length=8, complexity=3)

# MIDI file is automatically created with unique name:
# chord_prog_YYYYMMDD_HHMMSS_L8_C3_KC_R0.5_hash.mid
```

#### Analyzing Progressions
```python
# Examine the structure of generated progressions
for i, chord in enumerate(chords):
    print(f"Chord {i+1}: {chord} (Root: {chord.root}, Quality: {chord.quality})")

    # Check for extensions
    if chord.extensions:
        print(f"  Extensions: {', '.join(chord.extensions)}")

    # Check inversion
    if chord.inversion > 0:
        print(f"  Inversion: {chord.inversion}")
```

## Working with the Vector Database

### Database Setup

#### Creating a Database
```python
from chordmaster.vector_stores import MidiVectorDatabase

# Create database with custom settings
db = MidiVectorDatabase(
    persist_directory="./my_chord_database",
    collection_name="my_progressions"
)
```

#### Database Statistics
```python
# Get database information
stats = db.get_collection_stats()
print(f"Database contains {stats['total_vectors']} vectors")
print(f"Collection: {stats['collection_name']}")
print(f"Location: {stats['persist_directory']}")
```

### Storing Progressions

#### Storing Individual Progressions
```python
from chordmaster.vectorizers import CompositeVectorizer

# Create vectorizer
vectorizer = CompositeVectorizer()

# Generate and vectorize progression
chords = generator.generate(length=8, complexity=3)
vector = vectorizer.vectorize_chord_sequence(chords)

# Store with metadata
success = db.store_vector(
    vector_id="my_progression_001",
    vector=vector,
    filename="progression_001.mid",
    generation_params={
        "key": "C",
        "mode": "major",
        "length": 8,
        "complexity": 3,
        "randomness": 0.5
    }
)

if success:
    print("Progression stored successfully!")
```

#### Batch Storage
```python
# Prepare multiple progressions for batch storage
progressions_data = []

for i in range(10):
    chords = generator.generate(length=8, complexity=3, seed=i)
    vector = vectorizer.vectorize_chord_sequence(chords)

    progressions_data.append({
        'id': f'batch_prog_{i:03d}',
        'vector': vector,
        'filename': f'batch_progression_{i:03d}.mid',
        'generation_params': {
            'key': 'C',
            'mode': 'major',
            'length': 8,
            'complexity': 3,
            'seed': i
        }
    })

# Store all at once
stored_count = db.store_vectors_batch(progressions_data)
print(f"Successfully stored {stored_count} progressions")
```

### Retrieving Progressions

#### Retrieve by ID
```python
# Retrieve a specific progression
result = db.retrieve_vector(
    vector_id="my_progression_001",
    include_metadata=True
)

if result:
    print(f"Retrieved: {result['id']}")
    print(f"Metadata: {result['metadata']}")
    print(f"Vector shape: {result['vector'].shape}")
```

#### Metadata-Based Queries
ChromaDB supports rich metadata filtering:

```python
# Query with metadata filters
filtered_results = db.similarity_search(
    query_vector=query_vector,
    n_results=10,
    where={
        "key": "C",                    # Exact match
        "complexity": {"$gte": "3"},   # Greater than or equal
        "randomness": {"$lte": "0.7"}, # Less than or equal
        "mode": {"$in": ["major", "dorian", "lydian"]}  # In list
    },
    include_metadata=True
)
```

## Similarity Search and Analysis

### Finding Similar Progressions

#### Basic Similarity Search
```python
# Search for progressions similar to a query
similar_progressions = db.similarity_search(
    query_vector=query_vector,
    n_results=5,
    include_metadata=True
)

print(f"Found {len(similar_progressions)} similar progressions:")
for result in similar_progressions:
    print(f"ID: {result['id']}")
    print(f"Distance: {result['distance']:.3f}")
    print(f"Metadata: {result['metadata']}")
    print("---")
```

#### Advanced Similarity Analysis
```python
from chordmaster.vectorizers import SimilarityComparator

comparator = SimilarityComparator()

# Compare multiple progressions
progressions = [
    "prog_001.mid",
    "prog_002.mid",
    "prog_003.mid"
]

# Create similarity matrix
similarity_matrix = comparator.batch_compare(progressions)

print("Similarity Matrix:")
print(similarity_matrix)

# Find most similar pairs
for i in range(len(progressions)):
    for j in range(i+1, len(progressions)):
        similarity = similarity_matrix[i, j]
        if similarity > 0.8:  # High similarity threshold
            print(f"High similarity between {progressions[i]} and {progressions[j]}: {similarity:.3f}")
```

### Understanding Similarity Scores

#### Distance Interpretation
- **0.0**: Completely different (orthogonal vectors)
- **0.1-0.3**: Somewhat different
- **0.3-0.5**: Moderately similar
- **0.5-0.7**: Quite similar
- **0.7-0.9**: Very similar
- **0.9-1.0**: Nearly identical

#### Multi-Modal Similarity
ChordMaster uses composite embeddings combining:
- **Chord sequence similarity**: Markov chain pattern matching
- **Chroma similarity**: Pitch-class distribution matching
- **Temporal similarity**: Rhythm and timing patterns

## MIDI File Processing

### Processing Existing MIDI Files

#### Analyzing MIDI Files
```python
from chordmaster.vectorizers import CompositeVectorizer, MidiChordParser

# Parse MIDI file to extract chords
parser = MidiChordParser()
chords = parser.parse_midi_to_chords("my_song.mid")

print(f"Extracted {len(chords)} chords:")
for chord in chords:
    print(f"  {chord}")

# Vectorize the MIDI file
vectorizer = CompositeVectorizer()
vector = vectorizer.vectorize_midi_file("my_song.mid")

print(f"Vector shape: {vector.shape}")
```

#### Storing MIDI Collections
```python
import os
from pathlib import Path

# Process entire directory of MIDI files
midi_directory = "./midi_collection"
vectorizer = CompositeVectorizer()

for midi_file in Path(midi_directory).glob("*.mid"):
    print(f"Processing {midi_file.name}...")

    try:
        # Vectorize
        vector = vectorizer.vectorize_midi_file(str(midi_file))

        # Store with metadata
        db.store_vector(
            vector_id=midi_file.stem,
            vector=vector,
            filename=midi_file.name
        )

        print(f"  ✓ Stored successfully")

    except Exception as e:
        print(f"  ✗ Error: {e}")

print("Processing complete!")
```

### Creating Custom MIDI Files

#### Manual MIDI Creation
```python
from chordmaster.generator import ChordProgressionGenerator
import datetime

# Generate progression
generator = ChordProgressionGenerator()
chords = generator.generate(length=8, complexity=3, key=Key('C', Mode.MAJOR))

# Custom MIDI file with specific settings
s = stream.Stream()

for chord_obj in chords:
    # Convert chord to MIDI notes
    root_midi = {'C': 60, 'D': 62, 'E': 64, 'F': 65, 'G': 67, 'A': 69, 'B': 71}[chord_obj.root]
    intervals = {'maj': [0, 4, 7], 'min': [0, 3, 7]}[chord_obj.quality]
    notes = [root_midi + i for i in intervals]

    # Create music21 chord
    m21_chord = chord.Chord(notes)
    s.append(m21_chord)

# Save with custom filename
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"custom_progression_{timestamp}.mid"
s.write('midi', fp=filename)
```

## Batch Operations

### Batch Generation
```python
# Generate multiple progressions with different parameters
from chordmaster.cli.tools.batch_cli import generate_batch_progressions

parameter_sets = [
    ('C', 'major', 4, 1, 0.0),
    ('D', 'minor', 8, 2, 0.3),
    ('A', 'dorian', 16, 3, 0.7),
    ('G', 'mixolydian', 32, 5, 0.5),
]

# Generate batch
progressions = generate_batch_progressions(parameter_sets)

print(f"Generated {len(progressions)} progressions")
```

### Batch Analysis
```python
# Analyze entire database
all_vectors = []

# Retrieve all vectors (in batches if large)
for i in range(0, total_vectors, 100):  # Process in batches
    # This would require a method to list all IDs
    # Implementation depends on your specific needs

# Compute comprehensive statistics
key_distribution = {}
mode_distribution = {}
complexity_distribution = {}

for vector_data in all_vectors:
    metadata = vector_data['metadata']
    key = metadata.get('key', 'unknown')
    mode = metadata.get('mode', 'unknown')
    complexity = metadata.get('complexity', 'unknown')

    key_distribution[key] = key_distribution.get(key, 0) + 1
    mode_distribution[mode] = mode_distribution.get(mode, 0) + 1
    complexity_distribution[complexity] = complexity_distribution.get(complexity, 0) + 1

print("Database Statistics:")
print(f"Keys: {key_distribution}")
print(f"Modes: {mode_distribution}")
print(f"Complexity levels: {complexity_distribution}")
```

## Advanced Features

### Custom Constraint Systems

#### Creating Custom Constraints
```python
from chordmaster.generator import ModeAwareHarmonicConstraintChecker, Mode

# Create custom constraint checker
class MyCustomConstraints(ModeAwareHarmonicConstraintChecker):
    def _load_mode_constraints(self):
        constraints = super()._load_mode_constraints()

        # Add custom constraints
        constraints.append('no_three_chord_loops')
        constraints.append('prefer_diatonic')

        return constraints

    def is_valid_transition(self, from_degree, to_degree):
        # Add custom validation logic
        if self.complexity >= 4:
            # Custom rule: avoid direct movement by tritone
            interval = abs(to_degree.degree - from_degree.degree)
            if interval == 3:  # Tritone
                return False

        return super().is_valid_transition(from_degree, to_degree)

# Use custom constraints
custom_checker = MyCustomConstraints(complexity=4, mode=Mode.MAJOR)
```

### Advanced Vectorization

#### Custom Vectorization Configuration
```python
from chordmaster.vectorizers import VectorizationConfig, CompositeVectorizer

# Create custom vectorization settings
config = VectorizationConfig(
    chord_embedding_dim=64,      # Larger chord embeddings
    max_sequence_length=32,      # Support longer sequences
    chroma_bins=12,              # Standard chroma
    temporal_features=[
        'duration',              # Note durations
        'tempo',                 # Tempo information
        'rhythm',                # Rhythm patterns
        'velocity',              # Note velocities
        'articulation'           # Articulation patterns
    ],
    aggregation_method='weighted', # Weighted combination
    normalize_vectors=True
)

# Create vectorizer with custom config
vectorizer = CompositeVectorizer(config)
```

#### Feature Extraction
```python
# Extract specific features from MIDI files
from chordmaster.vectorizers import ChromaVectorizer, TemporalVectorizer

chroma_vectorizer = ChromaVectorizer()
temporal_vectorizer = TemporalVectorizer()

# Analyze individual components
chroma_vec = chroma_vectorizer.vectorize_chroma("my_file.mid")
temporal_vec = temporal_vectorizer.vectorize_temporal("my_file.mid")

print(f"Chroma vector: {chroma_vec}")
print(f"Temporal vector: {temporal_vec}")
```

## Troubleshooting

### Common Issues

#### Installation Problems
```bash
# If you get import errors
pip install --upgrade music21 chromadb numpy

# For MIDI processing issues
pip install music21[full]  # Install with all optional dependencies
```

#### Database Issues
```python
# If database operations fail
try:
    db = MidiVectorDatabase("./test_db", "test_collection")
    # Force recreate collection
    db.reset_collection()
except Exception as e:
    print(f"Database error: {e}")
    # Check permissions and disk space
```

#### Vectorization Issues
```python
# If vectorization fails
try:
    vectorizer = CompositeVectorizer()
    vector = vectorizer.vectorize_midi_file("problematic.mid")
except Exception as e:
    print(f"Vectorization error: {e}")
    # Check if file exists and is valid MIDI
    import os
    if not os.path.exists("problematic.mid"):
        print("File not found")
```

#### Generation Issues
```python
# If generation produces unexpected results
try:
    # Check parameter ranges
    chords = generator.generate(
        length=8,           # 4-32
        complexity=3,       # 1-5
        randomness_factor=0.5  # 0.0-1.0
    )
except ValueError as e:
    print(f"Invalid parameters: {e}")
```
**Note**: The `start_degree` parameter now works correctly and can be used to specify the starting chord degree in the scale.


### Performance Optimization

#### Memory Management
```python
# For large databases, process in batches
batch_size = 100

for i in range(0, total_files, batch_size):
    batch_files = file_list[i:i+batch_size]

    # Process batch
    vectors_data = []
    for midi_file in batch_files:
        vector = vectorizer.vectorize_midi_file(midi_file)
        vectors_data.append({
            'id': Path(midi_file).stem,
            'vector': vector,
            'filename': Path(midi_file).name
        })

    # Store batch
    stored = db.store_vectors_batch(vectors_data)
    print(f"Stored batch {i//batch_size}: {stored} vectors")
```

#### Query Optimization
```python
# Use metadata filtering to reduce search space
filtered_search = db.similarity_search(
    query_vector=query_vector,
    n_results=50,  # Get more results
    where={
        "key": "C",  # Pre-filter by key
        "complexity": {"$gte": "3"}  # Pre-filter by complexity
    }
)

# Then filter further if needed
highly_similar = [
    result for result in filtered_search
    if result['distance'] > 0.8  # Only very similar
]
```

### Getting Help

#### Debug Information
```python
# Get detailed system information
print("System Information:")
print(f"Python version: {sys.version}")
print(f"Working directory: {os.getcwd()}")

# Check database status
stats = db.get_collection_stats()
print(f"Database stats: {stats}")

# Test vectorization
test_vector = vectorizer.vectorize_chord_sequence([
    Chord('C', 'maj'),
    Chord('F', 'maj'),
    Chord('G', 'maj')
])
print(f"Test vector shape: {test_vector.shape}")
```

#### Logging
```python
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

# ChordMaster will now provide detailed debug information
chords = generator.generate(length=8, complexity=3)
```

## Conclusion

This user guide covers the essential functionality of ChordMaster. For more advanced usage, refer to the API documentation and example scripts. The system is designed to be both powerful and user-friendly, providing musicians and developers with sophisticated tools for chord progression analysis and generation.

Remember to experiment with different parameters and explore the various modes and complexity levels to discover the full potential of ChordMaster!