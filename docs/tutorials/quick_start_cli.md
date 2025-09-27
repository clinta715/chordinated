# 5-Minute CLI Quick Start

Get started with ChordMaster's command-line interface in just 5 minutes!

## What You'll Learn

In this tutorial, you'll learn how to:
- Install ChordMaster CLI
- Generate your first chord progression
- Analyze MIDI files
- Search for similar progressions
- Export results

## Prerequisites

- Python 3.8 or higher
- 5 minutes of time
- Basic command-line knowledge

## Step 1: Installation (1 minute)

### Install ChordMaster
```bash
pip install chordmaster
```

### Verify Installation
```bash
chordmaster --version
```

You should see version information displayed. If you get a "command not found" error, make sure Python and pip are in your PATH.

## Step 2: Generate Your First Chord Progression (2 minutes)

### Basic Generation
```bash
chordmaster generate --key C --mode major --length 8
```

This command generates an 8-chord progression in C major. You'll see output like:
```
Chord Progression (8 chords)
==================================================
 1. C
 2. F
 3. G
 4. C
 5. Am
 6. F
 7. G
 8. C
```

### Try Different Keys and Modes
```bash
# A minor progression
chordmaster generate --key A --mode minor --length 8

# D dorian (jazzy sound)
chordmaster generate --key D --mode dorian --length 12

# G mixolydian (bluesy sound)
chordmaster generate --key G --mode mixolydian --length 16
```

### Experiment with Complexity
```bash
# Simple progression (level 1)
chordmaster generate --key C --mode major --length 8 --complexity 1

# Complex progression (level 5)
chordmaster generate --key C --mode major --length 16 --complexity 5
```

## Step 3: Export Your Progressions (1 minute)

### Export as MIDI
```bash
chordmaster generate --key C --mode major --length 8 --output-format midi --output-file my_progression.mid
```

### Export as JSON
```bash
chordmaster generate --key A --mode minor --length 12 --output-format json --output-file my_progression.json
```

### Export as Text
```bash
chordmaster generate --key D --mode dorian --length 8 --output-format text --output-file my_progression.txt
```

## Step 4: Analyze MIDI Files (1 minute)

### Vectorize a MIDI File
```bash
# Create a test MIDI file first
chordmaster generate --key C --mode major --length 8 --output-format midi --output-file test.mid

# Vectorize it
chordmaster vectorize --input-file test.mid --output-format json
```

### Try with Your Own MIDI Files
```bash
# Replace 'your_song.mid' with an actual MIDI file
chordmaster vectorize --input-file your_song.mid --output-format json --output-file analysis.json
```

## Step 5: Search for Similar Progressions (1 minute)

### Set Up a Vector Database
```bash
# Create database directory
mkdir -p ./my_vectors

# Initialize database
chordmaster database --database-path ./my_vectors --operation info
```

### Add Progressions to Database
```bash
# Generate and add multiple progressions
chordmaster generate --key C --mode major --length 8 --output-format json --output-file prog1.json
chordmaster generate --key G --mode major --length 8 --output-format json --output-file prog2.json
chordmaster generate --key A --mode minor --length 8 --output-format json --output-file prog3.json

# Vectorize and add to database
for file in prog*.json; do
  chordmaster vectorize --input-file "$file" --output-format json --output-file "${file%.json}_vector.json"
  chordmaster database --database-path ./my_vectors --operation add --input-file "${file%.json}_vector.json"
done
```

### Search for Similar Progressions
```bash
# Search the database
chordmaster database --database-path ./my_vectors --operation search --query-vector 0.1 0.2 0.3 0.4 0.5 --max-results 3
```

## Bonus: Advanced Features (2 minutes)

### Batch Processing
```bash
# Generate 10 different progressions
chordmaster batch --operation generate --output-directory ./batch_output --parallel-jobs 4
```

### Custom Configuration
```bash
# Create configuration
chordmaster --create-config

# Use custom settings
chordmaster generate --config-file config/advanced.json --key C --mode major --length 16
```

### Tool Information
```bash
# Get help for any tool
chordmaster generate --help
chordmaster vectorize --help
chordmaster database --help

# List all available tools
chordmaster --list-tools

# Get detailed tool information
chordmaster --tool-info generate
```

## Troubleshooting

### Common Issues

#### "Command not found"
```bash
# Make sure Python and pip are in your PATH
python --version
pip --version

# Try using python -m
python -m chordmaster --version

# On Windows, try py instead of python
py -m chordmaster --version
```

#### Installation Problems
```bash
# Update pip first
pip install --upgrade pip

# Install with user flag if permission denied
pip install --user chordmaster

# Try alternative installation
python -m pip install chordmaster
```

#### Database Issues
```bash
# Check database permissions
ls -la ./my_vectors

# Recreate database if corrupted
rm -rf ./my_vectors
mkdir -p ./my_vectors
chordmaster database --database-path ./my_vectors --operation info
```

## What You've Accomplished

In just 5 minutes, you've learned how to:

✅ Install ChordMaster CLI
✅ Generate chord progressions in different keys and modes
✅ Export progressions in multiple formats
✅ Analyze MIDI files and create vector representations
✅ Search for similar progressions using vector database
✅ Use advanced features like batch processing

## Next Steps

Now that you're comfortable with the basics, try:

- **[GUI Quick Start](quick_start_gui.md)**: Learn the graphical interface
- **[Advanced Features](advanced_features.md)**: Explore advanced usage patterns
- **[Integration Examples](integration_examples.md)**: See how to integrate with DAWs and other tools
- **[Implementation Guide](../implementation_guide.md)**: Understand the system architecture
- **[CLI Guide](../cli_guide.md)**: Master all CLI tools and options

## Getting Help

- **Main Documentation**: See the [README](../../README.md) for comprehensive information
- **Full CLI Guide**: Check [CLI Guide](../cli_guide.md) for detailed command reference
- **Support**: Visit [Support Documentation](../support/) for troubleshooting and FAQs

Congratulations! You're now ready to use ChordMaster's powerful command-line tools for music creation and analysis. 🎵✨