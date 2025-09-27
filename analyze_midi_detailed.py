#!/usr/bin/env python3
"""
Detailed MIDI Analysis Script

This script performs a more detailed analysis of MIDI file properties focusing on
chord progression complexity and structure, and compares filename metadata with
actual MIDI data to identify discrepancies.
"""

import os
import glob
from pathlib import Path
import pretty_midi
import re
from collections import Counter

def extract_metadata_from_filename(filename: str) -> dict:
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

def analyze_chord_progression_complexity(midi_data):
    '''Analyze chord progression complexity and structure.'''
    try:
        # Get notes from all instruments
        all_notes = []
        for instrument in midi_data.instruments:
            for note in instrument.notes:
                all_notes.append(note)
        
        # Sort notes by start time
        all_notes.sort(key=lambda n: n.start)
        
        # Group notes by time windows to identify chords
        chord_groups = []
        if all_notes:
            window_size = 0.5  # 0.5 second windows to group notes into chords
            current_window_start = all_notes[0].start
            current_chord = [all_notes[0]]
            
            for note in all_notes[1:]:
                if note.start <= current_window_start + window_size:
                    current_chord.append(note)
                else:
                    if len(current_chord) > 1:  # Only consider it a chord if multiple notes
                        chord_groups.append(current_chord)
                    current_window_start = note.start
                    current_chord = [note]
            
            if len(current_chord) > 1:
                chord_groups.append(current_chord)
        
        # Calculate complexity metrics
        chord_count = len(chord_groups)
        note_density = len(all_notes) / midi_data.get_end_time() if midi_data.get_end_time() > 0 else 0
        
        return {
            'chord_count': chord_count,
            'note_density': note_density,
            'total_duration': midi_data.get_end_time(),
            'complexity_score': chord_count * note_density  # A simple complexity metric
        }
    except Exception as e:
        return {
            'chord_count': 0,
            'note_density': 0,
            'total_duration': 0,
            'complexity_score': 0,
            'error': str(e)
        }

def main():
    # Analyze a few more files to get better insights
    reference_dir = 'reference_midis'
    subdirs = ['midi2', 'midi3', 'midi4', 'midi5', 'midi6', 'midi8', 'midi98', 'midi99']

    print('Detailed MIDI Analysis Results')
    print('=' * 50)

    all_tempos = []
    all_time_signatures = []
    all_track_counts = []
    all_instruments = set()
    all_discrepancies = []
    all_complexities = []

    for subdir in subdirs:
        subdir_path = os.path.join(reference_dir, subdir)
        if os.path.exists(subdir_path):
            # Sample a few files from each directory
            midi_files = glob.glob(os.path.join(subdir_path, '*.mid')) + glob.glob(os.path.join(subdir_path, '*.midi'))
            sample_size = min(2, len(midi_files))  # Sample up to 2 files per directory
            sampled_files = midi_files[:sample_size] if sample_size > 0 else []
            
            for file_path in sampled_files:
                try:
                    midi_data = pretty_midi.PrettyMIDI(file_path)
                    
                    # Extract metadata from filename
                    filename_metadata = extract_metadata_from_filename(os.path.basename(file_path))
                    
                    # Extract MIDI properties
                    tempo_changes = midi_data.get_tempo_changes()
                    initial_tempo = tempo_changes[1][0] if len(tempo_changes[1]) > 0 else 120.0
                    time_signatures = [(ts.numerator, ts.denominator) for ts in midi_data.time_signature_changes]
                    time_signature = time_signatures[0] if time_signatures else (4, 4)
                    track_count = len(midi_data.instruments)
                    
                    instruments_used = set()
                    for instrument in midi_data.instruments:
                        instruments_used.add(instrument.name or f'Program {instrument.program}')
                    
                    # Analyze chord progression complexity
                    complexity = analyze_chord_progression_complexity(midi_data)
                    
                    # Check for discrepancies
                    discrepancy = {}
                    if 'bpm_from_filename' in filename_metadata:
                        if abs(filename_metadata['bpm_from_filename'] - initial_tempo) > 5:
                            discrepancy['tempo'] = {
                                'filename': filename_metadata['bpm_from_filename'],
                                'actual': initial_tempo
                            }
                    
                    if discrepancy:
                        all_discrepancies.append({
                            'file': file_path,
                            'discrepancy': discrepancy
                        })
                    
                    # Collect data
                    all_tempos.append(initial_tempo)
                    all_time_signatures.append(time_signature)
                    all_track_counts.append(track_count)
                    all_instruments.update(instruments_used)
                    all_complexities.append(complexity)
                    
                except Exception as e:
                    print(f'Error analyzing {file_path}: {str(e)}')

    # Print summary
    print(f'Total files analyzed: {len(all_tempos)}')
    if all_tempos:
        print(f'Average tempo: {sum(all_tempos)/len(all_tempos):.1f} BPM')
        print(f'Tempo range: {min(all_tempos):.0f} - {max(all_tempos):.0f} BPM')
    
    if all_time_signatures:
        # Find the most common time signature
        time_sig_counts = Counter(all_time_signatures)
        most_common_time_sig = time_sig_counts.most_common(1)[0][0]
        print(f'Most common time signature: {most_common_time_sig}')
    
    if all_track_counts:
        print(f'Average track count: {sum(all_track_counts)/len(all_track_counts):.1f}')
    
    print(f'Total unique instruments: {len(all_instruments)}')
    print(f'Discrepancies found: {len(all_discrepancies)}')

    # Print some instrument examples
    print(f'Example instruments: {list(all_instruments)[:10]}')

    # Print complexity metrics
    if all_complexities:
        avg_chord_count = sum(c['chord_count'] for c in all_complexities) / len(all_complexities)
        avg_note_density = sum(c['note_density'] for c in all_complexities) / len(all_complexities)
        avg_complexity_score = sum(c['complexity_score'] for c in all_complexities) / len(all_complexities)
        print(f'Average chord count per file: {avg_chord_count:.1f}')
        print(f'Average note density: {avg_note_density:.2f} notes/second')
        print(f'Average complexity score: {avg_complexity_score:.2f}')
    
    # Show some discrepancies if found
    if all_discrepancies:
        print('\nDiscrepancies found:')
        for disc in all_discrepancies[:5]:  # Show first 5
            print(f'  {os.path.basename(disc["file"])}: {disc["discrepancy"]}')

if __name__ == "__main__":
    main()