# ChordMaster CLI Guide

This comprehensive guide covers the Command Line Interface (CLI) tools and utilities available in ChordMaster.

## Overview

The ChordMaster CLI provides a powerful set of command-line tools for chord progression generation, MIDI analysis, vector database management, and batch processing operations. The CLI is designed for automation, scripting, and advanced users who prefer command-line workflows.

## Installation

### Prerequisites

- Python 3.8 or higher
- ChordMaster core system installed
- Optional: MIDI libraries for enhanced functionality

### Setup

The CLI is automatically installed with the main ChordMaster package:

```bash
# Install ChordMaster
pip install chordmaster

# Or install from source
git clone <repository-url>
cd chordmaster
pip install -e .
```

### Verification

Verify the installation:

```bash
chordmaster --version
chordmaster --list-tools
```

## Command Structure

### Basic Syntax

```bash
chordmaster [global-options] <tool> [tool-options]
```

### Global Options

| Option | Short | Description |
|--------|-------|-------------|
| `--version` | `-V` | Show version information |
| `--list-tools` | | List all available tools |
| `--tool-info <tool>` | | Show information about a specific tool |
| `--config-path <path>` | | Path to configuration directory |
| `--create-config` | | Create default configuration files |
| `--validate-config <file>` | | Validate configuration file |
| `--config-file <file>` | | Configuration file to load |
| `--verbose` | `-v` | Enable verbose output |
| `--debug` | `-d` | Enable debug mode |
| `--output-format <fmt>` | | Output format (text, json, yaml) |
| `--log-level <level>` | | Logging level (DEBUG, INFO, WARNING, ERROR) |

## Available Tools

### 1. Chord Progression Generator (`generate`)

Generate chord progressions using AI with customizable parameters.

#### Basic Usage
```bash
chordmaster generate --key C --mode major --length 8
```

#### Advanced Usage
```bash
chordmaster generate \
  --key A \
  --mode minor \
  --length 16 \
  --complexity 4 \
  --randomness 0.3 \
  --tempo 120 \
  --use-extensions \
  --output-format json \
  --output-file progression.json
```

#### Parameters

| Parameter | Short | Type | Default | Description |
|-----------|-------|------|---------|-------------|
| `--key` | `-k` | string | C | Root key (C, D, E, F, G, A, B, C#, etc.) |
| `--mode` | `-m` | string | major | Musical mode (major, minor, dorian, phrygian, lydian, mixolydian, locrian, harmonic_minor) |
| `--length` | `-l` | int | 8 | Number of chords in progression (4-32) |
| `--complexity` | `-c` | int | 3 | Harmonic complexity level (1-5) |
| `--randomness` | `-r` | float | 0.5 | Balance between structure and creativity (0.0-1.0) |
| `--tempo` | `-t` | int | 120 | Tempo in BPM (60-200) |
| `--output-format` | `-f` | string | midi | Output format (midi, json, text) |
| `--output-file` | `-o` | string | | Output file path (auto-generated if not specified) |
| `--include-metadata` | | boolean | true | Include generation metadata |
| `--use-extensions` | | boolean | true | Use chord extensions (7th, 9th, etc.) |
| `--enforce-voice-leading` | | boolean | false | Enforce smooth voice leading |

#### Examples

**Simple progression:**
```bash
chordmaster generate --key C --mode major --length 8
```

**Complex jazz progression:**
```bash
chordmaster generate --key Bb --mode dorian --length 16 --complexity 5 --randomness 0.7
```

**Classical progression:**
```bash
chordmaster generate --key A --mode harmonic_minor --length 12 --complexity 3 --enforce-voice-leading
```

### 2. MIDI Vectorizer (`vectorize`)

Convert MIDI files to vector representations for analysis and similarity search.

#### Basic Usage
```bash
chordmaster vectorize --input-file song.mid --output-format json
```

#### Advanced Usage
```bash
chordmaster vectorize \
  --input-file progression.mid \
  --output-format json \
  --vector-type full \
  --window-size 8 \
  --hop-length 4 \
  --normalize
```

#### Parameters

| Parameter | Short | Type | Default | Description |
|-----------|-------|------|---------|-------------|
| `--input-file` | `-i` | string | | Path to input MIDI file (required) |
| `--output-format` | `-f` | string | json | Output format (json, csv, numpy) |
| `--output-file` | `-o` | string | | Output file path (auto-generated if not specified) |
| `--vector-type` | | string | full | Type of vector (chroma, pitch_class, rhythm, full) |
| `--window-size` | | int | 16 | Analysis window size in beats |
| `--hop-length` | | int | 8 | Hop length between windows |
| `--normalize` | | boolean | true | Normalize vectors to unit length |
| `--include-metadata` | | boolean | true | Include file metadata in output |

#### Examples

**Basic vectorization:**
```bash
chordmaster vectorize --input-file song.mid
```

**Chroma analysis:**
```bash
chordmaster vectorize --input-file song.mid --vector-type chroma --output-format csv
```

**Rhythm analysis:**
```bash
chordmaster vectorize --input-file song.mid --vector-type rhythm --window-size 4
```

### 3. Database Manager (`database`)

Manage vector database operations for similarity search and storage.

#### Basic Usage
```bash
chordmaster database --database-path ./vectors --operation info
```

#### Advanced Usage
```bash
chordmaster database \
  --database-path ./vectors \
  --operation search \
  --query-vector 0.1 0.2 0.3 0.4 0.5 \
  --max-results 10 \
  --similarity-threshold 0.8
```

#### Parameters

| Parameter | Short | Type | Default | Description |
|-----------|-------|------|---------|-------------|
| `--database-path` | `-d` | string | ./vectors | Path to the vector database |
| `--operation` | `-o` | string | info | Operation type (info, search, add, remove, rebuild, stats) |
| `--query-vector` | | float[] | | Query vector for similarity search |
| `--max-results` | | int | 10 | Maximum number of results |
| `--similarity-threshold` | | float | 0.0 | Similarity threshold (0.0-1.0) |
| `--metadata-filter` | | json | | Metadata filter for search |
| `--input-file` | | string | | Input file for add operations |
| `--batch-file` | | string | | Batch file for bulk operations |

#### Operations

**Database Information:**
```bash
chordmaster database --database-path ./vectors --operation info
```

**Similarity Search:**
```bash
chordmaster database --database-path ./vectors --operation search --query-vector 0.1 0.2 0.3
```

**Add Vector:**
```bash
chordmaster database --database-path ./vectors --operation add --input-file vector.json
```

**Remove Vector:**
```bash
chordmaster database --database-path ./vectors --operation remove --vector-id prog_001
```

**Rebuild Index:**
```bash
chordmaster database --database-path ./vectors --operation rebuild
```

**Get Statistics:**
```bash
chordmaster database --database-path ./vectors --operation stats
```

#### Examples

**Search similar progressions:**
```bash
chordmaster database --database-path ./vectors --operation search --query-vector 0.1 0.2 0.3 0.4 --max-results 5
```

**Filtered search:**
```bash
chordmaster database --database-path ./vectors --operation search --query-vector 0.1 0.2 0.3 --metadata-filter '{"key": "C", "mode": "major"}'
```

**Batch add vectors:**
```bash
chordmaster database --database-path ./vectors --operation add --batch-file vectors.json
```

### 4. Batch Processor (`batch`)

Process multiple files in batch operations for efficiency.

#### Basic Usage
```bash
chordmaster batch --operation generate --output-directory ./output
```

#### Advanced Usage
```bash
chordmaster batch \
  --operation vectorize \
  --input-files "*.mid" \
  --output-directory ./vectors \
  --parallel-jobs 4 \
  --error-handling continue
```

#### Parameters

| Parameter | Short | Type | Default | Description |
|-----------|-------|------|---------|-------------|
| `--operation` | `-o` | string | generate | Batch operation type |
| `--input-files` | `-i` | string | | Input file pattern or list |
| `--output-directory` | `-d` | string | ./output | Output directory |
| `--parallel-jobs` | `-j` | int | 1 | Number of parallel jobs |
| `--error-handling` | | string | stop | Error handling (stop, continue, skip) |
| `--batch-size` | | int | 100 | Batch size for processing |
| `--progress-bar` | | boolean | true | Show progress bar |
| `--dry-run` | | boolean | false | Show what would be done without executing |

#### Operations

**Batch Generation:**
```bash
chordmaster batch --operation generate --output-directory ./generated
```

**Batch Vectorization:**
```bash
chordmaster batch --operation vectorize --input-files "*.mid" --output-directory ./vectors
```

**Batch Analysis:**
```bash
chordmaster batch --operation analyze --input-files "*.mid" --output-directory ./analysis
```

**Batch Database Operations:**
```bash
chordmaster batch --operation database --input-files "*.json" --output-directory ./db
```

#### Examples

**Generate multiple progressions:**
```bash
chordmaster batch --operation generate --output-directory ./output --parallel-jobs 4
```

**Process entire MIDI collection:**
```bash
chordmaster batch --operation vectorize --input-files "./midi/*.mid" --output-directory ./vectors --parallel-jobs 8
```

**Analyze and store in database:**
```bash
chordmaster batch --operation analyze --input-files "./midi/*.mid" --output-directory ./analysis
chordmaster batch --operation database --input-files "./analysis/*.json" --output-directory ./db
```

## Configuration

### Configuration Files

The CLI uses configuration files for default settings and preferences.

#### Creating Configuration
```bash
# Create default configuration
chordmaster --create-config

# Create custom configuration
chordmaster --create-config --config-path ./my_config
```

#### Configuration Structure

```json
{
  "cli": {
    "default_output_format": "json",
    "parallel_jobs": 4,
    "log_level": "INFO"
  },
  "generation": {
    "default_key": "C",
    "default_mode": "major",
    "default_complexity": 3,
    "default_length": 8
  },
  "vectorization": {
    "default_vector_type": "full",
    "normalize_vectors": true,
    "window_size": 16
  },
  "database": {
    "default_path": "./vectors",
    "similarity_threshold": 0.8,
    "max_results": 10
  }
}
```

### Environment Variables

The CLI supports configuration through environment variables:

```bash
export CHORDMASTER_CONFIG_PATH=./config
export CHORDMASTER_LOG_LEVEL=DEBUG
export CHORDMASTER_OUTPUT_FORMAT=json
```

## Scripting and Automation

### Shell Scripts

**Automated generation:**
```bash
#!/bin/bash
# generate_progressions.sh

for key in C D E F G A B; do
  for mode in major minor dorian; do
    chordmaster generate \
      --key $key \
      --mode $mode \
      --length 16 \
      --complexity 4 \
      --output-file "prog_${key}_${mode}.json"
  done
done
```

**Batch processing pipeline:**
```bash
#!/bin/bash
# process_midi_collection.sh

MIDI_DIR="./midi_files"
OUTPUT_DIR="./processed"

# Vectorize all MIDI files
chordmaster batch \
  --operation vectorize \
  --input-files "${MIDI_DIR}/*.mid" \
  --output-directory $OUTPUT_DIR \
  --parallel-jobs 8

# Add to database
chordmaster batch \
  --operation database \
  --input-files "${OUTPUT_DIR}/*.json" \
  --output-directory ./vectors
```

### Python Integration

**Using ChordMaster CLI from Python:**
```python
import subprocess
import json

def generate_progression(key, mode, length=8):
    """Generate chord progression using CLI."""
    cmd = [
        'chordmaster', 'generate',
        '--key', key,
        '--mode', mode,
        '--length', str(length),
        '--output-format', 'json'
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        return json.loads(result.stdout)
    else:
        raise Exception(f"Generation failed: {result.stderr}")

# Usage
progression = generate_progression('C', 'major', 16)
print(f"Generated: {progression['chords']}")
```

**Batch processing with Python:**
```python
import os
import glob
from concurrent.futures import ThreadPoolExecutor

def process_midi_file(filepath):
    """Process a single MIDI file."""
    cmd = [
        'chordmaster', 'vectorize',
        '--input-file', filepath,
        '--output-format', 'json'
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    return filepath, result.returncode, result.stdout, result.stderr

# Process multiple files in parallel
midi_files = glob.glob('./midi/*.mid')

with ThreadPoolExecutor(max_workers=4) as executor:
    results = list(executor.map(process_midi_file, midi_files))

for filepath, returncode, stdout, stderr in results:
    if returncode == 0:
        print(f"✓ Processed: {filepath}")
    else:
        print(f"✗ Failed: {filepath} - {stderr}")
```

## Error Handling

### Common Errors

#### Configuration Errors
```bash
# Error: Invalid configuration file
chordmaster --validate-config config.json

# Error: Missing required parameter
chordmaster generate --mode major  # Missing --key
```

#### File System Errors
```bash
# Error: File not found
chordmaster vectorize --input-file nonexistent.mid

# Error: Permission denied
chordmaster generate --output-file /root/progression.mid
```

#### Database Errors
```bash
# Error: Database not found
chordmaster database --database-path ./nonexistent --operation info

# Error: Invalid vector format
chordmaster database --operation add --input-file invalid.json
```

### Error Recovery

#### Retry Logic
```bash
# Retry failed operations
chordmaster batch \
  --operation vectorize \
  --input-files "*.mid" \
  --error-handling continue \
  --retry-attempts 3
```

#### Backup and Recovery
```bash
# Create backup before major operations
cp -r ./vectors ./vectors_backup

# Recover from backup if needed
cp -r ./vectors_backup ./vectors
```

## Performance Optimization

### Parallel Processing
```bash
# Use multiple cores for batch operations
chordmaster batch \
  --operation generate \
  --parallel-jobs 8 \
  --batch-size 50
```

### Memory Management
```bash
# Process files in smaller batches to manage memory
chordmaster batch \
  --operation vectorize \
  --input-files "*.mid" \
  --batch-size 10 \
  --parallel-jobs 2
```

### Database Optimization
```bash
# Optimize database performance
chordmaster database \
  --database-path ./vectors \
  --operation rebuild

# Use metadata filtering to reduce search space
chordmaster database \
  --operation search \
  --query-vector 0.1 0.2 0.3 \
  --metadata-filter '{"key": "C", "complexity": 3}'
```

## Logging and Debugging

### Verbose Output
```bash
chordmaster --verbose generate --key C --mode major
```

### Debug Mode
```bash
chordmaster --debug --log-level DEBUG generate --key C --mode major
```

### Log Files
```bash
# Set log file location
export CHORDMASTER_LOG_FILE=./logs/chordmaster.log

# View recent logs
tail -f ./logs/chordmaster.log
```

## Integration Examples

### Music Production Pipeline
```bash
#!/bin/bash
# Complete music production pipeline

# 1. Generate chord progressions
chordmaster batch \
  --operation generate \
  --output-directory ./progressions \
  --parallel-jobs 4

# 2. Convert to MIDI and analyze
for prog in ./progressions/*.json; do
  base=$(basename "$prog" .json)
  chordmaster generate \
    --input-file "$prog" \
    --output-format midi \
    --output-file "./midi/${base}.mid"
done

# 3. Build vector database
chordmaster batch \
  --operation vectorize \
  --input-files "./midi/*.mid" \
  --output-directory ./vectors

# 4. Find similar progressions
chordmaster database \
  --database-path ./vectors \
  --operation search \
  --query-vector "$(cat ./vectors/progression_001.json | jq '.vector')" \
  --max-results 10 \
  --output-file ./similar.json
```

### Automated Composition System
```bash
#!/bin/bash
# Automated composition with feedback loop

TARGET_COUNT=100
SIMILARITY_THRESHOLD=0.9

count=0
while [ $count -lt $TARGET_COUNT ]; do
  # Generate new progression
  chordmaster generate \
    --key C \
    --mode major \
    --length 16 \
    --complexity $((RANDOM % 5 + 1)) \
    --randomness 0.7 \
    --output-file "./candidates/prog_$(date +%s).json"

  # Check similarity to existing progressions
  similarity=$(chordmaster database \
    --database-path ./vectors \
    --operation search \
    --query-vector "$(cat "./candidates/prog_$(date +%s).json" | jq '.vector')" \
    --max-results 1 \
    --output-format json | jq '.results[0].similarity')

  # Keep if unique enough
  if (( $(echo "$similarity < $SIMILARITY_THRESHOLD" | bc -l) )); then
    echo "Keeping unique progression: $(basename "$prog" .json)"
    count=$((count + 1))
  else
    rm "./candidates/$(basename "$prog")"
  fi
done
```

This CLI guide provides comprehensive coverage of all command-line tools and capabilities in ChordMaster. For more advanced usage patterns and integration examples, see the [Advanced Features Tutorial](../tutorials/advanced_features.md) and [Integration Examples](../tutorials/integration_examples.md).