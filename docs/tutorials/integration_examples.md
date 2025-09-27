# Integration Examples

Learn how to integrate ChordMaster with popular DAWs, music production tools, and creative workflows.

## What You'll Learn

In this tutorial, you'll explore:
- DAW integration patterns (Ableton Live, Logic Pro, FL Studio, Reaper)
- Plugin development examples
- API integration scenarios
- Workflow automation scripts
- Custom tool integration

## Prerequisites

- ChordMaster installed and configured
- Familiarity with at least one DAW
- Basic programming knowledge for custom integrations
- 45-60 minutes for comprehensive exploration

## DAW Integration

### 1. Ableton Live Integration

#### MIDI Export for Ableton
```bash
# Generate Ableton-compatible progression
chordmaster generate \
  --key C \
  --mode minor \
  --length 32 \
  --tempo 128 \
  --output-format midi \
  --output-file ableton_progression.mid \
  --midi-format 1 \
  --instrument piano \
  --clip-mode true
```

#### Ableton Live Workflow Script
```python
# ableton_integration.py
import subprocess
import json
import os

def generate_ableton_progression(key, mode, length=32):
    """Generate progression optimized for Ableton Live."""

    cmd = [
        'chordmaster', 'generate',
        '--key', key,
        '--mode', mode,
        '--length', str(length),
        '--tempo', '128',
        '--output-format', 'midi',
        '--output-file', f'ableton_{key}_{mode}_{length}.mid',
        '--include-metadata'
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        print(f"Generated Ableton progression: {key} {mode}")
        return f'ableton_{key}_{mode}_{length}.mid'
    else:
        print(f"Error: {result.stderr}")
        return None

# Generate multiple progressions for Ableton Live set
progressions = [
    ('C', 'minor', 32),
    ('G', 'major', 16),
    ('A', 'dorian', 24),
    ('F', 'mixolydian', 32)
]

for key, mode, length in progressions:
    generate_ableton_progression(key, mode, length)
```

#### Ableton Live Rack Setup
```bash
# Create Ableton Live rack with ChordMaster integration
# 1. Create new MIDI track
# 2. Set input to ChordMaster MIDI output
# 3. Configure external instrument device
# 4. Map parameters to ChordMaster controls
# 5. Set up automation for dynamic progression changes
```

### 2. Logic Pro Integration

#### Logic Pro MIDI Export
```bash
# Generate Logic Pro compatible files
chordmaster generate \
  --key D \
  --mode lydian \
  --length 48 \
  --tempo 120 \
  --output-format midi \
  --output-file logic_progression.mid \
  --time-signature "4/4" \
  --key-signature "D_major" \
  --include-metadata
```

#### Logic Pro Apple Script Integration
```applescript
-- Logic Pro Apple Script for ChordMaster integration
tell application "Logic Pro X"
  -- Create new software instrument track
  set newTrack to make new audio track at end of tracks
  set instrument of newTrack to instrument "Piano"

  -- Import ChordMaster generated MIDI
  tell newTrack
    set MIDI file to import "chordmaster_progression.mid"
  end tell

  -- Set track parameters
  set volume of newTrack to 0.8
  set pan of newTrack to 0.0

  -- Create arrangement markers
  make arrangement track marker at 1.0 with properties {name:"Verse", color:"Blue"}
  make arrangement track marker at 9.0 with properties {name:"Chorus", color:"Red"}

end tell
```

#### Logic Pro Environment Objects
```bash
# Create custom Logic Pro environment for ChordMaster
# 1. Open Environment window (Cmd+8)
# 2. Create new Multi Instrument object
# 3. Map ChordMaster MIDI channels to instruments
# 4. Set up transformer objects for parameter control
# 5. Connect to ChordMaster MIDI output
```

### 3. FL Studio Integration

#### FL Studio Pattern Generation
```bash
# Generate FL Studio compatible patterns
chordmaster generate \
  --key A \
  --mode minor \
  --length 16 \
  --tempo 140 \
  --output-format midi \
  --output-file fl_pattern.mid \
  --pattern-mode true \
  --grid-snap 1/16
```

#### FL Studio Python API Integration
```python
# fl_studio_integration.py
import subprocess
import json

def generate_fl_pattern(key, mode, pattern_length=16):
    """Generate chord pattern for FL Studio."""

    cmd = [
        'chordmaster', 'generate',
        '--key', key,
        '--mode', mode,
        '--length', str(pattern_length),
        '--tempo', '140',
        '--output-format', 'midi',
        '--output-file', f'fl_{key}_{mode}_{pattern_length}.mid',
        '--include-metadata',
        '--pattern-mode'
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        return f'fl_{key}_{mode}_{pattern_length}.mid'
    else:
        print(f"Error: {result.stderr}")
        return None

# Generate FL Studio patterns
patterns = [
    ('C', 'minor', 16),
    ('G', 'major', 8),
    ('F', 'dorian', 32),
    ('Bb', 'mixolydian', 16)
]

for key, mode, length in patterns:
    pattern_file = generate_fl_pattern(key, mode, length)
    if pattern_file:
        print(f"Generated FL Studio pattern: {pattern_file}")
```

### 4. Reaper Integration

#### Reaper Project Generation
```bash
# Generate Reaper project components
chordmaster generate \
  --key E \
  --mode phrygian \
  --length 24 \
  --tempo 110 \
  --output-format midi \
  --output-file reaper_track.mid \
  --reaper-mode true \
  --track-name "ChordMaster_Progression"
```

#### Reaper SWS Extension Integration
```lua
-- Reaper Lua script for ChordMaster integration
function GenerateChordProgression()
  local key = "C"
  local mode = "major"
  local length = 16

  -- Call ChordMaster CLI
  local command = string.format(
    'chordmaster generate --key %s --mode %s --length %d --output-format midi --output-file temp.mid',
    key, mode, length
  )

  os.execute(command)

  -- Import into Reaper
  local track = reaper.InsertTrackAtIndex(0, false)
  reaper.InsertMedia("temp.mid", 0)

  -- Clean up
  os.remove("temp.mid")
end

reaper.defer(GenerateChordProgression)
```

## Plugin Development

### 1. VST Plugin Development

#### Basic VST Structure
```cpp
// ChordMasterVST.h
class ChordMasterVST : public AudioProcessor
{
public:
    ChordMasterVST();
    ~ChordMasterVST();

    void prepareToPlay (double sampleRate, int samplesPerBlock) override;
    void releaseResources() override;
    void processBlock (AudioBuffer<float>&, MidiBuffer&) override;

    AudioProcessorEditor* createEditor() override;
    bool hasEditor() const override;

    const String getName() const override;
    bool acceptsMidi() const override;
    bool producesMidi() const override;
    double getTailLengthSeconds() const override;

private:
    // ChordMaster integration
    std::unique_ptr<ChordMaster::Generator> generator;
    std::unique_ptr<ChordMaster::Database> database;

    // Parameters
    AudioParameterChoice* keyParam;
    AudioParameterChoice* modeParam;
    AudioParameterInt* lengthParam;
    AudioParameterInt* complexityParam;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (ChordMasterVST)
};
```

#### VST Implementation
```cpp
// ChordMasterVST.cpp
ChordMasterVST::ChordMasterVST()
    : AudioProcessor (BusesProperties().withInput  ("Input",  AudioChannelSet::stereo(), true)
                                       .withOutput ("Output", AudioChannelSet::stereo(), true)
                                       .withInput  ("MIDI",   MidiChannelSet::midiChannelSet(), true)
                                       .withOutput ("MIDI",   MidiChannelSet::midiChannelSet(), true))
{
    // Initialize ChordMaster components
    generator = std::make_unique<ChordMaster::Generator>();
    database = std::make_unique<ChordMaster::Database>();

    // Set up parameters
    keyParam = new AudioParameterChoice ("key", "Key", StringArray {"C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"}, 0);
    modeParam = new AudioParameterChoice ("mode", "Mode", StringArray {"major", "minor", "dorian", "phrygian", "lydian", "mixolydian", "locrian", "harmonic_minor"}, 0);
    lengthParam = new AudioParameterInt ("length", "Length", 4, 32, 8);
    complexityParam = new AudioParameterInt ("complexity", "Complexity", 1, 5, 3);

    addParameter (keyParam);
    addParameter (modeParam);
    addParameter (lengthParam);
    addParameter (complexityParam);
}

void ChordMasterVST::processBlock (AudioBuffer<float>& buffer, MidiBuffer& midiMessages)
{
    // Generate chord progression
    auto* key = static_cast<AudioParameterChoice*> (getParameters()[0]);
    auto* mode = static_cast<AudioParameterChoice*> (getParameters()[1]);
    auto* length = static_cast<AudioParameterInt*> (getParameters()[2]);
    auto* complexity = static_cast<AudioParameterInt*> (getParameters()[3]);

    if (shouldGenerate) {
        progression = generator->generate(
            key->getCurrentChoiceName().toStdString(),
            mode->getCurrentChoiceName().toStdString(),
            length->get(),
            complexity->get()
        );

        shouldGenerate = false;
    }

    // Convert progression to MIDI
    for (const auto& chord : progression) {
        auto midiMessage = MidiMessage::noteOn(1, chord.midiNote, chord.velocity);
        midiMessages.addEvent(midiMessage, chord.timestamp);
    }
}
```

### 2. Max/MSP Integration

#### Max Patch for ChordMaster
```max
# Max/MSP patch for ChordMaster integration

# External object to interface with ChordMaster CLI
#N obj 100 100 chordmaster_cli;

# Parameters
#N obj 100 200 key_selector;
#N obj 100 250 mode_selector;
#N obj 100 300 length_slider 4 32;
#N obj 100 350 complexity_slider 1 5;

# Connect parameters to CLI object
connect key_selector 0 chordmaster_cli 0;
connect mode_selector 0 chordmaster_cli 1;
connect length_slider 0 chordmaster_cli 2;
connect complexity_slider 0 chordmaster_cli 3;

# Output to MIDI
#N obj 100 400 outlet;
connect chordmaster_cli 0 outlet 0;
```

#### Max/MSP External Object
```cpp
// chordmaster_max.cpp
#include "ext.h"
#include "ext_obex.h"
#include "jpatcher_api.h"

typedef struct _chordmaster_max {
    t_object ob;
    void* outlet;
    // ChordMaster integration
    std::unique_ptr<ChordMaster::Generator> generator;
} t_chordmaster_max;

void* chordmaster_max_new(t_symbol* s, long argc, t_atom* argv) {
    t_chordmaster_max* x = (t_chordmaster_max*)object_alloc(chordmaster_max_class);

    if (x) {
        x->outlet = outlet_new(x, NULL);
        x->generator = std::make_unique<ChordMaster::Generator>();
    }

    return x;
}

void chordmaster_max_generate(t_chordmaster_max* x, t_symbol* key, t_symbol* mode, long length, long complexity) {
    auto progression = x->generator->generate(
        key->s_name,
        mode->s_name,
        length,
        complexity
    );

    // Output progression to Max
    t_atom* atoms = new t_atom[progression.size()];
    for (int i = 0; i < progression.size(); ++i) {
        atom_setsym(atoms + i, gensym(progression[i].name.c_str()));
    }

    outlet_anything(x->outlet, gensym("progression"), progression.size(), atoms);
    delete[] atoms;
}

void chordmaster_max_assist(t_chordmaster_max* x, void* b, long m, long a, char* s) {
    if (m == ASSIST_INLET) {
        switch (a) {
            case 0: sprintf(s, "(symbol) Key (C, D, E, etc.)"); break;
            case 1: sprintf(s, "(symbol) Mode (major, minor, etc.)"); break;
            case 2: sprintf(s, "(int) Length (4-32)"); break;
            case 3: sprintf(s, "(int) Complexity (1-5)"); break;
        }
    } else {
        sprintf(s, "(list) Chord progression");
    }
}
```

## API Integration

### 1. REST API Integration

#### Python API Client
```python
# chordmaster_api_client.py
import requests
import json

class ChordMasterAPI:
    def __init__(self, base_url='http://localhost:8000/api'):
        self.base_url = base_url
        self.session = requests.Session()

    def generate_progression(self, key, mode, length=8, complexity=3):
        """Generate chord progression via API."""
        payload = {
            'key': key,
            'mode': mode,
            'length': length,
            'complexity': complexity
        }

        response = self.session.post(
            f'{self.base_url}/generate',
            json=payload,
            headers={'Content-Type': 'application/json'}
        )

        return response.json()

    def analyze_midi(self, midi_file_path):
        """Analyze MIDI file via API."""
        with open(midi_file_path, 'rb') as f:
            files = {'file': f}
            response = self.session.post(
                f'{self.base_url}/analyze',
                files=files
            )

        return response.json()

    def search_similar(self, query_vector, max_results=10):
        """Search for similar progressions."""
        payload = {
            'query_vector': query_vector,
            'max_results': max_results
        }

        response = self.session.post(
            f'{self.base_url}/search',
            json=payload,
            headers={'Content-Type': 'application/json'}
        )

        return response.json()

# Usage
api = ChordMasterAPI()

# Generate progression
progression = api.generate_progression('C', 'major', 16, 4)
print(f"Generated: {progression['chords']}")

# Analyze file
analysis = api.analyze_midi('my_song.mid')
print(f"Analysis: {analysis}")

# Search similar
similar = api.search_similar([0.1, 0.2, 0.3, 0.4, 0.5])
print(f"Similar progressions: {len(similar['results'])}")
```

#### JavaScript Web Integration
```javascript
// chordmaster_web_integration.js
class ChordMasterWeb {
    constructor(baseUrl = 'http://localhost:8000/api') {
        this.baseUrl = baseUrl;
    }

    async generateProgression(key, mode, length = 8, complexity = 3) {
        const response = await fetch(`${this.baseUrl}/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                key, mode, length, complexity
            })
        });

        return response.json();
    }

    async analyzeMidi(file) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${this.baseUrl}/analyze`, {
            method: 'POST',
            body: formData
        });

        return response.json();
    }

    async searchSimilar(queryVector, maxResults = 10) {
        const response = await fetch(`${this.baseUrl}/search`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                query_vector: queryVector,
                max_results: maxResults
            })
        });

        return response.json();
    }
}

// Usage in web application
const chordmaster = new ChordMasterWeb();

// Generate progression
chordmaster.generateProgression('D', 'dorian', 16, 4)
    .then(result => {
        console.log('Generated progression:', result.chords);
        playProgression(result.chords);
    });

// Analyze uploaded file
document.getElementById('midi-upload').addEventListener('change', (e) => {
    const file = e.target.files[0];
    chordmaster.analyzeMidi(file)
        .then(analysis => {
            displayAnalysis(analysis);
        });
});
```

### 2. Real-time Integration

#### WebSocket Integration
```python
# websocket_integration.py
import asyncio
import websockets
import json
from chordmaster import ChordMaster

async def chordmaster_websocket_handler(websocket, path):
    chordmaster = ChordMaster()

    async for message in websocket:
        data = json.loads(message)

        if data['action'] == 'generate':
            progression = chordmaster.generate(
                key=data['key'],
                mode=data['mode'],
                length=data['length'],
                complexity=data.get('complexity', 3)
            )

            response = {
                'type': 'generation_result',
                'progression': [str(chord) for chord in progression],
                'metadata': {
                    'key': data['key'],
                    'mode': data['mode'],
                    'length': data['length']
                }
            }

            await websocket.send(json.dumps(response))

        elif data['action'] == 'search':
            # Implement search functionality
            results = chordmaster.search(data['query_vector'])

            response = {
                'type': 'search_result',
                'results': results
            }

            await websocket.send(json.dumps(response))

# Start WebSocket server
start_server = websockets.serve(chordmaster_websocket_handler, "localhost", 8765)
asyncio.get_event_loop().run_until_complete(start_server)
asyncio.get_event_loop().run_forever()
```

#### Real-time DAW Sync
```python
# real_time_daw_sync.py
import time
import threading
from chordmaster import ChordMaster

class RealTimeDAWSync:
    def __init__(self, daw_host='localhost', daw_port=12345):
        self.chordmaster = ChordMaster()
        self.daw_host = daw_host
        self.daw_port = daw_port
        self.running = False
        self.current_progression = []

    def start_sync(self):
        """Start real-time synchronization with DAW."""
        self.running = True
        self.sync_thread = threading.Thread(target=self._sync_loop)
        self.sync_thread.start()

    def stop_sync(self):
        """Stop real-time synchronization."""
        self.running = False
        if hasattr(self, 'sync_thread'):
            self.sync_thread.join()

    def _sync_loop(self):
        """Main synchronization loop."""
        while self.running:
            # Check for DAW parameter changes
            daw_params = self._get_daw_parameters()

            if daw_params['generate']:
                # Generate new progression
                progression = self.chordmaster.generate(
                    key=daw_params['key'],
                    mode=daw_params['mode'],
                    length=daw_params['length'],
                    complexity=daw_params['complexity']
                )

                self.current_progression = progression
                self._send_to_daw(progression)

            time.sleep(0.1)  # 100ms polling interval

    def _get_daw_parameters(self):
        """Get current parameters from DAW."""
        # Implementation depends on DAW API
        # This is a placeholder
        return {
            'generate': False,
            'key': 'C',
            'mode': 'major',
            'length': 8,
            'complexity': 3
        }

    def _send_to_daw(self, progression):
        """Send progression to DAW."""
        # Implementation depends on DAW API
        # This is a placeholder
        pass

# Usage
daw_sync = RealTimeDAWSync()
daw_sync.start_sync()

# In DAW, parameter changes will trigger real-time generation
```

## Workflow Automation

### 1. Automated Composition Pipeline

#### Batch Composition Script
```bash
#!/bin/bash
# automated_composition.sh

PROJECT_DIR="./composition_project"
COMPOSITIONS_NEEDED=50
OUTPUT_DIR="$PROJECT_DIR/compositions"

# Create project structure
mkdir -p "$OUTPUT_DIR"
mkdir -p "$PROJECT_DIR/reference"
mkdir -p "$PROJECT_DIR/analysis"

# Generate reference progressions
echo "Generating reference progressions..."
chordmaster batch \
  --operation generate \
  --output-directory "$PROJECT_DIR/reference" \
  --parallel-jobs 8

# Build reference database
echo "Building reference database..."
chordmaster batch \
  --operation vectorize \
  --input-files "$PROJECT_DIR/reference/*.json" \
  --output-directory "$PROJECT_DIR/reference/vectors"

# Generate compositions with quality control
echo "Generating compositions with quality control..."
generated_count=0

while [ $generated_count -lt $COMPOSITIONS_NEEDED ]; do
  # Generate candidate
  candidate_file="$OUTPUT_DIR/candidate_$(date +%s).json"
  chordmaster generate \
    --key $(shuf -n 1 -e C G D A E B F# Bb) \
    --mode $(shuf -n 1 -e major minor dorian mixolydian lydian) \
    --length $((RANDOM % 25 + 8)) \
    --complexity $((RANDOM % 5 + 1)) \
    --output-format json \
    --output-file "$candidate_file"

  # Vectorize candidate
  vector_file="${candidate_file%.json}_vector.json"
  chordmaster vectorize \
    --input-file "$candidate_file" \
    --output-format json \
    --output-file "$vector_file"

  # Check quality against reference
  quality=$(chordmaster database \
    --database-path "$PROJECT_DIR/reference/vectors" \
    --operation search \
    --query-vector "$(cat "$vector_file" | jq '.vector')" \
    --max-results 1 \
    --output-format text | grep -o '[0-9]\+\.[0-9]\+')

  # Accept if quality meets threshold
  if (( $(echo "$quality >= 0.7" | bc -l) )); then
    mv "$candidate_file" "$OUTPUT_DIR/composition_$(printf "%03d" $generated_count).json"
    generated_count=$((generated_count + 1))
    echo "✓ Accepted composition $generated_count (quality: $quality)"
  else
    rm "$candidate_file" "$vector_file"
    echo "✗ Rejected candidate (quality: $quality)"
  fi
done

echo "Composition generation complete! Generated $generated_count compositions."
```

### 2. Audio Processing Pipeline

#### Audio Analysis and Processing
```python
# audio_processing_pipeline.py
import subprocess
import json
import os
from pathlib import Path

class AudioProcessingPipeline:
    def __init__(self, chordmaster_path='chordmaster'):
        self.chordmaster_path = chordmaster_path

    def process_audio_file(self, audio_file, output_dir):
        """Process audio file through ChordMaster pipeline."""

        # Convert audio to MIDI (requires external tool)
        midi_file = self._audio_to_midi(audio_file)

        # Analyze MIDI file
        analysis = self._analyze_midi(midi_file)

        # Generate variations
        variations = self._generate_variations(analysis, num_variations=5)

        # Export results
        self._export_results(variations, output_dir, audio_file.stem)

        return variations

    def _audio_to_midi(self, audio_file):
        """Convert audio file to MIDI (placeholder)."""
        # This would use tools like Basic Pitch, CREPE, or similar
        midi_file = audio_file.with_suffix('.mid')
        # Conversion logic here
        return midi_file

    def _analyze_midi(self, midi_file):
        """Analyze MIDI file with ChordMaster."""
        cmd = [
            self.chordmaster_path, 'vectorize',
            '--input-file', str(midi_file),
            '--output-format', 'json'
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            analysis_file = midi_file.with_suffix('.json')
            with open(analysis_file, 'w') as f:
                f.write(result.stdout)
            return json.loads(result.stdout)
        else:
            raise Exception(f"Analysis failed: {result.stderr}")

    def _generate_variations(self, analysis, num_variations=5):
        """Generate variations based on analysis."""
        variations = []

        for i in range(num_variations):
            # Modify original parameters for variation
            variation_params = analysis.copy()
            variation_params['key'] = self._transpose_key(variation_params['key'], i)
            variation_params['mode'] = self._vary_mode(variation_params['mode'], i)
            variation_params['complexity'] = min(5, max(1, variation_params.get('complexity', 3) + i - 2))

            # Generate variation
            cmd = [
                self.chordmaster_path, 'generate',
                '--key', variation_params['key'],
                '--mode', variation_params['mode'],
                '--length', str(variation_params.get('length', 16)),
                '--complexity', str(variation_params['complexity']),
                '--output-format', 'json'
            ]

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                variation = json.loads(result.stdout)
                variation['variation_id'] = i
                variations.append(variation)

        return variations

    def _transpose_key(self, key, steps):
        """Transpose key by given steps."""
        keys = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        current_index = keys.index(key)
        new_index = (current_index + steps) % 12
        return keys[new_index]

    def _vary_mode(self, mode, variation):
        """Vary mode for musical interest."""
        modes = ['major', 'minor', 'dorian', 'phrygian', 'lydian', 'mixolydian', 'locrian', 'harmonic_minor']
        current_index = modes.index(mode)
        variation_offset = (variation // 2) % len(modes)
        new_index = (current_index + variation_offset) % len(modes)
        return modes[new_index]

    def _export_results(self, variations, output_dir, original_name):
        """Export all results to output directory."""
        for variation in variations:
            filename = f"{original_name}_variation_{variation['variation_id']}.json"
            output_file = Path(output_dir) / filename

            with open(output_file, 'w') as f:
                json.dump(variation, f, indent=2)

# Usage
pipeline = AudioProcessingPipeline()
variations = pipeline.process_audio_file(
    Path('./my_audio.wav'),
    Path('./processed_results')
)

print(f"Generated {len(variations)} variations")
```

## Custom Tool Integration

### 1. Music Theory Tools

#### Integration with Music Theory Libraries
```python
# music_theory_integration.py
from chordmaster import ChordMaster
import music21
import mingus.core.chords as mingus_chords

class MusicTheoryIntegrator:
    def __init__(self):
        self.chordmaster = ChordMaster()

    def analyze_harmonic_function(self, progression):
        """Analyze harmonic function using music21."""
        stream = music21.stream.Stream()

        for chord_str in progression:
            # Parse chord
            chord = music21.harmony.ChordSymbol(chord_str)
            stream.append(chord)

        # Analyze key and harmonic function
        key = stream.analyze('key')
        roman_numerals = stream.romanNumeralAnalysis()

        return {
            'key': str(key),
            'roman_numerals': [str(rn) for rn in roman_numerals],
            'harmonic_functions': self._extract_functions(roman_numerals)
        }

    def validate_voice_leading(self, progression):
        """Validate voice leading rules."""
        if len(progression) < 2:
            return True

        previous_chord = progression[0]

        for current_chord in progression[1:]:
            # Check parallel fifths and octaves
            if self._has_parallel_motion(previous_chord, current_chord):
                return False

            # Check excessive voice movement
            if self._has_excessive_movement(previous_chord, current_chord):
                return False

            previous_chord = current_chord

        return True

    def _extract_functions(self, roman_numerals):
        """Extract harmonic functions from Roman numerals."""
        functions = []

        for rn in roman_numerals:
            rn_str = str(rn)
            if 'I' in rn_str:
                functions.append('tonic')
            elif 'IV' in rn_str or 'ii' in rn_str or 'iv' in rn_str:
                functions.append('subdominant')
            elif 'V' in rn_str or 'vii' in rn_str:
                functions.append('dominant')
            else:
                functions.append('other')

        return functions

    def _has_parallel_motion(self, chord1, chord2):
        """Check for parallel fifths/octaves."""
        # Simplified parallel motion detection
        # In practice, would need full voice leading analysis
        return False

    def _has_excessive_movement(self, chord1, chord2):
        """Check for excessive voice movement."""
        # Simplified movement detection
        # In practice, would analyze individual voices
        return False

# Usage
integrator = MusicTheoryIntegrator()
progression = ['C', 'F', 'G', 'C']

functions = integrator.analyze_harmonic_function(progression)
print(f"Key: {functions['key']}")
print(f"Functions: {functions['harmonic_functions']}")

valid = integrator.validate_voice_leading(progression)
print(f"Valid voice leading: {valid}")
```

### 2. Machine Learning Integration

#### Style Transfer Integration
```python
# ml_style_transfer.py
import torch
import torch.nn as nn
from chordmaster import ChordMaster

class StyleTransferModel(nn.Module):
    def __init__(self, input_size=128, hidden_size=256, output_size=128):
        super(StyleTransferModel, self).__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Linear(hidden_size, hidden_size),
            nn.ReLU()
        )
        self.decoder = nn.Sequential(
            nn.Linear(hidden_size, hidden_size),
            nn.ReLU(),
            nn.Linear(hidden_size, output_size)
        )

    def forward(self, x):
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)
        return decoded

class MLStyleTransfer:
    def __init__(self, model_path=None):
        self.chordmaster = ChordMaster()
        self.model = StyleTransferModel()

        if model_path:
            self.model.load_state_dict(torch.load(model_path))
        else:
            # Initialize with random weights for demonstration
            pass

    def transfer_style(self, source_progression, target_style, strength=0.5):
        """Transfer style from source to target progression."""

        # Vectorize source progression
        source_vector = self._progression_to_vector(source_progression)

        # Get style vector from target style
        style_vector = self._style_to_vector(target_style)

        # Apply style transfer
        transferred_vector = self._apply_style_transfer(
            source_vector, style_vector, strength
        )

        # Convert back to progression
        transferred_progression = self._vector_to_progression(transferred_vector)

        return transferred_progression

    def _progression_to_vector(self, progression):
        """Convert chord progression to vector representation."""
        # Generate MIDI and vectorize
        midi_file = self.chordmaster.generate_midi(progression)
        vector_data = self.chordmaster.vectorize_midi(midi_file)
        return vector_data['vector']

    def _style_to_vector(self, style):
        """Convert style description to vector."""
        # This would use a pre-trained style encoder
        # For demonstration, return random vector
        return torch.randn(128)

    def _apply_style_transfer(self, source_vector, style_vector, strength):
        """Apply style transfer using the ML model."""
        source_tensor = torch.tensor(source_vector, dtype=torch.float32)
        style_tensor = torch.tensor(style_vector, dtype=torch.float32)

        # Combine vectors based on strength
        combined = (1 - strength) * source_tensor + strength * style_tensor

        # Pass through model
        with torch.no_grad():
            transferred = self.model(combined.unsqueeze(0))

        return transferred.squeeze().numpy()

    def _vector_to_progression(self, vector):
        """Convert vector back to chord progression."""
        # This would use a pre-trained decoder
        # For demonstration, generate new progression
        return self.chordmaster.generate()

# Usage
style_transfer = MLStyleTransfer()

source_progression = ['C', 'F', 'G', 'Am']
target_style = 'jazz'

transferred = style_transfer.transfer_style(source_progression, target_style, 0.7)
print(f"Style-transferred progression: {transferred}")
```

This comprehensive integration examples tutorial demonstrates how to integrate ChordMaster with various music production tools, DAWs, APIs, and custom workflows. The examples range from simple MIDI export scripts to complex machine learning integration, providing a foundation for building sophisticated music production systems.