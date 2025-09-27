# Advanced Features Tutorial

Master ChordMaster's advanced capabilities for professional music production and analysis.

## What You'll Learn

In this tutorial, you'll explore:
- Advanced chord generation techniques
- Sophisticated analysis workflows
- Custom configuration and scripting
- Professional integration patterns
- Performance optimization strategies

## Prerequisites

- Basic ChordMaster knowledge (completed quick start tutorials)
- Understanding of music theory concepts
- Experience with command-line tools
- 30-45 minutes of focused time

## Advanced Chord Generation

### 1. Sophisticated Parameter Control

#### Fine-Tuning Generation Parameters
```bash
# Custom randomness curves
chordmaster generate \
  --key Bb \
  --mode lydian \
  --length 32 \
  --complexity 5 \
  --randomness 0.3 \
  --tempo 140 \
  --use-extensions \
  --enforce-voice-leading \
  --output-format json
```

#### Mode-Specific Generation
```bash
# Dorian mode with characteristic intervals
chordmaster generate --key D --mode dorian --length 16 --complexity 4

# Phrygian dominant scale
chordmaster generate --key E --mode phrygian --length 12 --complexity 5

# Lydian mode for dreamy progressions
chordmaster generate --key F --mode lydian --length 24 --complexity 3
```

#### Complexity Layer Analysis
```bash
# Generate progressions at different complexity levels
for complexity in {1..5}; do
  chordmaster generate \
    --key C \
    --mode major \
    --length 16 \
    --complexity $complexity \
    --output-file "complexity_${complexity}.json"
done
```

### 2. Custom Constraint Systems

#### Voice Leading Enforcement
```bash
# Strict voice leading rules
chordmaster generate \
  --key A \
  --mode minor \
  --length 16 \
  --complexity 4 \
  --enforce-voice-leading \
  --max-voice-movement 3
```

#### Harmonic Function Control
```bash
# Emphasize specific harmonic functions
chordmaster generate \
  --key G \
  --mode major \
  --length 32 \
  --complexity 5 \
  --function-preference dominant \
  --resolution-strength high
```

## Advanced Analysis Techniques

### 1. Multi-Modal Analysis

#### Comprehensive Feature Extraction
```bash
# Full analysis pipeline
chordmaster vectorize \
  --input-file complex_progression.mid \
  --vector-type full \
  --window-size 16 \
  --hop-length 4 \
  --include-metadata \
  --normalize \
  --output-format json
```

#### Comparative Analysis
```bash
# Compare multiple progressions
chordmaster batch \
  --operation vectorize \
  --input-files "progression_*.mid" \
  --output-directory ./analysis_results

# Generate similarity matrix
chordmaster database \
  --database-path ./vectors \
  --operation search \
  --batch-analysis \
  --output-file similarity_matrix.json
```

### 2. Temporal Analysis

#### Rhythm and Timing Analysis
```bash
# Extract temporal features
chordmaster vectorize \
  --input-file rhythmic_progression.mid \
  --vector-type temporal \
  --tempo-analysis \
  --rhythm-complexity \
  --beat-alignment
```

#### Groove and Feel Analysis
```bash
# Analyze swing and groove
chordmaster vectorize \
  --input-file groove_example.mid \
  --groove-analysis \
  --swing-factor \
  --microtiming-analysis
```

## Custom Configuration and Scripting

### 1. Advanced Configuration

#### Environment-Specific Configuration
```bash
# Professional studio configuration
chordmaster --create-config --config-path ./studio_config

# Edit configuration file
cat > ./studio_config/advanced.json << 'EOF'
{
  "system": {
    "log_level": "INFO",
    "data_directory": "/Volumes/StudioDrive/ChordMaster"
  },
  "generation": {
    "default_key": "C",
    "default_mode": "major",
    "complexity_range": [3, 5],
    "length_preference": "long",
    "use_extensions": true,
    "voice_leading": "strict"
  },
  "vectorization": {
    "default_vector_type": "composite",
    "dimensions": 256,
    "window_size": 32,
    "analysis_depth": "comprehensive"
  },
  "export": {
    "default_format": "midi",
    "auto_normalize": true,
    "embed_metadata": true
  }
}
EOF
```

#### Project-Based Workflows
```bash
# Project setup
PROJECT_NAME="my_album_project"
mkdir -p "$PROJECT_NAME"/{progressions,analysis,vectors,export,config}

# Generate configuration for project
chordmaster --create-config --config-path "./$PROJECT_NAME/config"

# Generate multiple progressions for project
chordmaster batch \
  --operation generate \
  --output-directory "./$PROJECT_NAME/progressions" \
  --parallel-jobs 8
```

### 2. Automation Scripts

#### Batch Generation Script
```bash
#!/bin/bash
# advanced_generation.sh

PROJECT_DIR="./my_project"
KEYS=("C" "G" "D" "A" "E" "B" "F#" "Bb")
MODES=("major" "minor" "dorian" "mixolydian" "lydian")

echo "Starting advanced batch generation..."

for key in "${KEYS[@]}"; do
  for mode in "${MODES[@]}"; do
    for complexity in {3..5}; do
      for length in 16 24 32; do
        filename="prog_${key}_${mode}_c${complexity}_l${length}.json"

        echo "Generating: $filename"

        chordmaster generate \
          --key "$key" \
          --mode "$mode" \
          --length "$length" \
          --complexity "$complexity" \
          --use-extensions \
          --output-format json \
          --output-file "$PROJECT_DIR/progressions/$filename" \
          --include-metadata
      done
    done
  done
done

echo "Batch generation complete!"
```

#### Analysis Pipeline Script
```bash
#!/bin/bash
# analysis_pipeline.sh

PROJECT_DIR="./my_project"
MIDI_DIR="$PROJECT_DIR/progressions"
VECTOR_DIR="$PROJECT_DIR/vectors"
ANALYSIS_DIR="$PROJECT_DIR/analysis"

# Step 1: Vectorize all progressions
echo "Step 1: Vectorizing progressions..."
chordmaster batch \
  --operation vectorize \
  --input-files "$MIDI_DIR/*.json" \
  --output-directory "$VECTOR_DIR" \
  --parallel-jobs 4

# Step 2: Build database
echo "Step 2: Building vector database..."
chordmaster database \
  --database-path "$VECTOR_DIR" \
  --operation rebuild

# Step 3: Perform comprehensive analysis
echo "Step 3: Running analysis..."
for vector_file in "$VECTOR_DIR"/*.json; do
  filename=$(basename "$vector_file" .json)
  echo "Analyzing: $filename"

  chordmaster database \
    --database-path "$VECTOR_DIR" \
    --operation search \
    --query-vector "$(cat "$vector_file" | jq '.vector')" \
    --max-results 10 \
    --output-file "$ANALYSIS_DIR/${filename}_analysis.json"
done

echo "Analysis pipeline complete!"
```

## Professional Integration Patterns

### 1. DAW Integration

#### MIDI Export for DAWs
```bash
# Generate progression for specific DAW requirements
chordmaster generate \
  --key C \
  --mode major \
  --length 32 \
  --tempo 120 \
  --output-format midi \
  --output-file daw_progression.mid \
  --midi-format 1 \
  --instrument piano \
  --velocity-range 64 127
```

#### Ableton Live Integration
```bash
# Generate clip-ready progressions
chordmaster generate \
  --key A \
  --mode minor \
  --length 16 \
  --tempo 128 \
  --output-format midi \
  --output-file ableton_clip.mid \
  --clip-mode true \
  --warp-markers true
```

#### Logic Pro Integration
```bash
# Generate Logic-compatible files
chordmaster generate \
  --key G \
  --mode mixolydian \
  --length 24 \
  --tempo 140 \
  --output-format midi \
  --output-file logic_project.mid \
  --time-signature "4/4" \
  --key-signature "G_major"
```

### 2. Studio Production Workflows

#### Album Production Pipeline
```bash
#!/bin/bash
# album_production.sh

ALBUM_DIR="./album_project"
TRACK_COUNT=12

# Generate progressions for each track
for track_num in $(seq -f "%02g" 1 $TRACK_COUNT); do
  echo "Generating progression for Track $track_num"

  # Randomize parameters for variety
  key=$(shuf -n 1 -e C G D A E B F# Bb)
  mode=$(shuf -n 1 -e major minor dorian mixolydian lydian)
  complexity=$((RANDOM % 3 + 3))  # 3-5
  length=$((RANDOM % 17 + 16))   # 16-32

  chordmaster generate \
    --key "$key" \
    --mode "$mode" \
    --length "$length" \
    --complexity "$complexity" \
    --output-format midi \
    --output-file "$ALBUM_DIR/track_${track_num}.mid"
done

echo "Album progression generation complete!"
```

#### Mastering and Quality Control
```bash
# Quality analysis script
QUALITY_THRESHOLD=0.8
PROJECT_DIR="./my_project"

# Analyze all generated progressions
for midi_file in "$PROJECT_DIR"/*.mid; do
  echo "Analyzing: $(basename "$midi_file")"

  # Vectorize
  vector_file="${midi_file%.mid}_vector.json"
  chordmaster vectorize \
    --input-file "$midi_file" \
    --output-format json \
    --output-file "$vector_file"

  # Compare against reference database
  similarity=$(chordmaster database \
    --database-path ./reference_vectors \
    --operation search \
    --query-vector "$(cat "$vector_file" | jq '.vector')" \
    --max-results 1 \
    --output-format text | grep -o '[0-9]\+\.[0-9]\+')

  # Check quality threshold
  if (( $(echo "$similarity >= $QUALITY_THRESHOLD" | bc -l) )); then
    echo "✓ Quality check passed: $similarity"
  else
    echo "✗ Quality check failed: $similarity (below threshold $QUALITY_THRESHOLD)"
  fi
done
```

## Performance Optimization

### 1. System Optimization

#### Memory Management
```bash
# Optimize for large datasets
chordmaster generate \
  --key C \
  --mode major \
  --length 64 \
  --complexity 5 \
  --memory-efficient \
  --batch-size 10
```

#### Parallel Processing
```bash
# Maximize CPU utilization
chordmaster batch \
  --operation vectorize \
  --input-files "*.mid" \
  --parallel-jobs $(nproc) \
  --batch-size 50 \
  --progress-bar
```

### 2. Database Optimization

#### Index Optimization
```bash
# Optimize database indexes
chordmaster database \
  --database-path ./vectors \
  --operation rebuild \
  --index-type hnsw \
  --ef-construction 200 \
  --m 16
```

#### Query Optimization
```bash
# Optimized search with metadata filtering
chordmaster database \
  --database-path ./vectors \
  --operation search \
  --query-vector 0.1 0.2 0.3 0.4 0.5 \
  --max-results 100 \
  --metadata-filter '{"complexity": {"$gte": 3}, "key": "C"}' \
  --similarity-threshold 0.7
```

## Advanced Visualization

### 1. Custom Visualization Scripts

#### Similarity Network Visualization
```python
import matplotlib.pyplot as plt
import networkx as nx
import json

# Load similarity data
with open('similarity_matrix.json', 'r') as f:
    similarity_data = json.load(f)

# Create graph
G = nx.Graph()

# Add nodes
for i, prog in enumerate(similarity_data['progressions']):
    G.add_node(i, name=prog['filename'])

# Add edges based on similarity
for i in range(len(similarity_data['matrix'])):
    for j in range(i + 1, len(similarity_data['matrix'][i])):
        similarity = similarity_data['matrix'][i][j]
        if similarity > 0.7:  # Threshold
            G.add_edge(i, j, weight=similarity)

# Draw graph
plt.figure(figsize=(12, 8))
pos = nx.spring_layout(G)
nx.draw(G, pos, with_labels=True, node_color='lightblue', edge_color='gray')
plt.title('Chord Progression Similarity Network')
plt.show()
```

#### Harmonic Analysis Visualization
```python
import seaborn as sns
import pandas as pd
import matplotlib.pyplot as plt

# Load analysis data
analysis_data = []
for filename in os.listdir('./analysis'):
    if filename.endswith('_analysis.json'):
        with open(f'./analysis/{filename}', 'r') as f:
            data = json.load(f)
            analysis_data.append({
                'filename': filename,
                'complexity': data['metadata']['complexity'],
                'similarity_score': data['results'][0]['score'],
                'key': data['metadata']['key'],
                'mode': data['metadata']['mode']
            })

# Create DataFrame
df = pd.DataFrame(analysis_data)

# Create visualization
plt.figure(figsize=(12, 8))

# Complexity vs Similarity scatter plot
plt.subplot(2, 2, 1)
sns.scatterplot(data=df, x='complexity', y='similarity_score', hue='mode')
plt.title('Complexity vs Similarity Score')

# Key distribution
plt.subplot(2, 2, 2)
df['key'].value_counts().plot(kind='bar')
plt.title('Key Distribution')

# Mode distribution
plt.subplot(2, 2, 3)
df['mode'].value_counts().plot(kind='bar')
plt.title('Mode Distribution')

# Correlation heatmap
plt.subplot(2, 2, 4)
numeric_cols = ['complexity', 'similarity_score']
correlation = df[numeric_cols].corr()
sns.heatmap(correlation, annot=True, cmap='coolwarm')
plt.title('Feature Correlation')

plt.tight_layout()
plt.show()
```

## Professional Workflows

### 1. Composer Workflow

#### Thematic Development
```bash
# Develop musical themes systematically
THEME_KEY="F#"
THEME_MODE="minor"

# Generate theme variations
for variation in {1..5}; do
  chordmaster generate \
    --key "$THEME_KEY" \
    --mode "$THEME_MODE" \
    --length $((16 + variation * 4)) \
    --complexity $((3 + variation)) \
    --randomness $((variation * 0.15)) \
    --output-file "theme_variation_${variation}.mid"
done
```

#### Orchestral Arrangement
```bash
# Generate progressions for different orchestral sections
SECTIONS=("strings" "woodwinds" "brass" "percussion")

for section in "${SECTIONS[@]}"; do
  case $section in
    "strings")
      complexity=4; length=32; mode="major"
      ;;
    "woodwinds")
      complexity=3; length=24; mode="dorian"
      ;;
    "brass")
      complexity=5; length=16; mode="mixolydian"
      ;;
    "percussion")
      complexity=2; length=64; mode="minor"
      ;;
  esac

  chordmaster generate \
    --key "C" \
    --mode "$mode" \
    --length "$length" \
    --complexity "$complexity" \
    --output-file "${section}_progression.mid"
done
```

### 2. Producer Workflow

#### Track Assembly
```bash
# Assemble multi-track project
PROJECT_NAME="new_track"
mkdir -p "$PROJECT_NAME"/{stems,reference,final}

# Generate chord progression backbone
chordmaster generate \
  --key "A" \
  --mode "minor" \
  --length 32 \
  --complexity 4 \
  --tempo 128 \
  --output-file "$PROJECT_NAME/backbone.mid"

# Create variations for different sections
chordmaster generate \
  --key "A" \
  --mode "minor" \
  --length 16 \
  --complexity 3 \
  --output-file "$PROJECT_NAME/verse.mid"

chordmaster generate \
  --key "C" \
  --mode "major" \
  --length 16 \
  --complexity 4 \
  --output-file "$PROJECT_NAME/chorus.mid"
```

#### Reference Track Analysis
```bash
# Analyze reference tracks for style matching
REFERENCE_DIR="./reference_tracks"

for track in "$REFERENCE_DIR"/*.mid; do
  echo "Analyzing: $(basename "$track")"

  # Extract features
  chordmaster vectorize \
    --input-file "$track" \
    --vector-type full \
    --output-file "${track%.mid}_features.json"

  # Compare with existing database
  chordmaster database \
    --database-path ./style_database \
    --operation search \
    --query-vector "$(cat "${track%.mid}_features.json" | jq '.vector')" \
    --max-results 5 \
    --output-file "${track%.mid}_matches.json"
done
```

## Troubleshooting Advanced Features

### Performance Issues
```bash
# Monitor system resources
htop

# Profile specific operations
python -m cProfile -s time chordmaster generate --key C --mode major --length 64

# Check memory usage
python -c "
import psutil
import os
process = psutil.Process(os.getpid())
print(f'Memory usage: {process.memory_info().rss / 1024 / 1024:.2f} MB')
"
```

### Database Problems
```bash
# Diagnose database issues
chordmaster database --database-path ./vectors --operation stats
chordmaster database --database-path ./vectors --operation health

# Rebuild corrupted database
chordmaster database --database-path ./vectors --operation rebuild --force
```

### Configuration Conflicts
```bash
# Validate configuration
chordmaster --validate-config ./config/advanced.json

# Check for environment conflicts
env | grep CHORDMASTER

# Debug configuration loading
CHORDMASTER_LOG_LEVEL=DEBUG chordmaster generate --key C --mode major --length 8
```

## Best Practices

### 1. Project Organization
```
my_chordmaster_project/
├── config/
│   ├── studio.json
│   ├── laptop.json
│   └── templates/
├── data/
│   ├── progressions/
│   ├── vectors/
│   └── analysis/
├── scripts/
│   ├── generation/
│   ├── analysis/
│   └── utilities/
├── exports/
│   ├── midi/
│   ├── audio/
│   └── reports/
└── documentation/
```

### 2. Version Control
```bash
# Track important files
git add config/studio.json
git add scripts/

# Use .gitignore for large files
echo "*.mid" >> .gitignore
echo "*/vectors/*" >> .gitignore
echo "*/data/cache/*" >> .gitignore
```

### 3. Documentation
```bash
# Keep project documentation
echo "# $(date): Project setup and configuration" >> PROJECT_NOTES.md
echo "- Configuration: studio.json" >> PROJECT_NOTES.md
echo "- Database: ./data/vectors" >> PROJECT_NOTES.md
echo "- Scripts: ./scripts/" >> PROJECT_NOTES.md
```

## Next Steps

Now that you've mastered advanced features, you can:

- **[Integration Examples](integration_examples.md)**: See real-world integration scenarios
- **[Implementation Guide](../implementation_guide.md)**: Deep dive into system architecture
- **[CLI Guide](../cli_guide.md)**: Master command-line automation
- **[GUI Guide](../gui_guide.md)**: Explore advanced GUI workflows
- **[Developer Documentation](../developers/)**: Contribute to ChordMaster development

This tutorial has equipped you with professional-level skills for using ChordMaster in advanced music production scenarios. Your enhanced capabilities will enable more sophisticated compositions, deeper analysis, and streamlined workflows in your music projects.