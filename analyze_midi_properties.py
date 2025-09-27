#!/usr/bin/env python3
"""
MIDI File Properties Analysis Script

This script analyzes MIDI file properties to understand the technical characteristics 
of the reference tracks. It samples representative files from each major subdirectory 
and extracts technical MIDI properties: actual tempo, time signature, track count, 
instruments used, and compares filename metadata with actual MIDI data to identify 
discrepancies.
"""

import os
import sys
import glob
from pathlib import Path
from collections import defaultdict
import pretty_midi # Using pretty_midi for more detailed MIDI analysis
from typing import Dict, List, Tuple, Optional


def analyze_midi_file(filepath: str) -> Dict:
    """
    Analyze a single MIDI file and extract technical properties.
    
    Args:
        filepath: Path to the MIDI file
        
    Returns:
        Dictionary containing extracted properties
    """
    try:
        midi_data = pretty_midi.PrettyMIDI(filepath)
        
        # Extract tempo information
        tempo_changes = midi_data.get_tempo_changes()
        initial_tempo = tempo_changes[1][0] if len(tempo_changes[1]) > 0 else 120.0
        
        # Extract time signatures
        time_signatures = [(ts.numerator, ts.denominator) for ts in midi_data.time_signature_changes]
        time_signature = time_signatures[0] if time_signatures else (4, 4)
        
        # Extract track information
        track_count = len(midi_data.instruments)
        instruments_used = set()
        for instrument in midi_data.instruments:
            instruments_used.add(instrument.name or f"Program {instrument.program}")
        
        # Extract note and chord information
        total_notes = 0
        for instrument in midi_data.instruments:
            total_notes += len(instrument.notes)
        
        # Extract key information if available
        key_signatures = [ks.key_name for ks in midi_data.key_signature_changes]
        detected_key = key_signatures[0] if key_signatures else "Unknown"
        
        return {
            'path': filepath,
            'filename': os.path.basename(filepath),
            'size_bytes': os.path.getsize(filepath),
            'initial_tempo': initial_tempo,
            'time_signature': time_signature,
            'track_count': track_count,
            'instruments_used': list(instruments_used),
            'total_notes': total_notes,
            'detected_key': detected_key,
            'has_tempo_changes': len(tempo_changes[0]) > 1,
            'total_duration': midi_data.get_end_time()
        }
    except Exception as e:
        print(f"Error analyzing {filepath}: {str(e)}")
        return {
            'path': filepath,
            'filename': os.path.basename(filepath),
            'error': str(e)
        }


def extract_metadata_from_filename(filename: str) -> Dict:
    """
    Extract metadata from the filename based on common patterns.
    
    Args:
        filename: Name of the MIDI file
        
    Returns:
        Dictionary containing extracted metadata
    """
    import re
    
    # Patterns to extract metadata from filename
    metadata = {}
    
    # Extract tempo (BPM)
    bpm_match = re.search(r'(\d+)bpm|(\d+)BPM', filename, re.IGNORECASE)
    if bpm_match:
        metadata['bpm_from_filename'] = int(bpm_match.group(1) or bpm_match.group(2))
    
    # Extract key and mode
    key_mode_match = re.search(r'([A-G][#b]?)\s*(?:_|-|\.)([a-z]{3,4})', filename, re.IGNORECASE)
    if key_mode_match:
        key = key_mode_match.group(1).upper()
        mode = key_mode_match.group(2).lower()
        metadata['key_from_filename'] = key
        metadata['mode_from_filename'] = mode
    
    # Alternative pattern for key-mode extraction
    if 'key_from_filename' not in metadata:
        key_mode_match2 = re.search(r'([A-G][#b]?)([a-z]{3,4})', filename.replace(' ', '').replace('_', ''))
        if key_mode_match2:
            key = key_mode_match2.group(1).upper()
            mode = key_mode_match2.group(2).lower()
            # Check if mode is a valid musical mode
            valid_modes = ['maj', 'min', 'major', 'minor', 'm', 'm7', '7', 'sus', 'dim', 'aug', 
                          'dorian', 'phrygian', 'lydian', 'mixolydian', 'aeolian', 'locrian']
            if mode in [m.lower() for m in valid_modes] or any(m.startswith(mode) for m in valid_modes):
                metadata['key_from_filename'] = key
                metadata['mode_from_filename'] = mode
    
    return metadata


def sample_files_from_directory(directory: str, max_samples: int = 3) -> List[str]:
    """
    Sample representative files from a directory.
    
    Args:
        directory: Path to directory
        max_samples: Maximum number of files to sample
        
    Returns:
        List of sampled file paths
    """
    midi_files = glob.glob(os.path.join(directory, "*.mid")) + glob.glob(os.path.join(directory, "*.midi"))
    
    # Sort files to ensure consistent sampling
    midi_files.sort()
    
    # Take samples from different positions if we have enough files
    if len(midi_files) <= max_samples:
        return midi_files
    
    # Sample evenly spaced files
    step = len(midi_files) // max_samples
    sampled_files = [midi_files[i * step] for i in range(max_samples)]
    
    return sampled_files


def analyze_midi_properties() -> Dict:
    """
    Main function to analyze MIDI file properties across directories.
    
    Returns:
        Dictionary containing analysis results
    """
    # Define major subdirectories to analyze
    reference_dir = "reference_midis"
    subdirs = ["midi2", "midi3", "midi4", "midi5", "midi6", "midi8", "midi98", "midi99"]
    
    results = {
        'sample_selection_criteria': "10-15 representative files from major subdirectories",
        'total_samples_analyzed': 0,
        'directory_samples': {},
        'common_properties': {
            'tempos': [],
            'time_signatures': [],
            'track_counts': [],
            'instruments': set(),
            'keys': set()
        },
        'discrepancies': [],
        'technical_patterns': {}
    }
    
    total_analyzed = 0
    max_samples_per_dir = 2  # Adjust to get ~10-15 total samples across directories
    
    for subdir in subdirs:
        subdir_path = os.path.join(reference_dir, subdir)
        if os.path.exists(subdir_path):
            print(f"Analyzing directory: {subdir}")
            
            # Sample files from this directory
            sampled_files = sample_files_from_directory(subdir_path, max_samples_per_dir)
            results['directory_samples'][subdir] = {
                'sampled_files': [],
                'analysis_results': []
            }
            
            for file_path in sampled_files:
                if total_analyzed >= 15:  # Limit to 15 total samples
                    break
                    
                # Analyze the MIDI file
                analysis_result = analyze_midi_file(file_path)
                
                # Extract metadata from filename
                filename_metadata = extract_metadata_from_filename(os.path.basename(file_path))
                
                # Check for discrepancies between filename and actual data
                if 'error' not in analysis_result:
                    discrepancy = {}
                    
                    # Check tempo discrepancy
                    if 'bpm_from_filename' in filename_metadata and 'initial_tempo' in analysis_result:
                        if abs(filename_metadata['bpm_from_filename'] - analysis_result['initial_tempo']) > 5:
                            discrepancy['tempo'] = {
                                'filename': filename_metadata['bpm_from_filename'],
                                'actual': analysis_result['initial_tempo']
                            }
                    
                    # Check key discrepancy if both are available
                    if 'key_from_filename' in filename_metadata and analysis_result['detected_key'] != "Unknown":
                        # Simplify the detected key for comparison
                        detected_key_simple = analysis_result['detected_key'].split(':')[0].upper()
                        if filename_metadata['key_from_filename'] != detected_key_simple:
                            discrepancy['key'] = {
                                'filename': filename_metadata['key_from_filename'],
                                'actual': detected_key_simple
                            }
                    
                    if discrepancy:
                        results['discrepancies'].append({
                            'file': file_path,
                            'discrepancy': discrepancy,
                            'filename_metadata': filename_metadata,
                            'actual_data': analysis_result
                        })
                    
                    # Collect common properties
                    if 'initial_tempo' in analysis_result:
                        results['common_properties']['tempos'].append(analysis_result['initial_tempo'])
                    if 'time_signature' in analysis_result:
                        results['common_properties']['time_signatures'].append(analysis_result['time_signature'])
                    if 'track_count' in analysis_result:
                        results['common_properties']['track_counts'].append(analysis_result['track_count'])
                    if 'instruments_used' in analysis_result:
                        results['common_properties']['instruments'].update(analysis_result['instruments_used'])
                    if 'detected_key' in analysis_result and analysis_result['detected_key'] != "Unknown":
                        results['common_properties']['keys'].add(analysis_result['detected_key'])
                
                # Store results
                results['directory_samples'][subdir]['sampled_files'].append(file_path)
                results['directory_samples'][subdir]['analysis_results'].append({
                    'file': file_path,
                    'analysis': analysis_result,
                    'filename_metadata': filename_metadata
                })
                
                total_analyzed += 1
                print(f" Analyzed: {os.path.basename(file_path)}")
    
    results['total_samples_analyzed'] = total_analyzed
    
    # Calculate technical patterns
    if results['common_properties']['tempos']:
        results['technical_patterns']['avg_tempo'] = sum(results['common_properties']['tempos']) / len(results['common_properties']['tempos'])
        results['technical_patterns']['tempo_range'] = (min(results['common_properties']['tempos']), max(results['common_properties']['tempos']))
    
    if results['common_properties']['track_counts']:
        results['technical_patterns']['avg_track_count'] = sum(results['common_properties']['track_counts']) / len(results['common_properties']['track_counts'])
        results['technical_patterns']['track_count_range'] = (min(results['common_properties']['track_counts']), max(results['common_properties']['track_counts']))
    
    # Common time signatures
    if results['common_properties']['time_signatures']:
        time_sig_counts = {}
        for ts in results['common_properties']['time_signatures']:
            time_sig_counts[ts] = time_sig_counts.get(ts, 0) + 1
        results['technical_patterns']['common_time_signatures'] = time_sig_counts
    
    # Common instruments
    results['technical_patterns']['common_instruments'] = list(results['common_properties']['instruments'])[:10]  # Top 10
    
    # Common keys
    results['technical_patterns']['common_keys'] = list(results['common_properties']['keys'])[:10] # Top 10
    
    return results


def print_analysis_summary(results: Dict):
    """
    Print a formatted summary of the analysis results.
    
    Args:
        results: Dictionary containing analysis results
    """
    print("\n" + "="*80)
    print("MIDI FILE PROPERTIES ANALYSIS SUMMARY")
    print("="*80)
    
    print(f"\nSample Size: {results['total_samples_analyzed']} files")
    print(f"Selection Criteria: {results['sample_selection_criteria']}")
    
    print(f"\nCommon MIDI Properties:")
    if 'avg_tempo' in results['technical_patterns']:
        print(f" - Average Tempo: {results['technical_patterns']['avg_tempo']:.1f} BPM")
        print(f"  - Tempo Range: {results['technical_patterns']['tempo_range'][0]:.0f} - {results['technical_patterns']['tempo_range'][1]:.0f} BPM")
    print(f"  - Common Time Signatures: {results['technical_patterns'].get('common_time_signatures', {})}")
    if 'avg_track_count' in results['technical_patterns']:
        print(f"  - Average Track Count: {results['technical_patterns']['avg_track_count']:.1f}")
        print(f"  - Track Count Range: {results['technical_patterns']['track_count_range'][0]} - {results['technical_patterns']['track_count_range'][1]}")
    print(f"  - Common Instruments: {results['technical_patterns'].get('common_instruments', [])[:5]}")  # First 5
    print(f"  - Common Keys: {results['technical_patterns'].get('common_keys', [])}")
    
    print(f"\nDiscrepancies Found: {len(results['discrepancies'])}")
    for i, discrepancy in enumerate(results['discrepancies'], 1):
        print(f"  {i}. File: {os.path.basename(discrepancy['file'])}")
        for prop, values in discrepancy['discrepancy'].items():
            print(f"     {prop.title()}: Filename={values['filename']}, Actual={values['actual']}")
    
    print(f"\nTechnical Patterns:")
    print(f"  - Most common time signature: {max(results['technical_patterns'].get('common_time_signatures', {}).items(), key=lambda x: x[1]) if results['technical_patterns'].get('common_time_signatures') else 'N/A'}")
    print(f"  - Most common instruments: {results['technical_patterns'].get('common_instruments', [])[:3]}")  # Top 3
    
    print("\nDirectory Breakdown:")
    for subdir, data in results['directory_samples'].items():
        if data['sampled_files']:
            print(f"  - {subdir}: {len(data['sampled_files'])} files analyzed")


if __name__ == "__main__":
    # Check if pretty_midi is available
    try:
        import pretty_midi
    except ImportError:
        print("Error: pretty_midi library is required. Install with: pip install pretty-midi")
        sys.exit(1)
    
    print("Starting MIDI File Properties Analysis...")
    print("This will analyze a representative sample of MIDI files from major subdirectories.")
    
    # Run the analysis
    analysis_results = analyze_midi_properties()
    
    # Print the summary
    print_analysis_summary(analysis_results)
    
    print(f"\nAnalysis complete! Analyzed {analysis_results['total_samples_analyzed']} files.")