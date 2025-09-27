# Reference Collection Profile Report
## Executive Summary
- Total files analyzed: 3620
- Unique key/mode combinations: 11
- Tempo range: 120 - 120 BPM
- Unique time signatures: 1

## Keys and Modes Distribution
| Key/Mode | Count | Percentage |
|----------|-------|------------|
| Unknown Unknown | 1846 | 51.0% |
| C major | 1610 | 44.5% |
| B minor | 52 | 1.4% |
| F minor | 38 | 1.0% |
| B major | 32 | 0.9% |
| C minor | 16 | 0.4% |
| A minor | 8 | 0.2% |
| G minor | 6 | 0.2% |
| D minor | 5 | 0.1% |
| E minor | 5 | 0.1% |
| G major | 2 | 0.1% |

## Tempo Distribution
### BPM Histogram:
- 60-79 BPM: 0 files
- 80-99 BPM: 0 files
- 100-119 BPM: 0 files
- 120-139 BPM: 3620 files
- 140+ BPM: 0 files

### Tempo Statistics:
- Min: 120.0 BPM
- Max: 120.0 BPM
- Mean: 120.0 BPM
- Median: 120.0 BPM
- Std Dev: 0.0

## Time Signatures Distribution
- 4/4: 3620 files

## Length Distribution (in Measures)
- 1-4 measures: 2199 files
- 5-8 measures: 209 files
- 9-16 measures: 345 files
- 17-32 measures: 372 files
- 33+ measures: 495 files

## Instrument Program Distribution
Instrument program numbers are extracted from MIDI files but not detailed in this summary.

## Gaps and Recommendations
- Low representation: 16 files (0.4%)
- Low representation: 32 files (0.9%)
- Low representation: 38 files (1.0%)
- Low representation: 52 files (1.4%)
- Low representation: 6 files (0.2%)
- Low representation: 5 files (0.1%)
- Low representation: 8 files (0.2%)
- Low representation: 2 files (0.1%)
- Low representation: 5 files (0.1%)
- Tempo desert: no files in 60-79 BPM range
- Tempo desert: no files in 80-99 BPM range
- Tempo desert: no files in 100-119 BPM range
- Tempo desert: no files in 140+ BPM range
- Length outliers detected: 440 files with extreme length values

## Methodology and Limitations
- Key/Mode detection uses a pitch-class histogram with Krumhansl-Schmuckler-style correlation
- Confidence threshold of 1.15 ratio is used to determine if key detection is reliable
- Tempo detection uses the first tempo change in the MIDI file as primary tempo
- Length in measures is calculated using primary time signature for normalization
- File parsing is done with a custom MIDI parser to avoid external dependencies
- Style/genre inference is based on folder names and filename tokens
