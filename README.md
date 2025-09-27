# ChordMaster: Advanced Chord Progression Generation and Analysis System

**ChordMaster** is a comprehensive Python-based system for generating, analyzing, and managing chord progressions using advanced machine learning techniques. Built with music21, ChromaDB, and Markov chain algorithms, it provides both programmatic generation of harmonically coherent chord sequences and sophisticated similarity search capabilities across MIDI files.

## 🎵 Features

### Core Capabilities
- **Intelligent Chord Generation**: Markov chain-based progression generation with harmonic constraints
- **Multi-Scale Support**: 8 musical modes (Major, Minor, Dorian, Phrygian, Lydian, Mixolydian, Locrian, Harmonic Minor)
- **Vector Database**: ChromaDB-powered similarity search and storage system
- **MIDI Analysis**: Comprehensive MIDI file parsing and feature extraction
- **Configurable Complexity**: 5-level complexity system with adjustable randomness
- **Batch Processing**: Automated generation of diverse chord progressions
- **Extension Support**: 7th, 9th, 11th, 13th chords with musical validation

### Advanced Features
- **Similarity Search**: Find musically similar progressions using vector embeddings
- **Chroma Analysis**: Pitch-class distribution analysis for harmonic comparison
- **Temporal Features**: Rhythm and timing analysis for comprehensive comparison
- **Metadata Tracking**: Automatic parameter extraction from generated filenames
- **Modular Architecture**: Plugin-based design for easy extension
- **Command Line Interface**: Full-featured CLI with multiple tools and configuration
- **Graphical User Interface**: Modern React-based GUI with drag-and-drop functionality
- **Configuration Management**: Flexible configuration system with validation

## 🏗️ Architecture Overview

```mermaid
graph TD
    A[Chord Progression Generator] --> B[Markov Chain Engine]
    A --> C[Harmonic Constraint System]
    A --> D[MIDI Vectorizer]
    D --> E[ChromaDB Vector Database]
    F[Batch Generator] --> A
    G[MIDI Analyzer] --> D
    H[Similarity Search] --> E

    B --> I[Transition Matrix Builder]
    C --> J[Mode-Aware Constraints]
    I --> K[Sample Chord Progressions]
    J --> L[Circle of Fifths Rules]
    J --> M[Voice Leading Principles]
```

### Key Components

1. **Chord Progression Generator** (`chord_progression_generator.py`)
   - Main generation engine using Markov chains
   - Harmonic constraint enforcement
   - MIDI export with unique naming

2. **Vector Database** (`midi_vector_database.py`)
   - ChromaDB integration for persistent storage
   - Similarity search with metadata filtering
   - Batch operations for efficient processing

3. **MIDI Vectorizer** (`midi_vectorizer.py`)
   - Multi-modal vectorization (chord, chroma, temporal)
   - Cosine similarity comparison
   - Configurable embedding dimensions

4. **Analysis Tools**
   - MIDI parsing and chord extraction
   - Vector comparison and similarity scoring
   - Batch processing capabilities

### Installation

#### Option 1: Python Package Installation (Recommended)
```bash
# Install from PyPI (when available)
pip install chordmaster

# Or install from source
git clone <repository-url>
cd chordmaster
pip install -e .
```

#### Option 2: Manual Installation
```bash
# Clone the repository
git clone <repository-url>
cd chordmaster

# Install core dependencies
pip install -r setup/requirements.txt

# Install GUI dependencies (optional)
pip install -r setup/requirements-gui.txt

# Optional: Install additional tools for enhanced functionality
pip install matplotlib seaborn  # For visualization
pip install fastapi uvicorn     # For web API (future)
```

#### Option 3: Docker Installation
```bash
# Build Docker image
docker build -t chordmaster .

# Run with Docker
docker run -v $(pwd)/data:/app/data chordmaster --help
```

### Command Line Interface (CLI)

#### Basic CLI Usage
```bash
# Show available tools
chordmaster --list-tools

# Generate a chord progression
chordmaster generate --key C --mode major --length 8

# Advanced generation with custom parameters
chordmaster generate --key A --mode minor --length 16 --complexity 4 --randomness 0.3 --tempo 120 --use-extensions

# Vectorize MIDI files
chordmaster vectorize --input-file song.mid --output-format json

# Search for similar progressions
chordmaster database --database-path ./vectors --operation search --query-vector 0.1 0.2 0.3

# Batch process multiple files
chordmaster batch --operation generate --input-files *.mid --output-directory ./output
```

#### CLI Tool Information
```bash
# Get detailed help for any tool
chordmaster generate --help
chordmaster vectorize --help
chordmaster database --help
chordmaster batch --help

# Show tool information
chordmaster --tool-info generate
```

### Graphical User Interface (GUI)

#### GUI Installation
```bash
# Navigate to GUI directory
cd chordmaster/gui/web

# Install Node.js dependencies
npm install

# Start development server
npm run dev
```

#### GUI Quick Start
1. **Launch the GUI**:
   ```bash
   cd chordmaster/gui/web
   npm run dev
   ```

2. **Open browser**: Navigate to `http://localhost:3000`

3. **Upload MIDI files**: Drag and drop MIDI files into the upload zone

4. **Generate progressions**: Use the parameter panel to customize generation settings

5. **Analyze similarities**: View similarity analysis with interactive visualizations

6. **Export results**: Export generated progressions in multiple formats

#### GUI Features
- 🎵 **Drag-and-Drop Interface**: Intuitive file upload with visual feedback
- 🔍 **Similarity Analysis**: Advanced visualization of chord progression similarities
- ⚙️ **Dynamic Parameters**: Real-time parameter controls with preview
- 📊 **Multiple View Modes**: Network graph, matrix, and timeline visualizations
- 📱 **Responsive Design**: Works on desktop and mobile devices
- 📤 **Export Options**: Multiple formats (MIDI, CSV, JSON, PDF)

### Programmatic Usage

```python
from chord_progression_generator import ChordProgressionGenerator
from midi_vector_database import MidiVectorDatabase
from midi_vectorizer import CompositeVectorizer

# Generate a chord progression
generator = ChordProgressionGenerator()
chords = generator.generate(
    length=8,
    complexity=3,
    key='C',
    mode='major',
    randomness_factor=0.5
)

print(f"Generated progression: {[str(chord) for chord in chords]}")

# Store in vector database
db = MidiVectorDatabase()
vectorizer = CompositeVectorizer()

# Vectorize and store the progression
vector = vectorizer.vectorize_chord_sequence(chords)
db.store_vector("prog_001", vector, "generated_progression.mid")

# Find similar progressions
similar = db.similarity_search(vector, n_results=5)
for result in similar:
    print(f"Similar progression: {result['metadata']['filename']} (distance: {result['distance']:.3f})")
```

### Advanced Examples

#### Custom Configuration
```bash
# Create default configuration
chordmaster --create-config

# Validate configuration
chordmaster --validate-config config/advanced.json

# Use custom configuration
chordmaster generate --config-file config/advanced.json --key C --mode major
```

#### Batch Operations
```bash
# Generate multiple progressions
chordmaster batch --operation generate --input-files "C_major_*.json" --output-directory ./batch_output

# Vectorize all MIDI files in directory
chordmaster batch --operation vectorize --input-files *.mid --output-directory ./vectors

# Analyze entire MIDI collection
chordmaster batch --operation analyze --input-files *.mid --output-directory ./analysis_results
```

## 📋 Requirements

### System Requirements
- **Python**: 3.8+
- **Memory**: 2GB+ RAM (4GB+ recommended for large databases)
- **Storage**: 1GB+ free space for vector databases
- **OS**: Windows, macOS, or Linux

### Dependencies

```txt
music21>=8.0.0          # MIDI processing and music theory
chromadb>=0.4.0         # Vector database and similarity search
numpy>=1.21.0           # Numerical computations
matplotlib>=3.5.0       # Visualization (optional)
seaborn>=0.11.0         # Advanced plotting (optional)
```

## 🛠️ Configuration

### Generation Parameters

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `length` | int | 4-32 | Number of chords in progression |
| `complexity` | int | 1-5 | Harmonic complexity level |
| `key` | str | A-G# | Root note of the key |
| `mode` | enum | 8 modes | Musical mode/scale |
| `randomness` | float | 0.0-1.0 | Randomization factor |
| `tempo` | int | 60-200 | BPM for MIDI output |
| `use_extensions` | bool | - | Include 7th/9th/11th/13th chords |

### Complexity Levels

1. **Basic**: First-order Markov chains, circle of fifths
2. **Simple**: Second-order chains, basic voice leading
3. **Intermediate**: Third-order chains, cadence enforcement
4. **Advanced**: Fourth-order chains, secondary dominants
5. **Expert**: Full constraints, modulation, extended harmony

### Supported Modes

- **Major**: Standard major scale progressions
- **Minor**: Natural minor with characteristic melancholy sound
- **Dorian**: Minor scale with raised 6th for jazz/rock
- **Phrygian**: Exotic scale with flat 2nd, used in flamenco/metal
- **Lydian**: Major scale with raised 4th, dreamy quality
- **Mixolydian**: Dominant scale, bluesy rock sound
- **Locrian**: Diminished scale, tense and unstable
- **Harmonic Minor**: Classical scale with raised 7th

## 📊 Vector Database

### Storage and Retrieval

```python
# Initialize database
db = MidiVectorDatabase(
    persist_directory="./midi_vectors_db",
    collection_name="chord_progressions"
)

# Store vectors with metadata
db.store_vector(
    vector_id="prog_001",
    vector=embedding_vector,
    filename="progression_001.mid",
    generation_params={
        "key": "C",
        "mode": "major",
        "complexity": 3
    }
)

# Similarity search with filters
similar_results = db.similarity_search(
    query_vector=query_embedding,
    n_results=10,
    where={"key": "C", "complexity": "3"},  # Metadata filtering
    include_metadata=True
)
```

### Vectorization Features

The system creates composite embeddings from three feature types:

1. **Chord Sequence**: Markov chain-based chord progression embeddings
2. **Chroma Vectors**: 12-dimensional pitch-class distributions
3. **Temporal Features**: Rhythm, duration, and tempo information

### Similarity Metrics

- **Cosine Similarity**: Primary metric for vector comparison
- **Distance Thresholds**: Configurable similarity thresholds
- **Multi-Modal**: Combines harmonic, chromatic, and rhythmic similarity

## 🎼 MIDI Processing

### File Format Support
- Standard MIDI files (.mid)
- Generated progressions with unique naming
- Metadata extraction from filenames
- Batch processing of multiple files

### Analysis Capabilities
- Chord extraction and identification
- Key and mode detection
- Tempo and rhythm analysis
- Harmonic complexity assessment

### Output Features
- Configurable tempo (60-200 BPM)
- Multiple instrument support
- Chord inversions and voicings
- Extension handling (7th, 9th, 11th, 13th)

## 🔧 Advanced Usage

### Custom Constraint Systems

```python
from chord_progression_generator import ModeAwareHarmonicConstraintChecker

# Create custom constraints
constraints = ModeAwareHarmonicConstraintChecker(complexity=4, mode=Mode.JAZZ)
is_valid = constraints.is_valid_transition(from_chord, to_chord)
```

### Vectorization Customization

```python
from midi_vectorizer import VectorizationConfig, CompositeVectorizer

# Custom vectorization settings
config = VectorizationConfig(
    chord_embedding_dim=64,
    max_sequence_length=32,
    chroma_bins=12,
    temporal_features=['duration', 'tempo', 'rhythm', 'velocity'],
    aggregation_method='concat',
    normalize_vectors=True
)

vectorizer = CompositeVectorizer(config)
```

### Database Operations

```python
# Batch operations
vectors_data = [
    {
        'id': 'prog_001',
        'vector': embedding_001,
        'filename': 'progression_001.mid',
        'generation_params': {'key': 'C', 'mode': 'major'}
    },
    # ... more vectors
]

db.store_vectors_batch(vectors_data)

# Metadata-based queries
results = db.similarity_search(
    query_vector,
    where={
        "mode": "dorian",
        "complexity": {"$gte": "3"},  # Greater than or equal
        "randomness": {"$lte": "0.5"}  # Less than or equal
    }
)
```

## 🧪 Testing and Validation

### Test Suite
```bash
# Run vectorization tests
python test_vectorizer.py

# Test database operations
python test_midi_vector_database.py

# Validate MIDI pipeline
python validate_midi_pipeline.py

# Run analysis scripts
python analysis_script.py --input-dir ./test_midi_files
```

### Validation Features
- Vector normalization verification
- Similarity metric validation
- MIDI parsing accuracy testing
- Database integrity checks

## 📈 Performance Considerations

### Optimization Tips
- Use batch operations for multiple vectors
- Configure appropriate embedding dimensions
- Set reasonable similarity thresholds
- Use metadata filtering to reduce search space

### Memory Management
- Vector normalization reduces memory usage
- Batch processing minimizes database connections
- Configurable sequence lengths prevent excessive memory use

### Scalability
- ChromaDB handles large-scale vector storage
- Metadata filtering improves query performance
- Hierarchical search strategies for large datasets

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

### Code Standards
- PEP 8 style guidelines
- Comprehensive docstrings
- Type hints for all functions
- Unit tests for new features

### Architecture Guidelines
- Maintain separation of concerns
- Use dependency injection patterns
- Follow plugin architecture for extensions
- Document API changes

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

### Documentation
- [API Reference](docs/api.md)
- [User Guide](docs/user_guide.md)
- [Developer Guide](docs/developer_guide.md)
- [Architecture Design](architecture_design.md)

### Issues and Features
- Bug reports: [GitHub Issues](https://github.com/your-repo/issues)
- Feature requests: [GitHub Discussions](https://github.com/your-repo/discussions)

### Community
- Join our Discord community for support and discussions
- Follow our blog for tutorials and updates

## 🎯 Roadmap

### Version 1.0 (Current)
- [x] Core chord generation system
- [x] Vector database integration
- [x] MIDI analysis capabilities
- [x] Multi-mode support
- [x] Command Line Interface (CLI)
- [x] Configuration management system
- [ ] Graphical User Interface (planned)
- [ ] Web API (planned)
- [ ] Real-time generation (planned)

### Future Enhancements
- Machine learning-based style transfer
- Integration with popular DAWs
- Cloud-based vector database
- Collaborative composition tools
- Advanced harmonic analysis
- Style-specific generation models

## 📊 Project Status

**Current Version**: 1.0.0
**Development Status**: Active
**Last Updated**: September 2024
**Contributors**: 1

---

## 🗂️ Project Organization

As of September 2025, the project has undergone a cleanup to organize files more efficiently. Obsolete and temporary files have been moved to the `archive/` directory to keep the main source tree clean. The archived files include:

- Generated MIDI files from testing and development
- Temporary database files used during development
- Python cache directories (`__pycache__`, `.pytest_cache`, `.mypy_cache`)
- Virtual environment directory (`env/`)
- Older versions of source files (e.g., `simple_gui.py` moved to archive, keeping `simple_gui_fixed.py`)
- Older versions of core modules (e.g., `chord_progression_generator.py` moved to archive, keeping `chord_progression_generator_fixed.py`)

The current main source files in the root directory are the latest, improved versions of all components.

*ChordMaster* - Empowering musicians and developers with advanced chord progression technology. 🎹✨