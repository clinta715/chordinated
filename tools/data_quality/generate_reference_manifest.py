#!/usr/bin/env python3
"""
Reference Collection Manifest Generator

This script generates a manifest file for the reference collection with normalized metadata
and quality tags, exporting to both JSON and CSV formats aligned with the schema in
docs/quality/reference_manifest.md
"""

import os
import sys
import glob
import argparse
import json
import csv
import hashlib
import math
from pathlib import Path
from collections import defaultdict, Counter
from typing import Dict, List, Tuple, Optional, Any
import statistics
import time
from datetime import datetime


def safe_divide(numerator: float, denominator: float) -> float:
    """Safely divide two numbers, returning 0 if denominator is 0."""
    if denominator == 0:
        return 0.0
    return numerator / denominator


def find_midi_files(root_dir: str) -> List[str]:
    """Recursively find all .mid and .midi files in the reference directory."""
    midi_files = []
    for ext in ['*.mid', '*.midi']:
        midi_files.extend(glob.glob(os.path.join(root_dir, '**', ext), recursive=True))
    return sorted(midi_files)


def extract_style_from_path(filepath: str) -> Tuple[str, str]:
    """Extract style/genre from file path (subdirectories and filename)."""
    path_parts = Path(filepath).parts
    # Look for style information in directory names
    for part in path_parts:
        if part.lower() in ['jazz', 'classical', 'rock', 'pop', 'electronic', 'hiphop', 'country', 'blues', 'latin', 'trap']:
            return part.lower(), "folder"
    
    # Look in filename for style-related terms
    filename = Path(filepath).stem.lower()
    style_indicators = ['jazz', 'classical', 'rock', 'pop', 'electronic', 'hiphop', 'country', 'blues', 'latin', 'trap', 'loop', 'riff']
    for indicator in style_indicators:
        if indicator in filename:
            return indicator, "filename"
    
    # If no specific style found, return 'Unknown'
    return 'Unknown', 'Unknown'


def analyze_key_from_pitch_histogram(notes_data: List[Tuple[int, float, float]]) -> Tuple[str, str, float]:
    """
    Analyze key and mode using pitch-class histogram with Krumhansl-Schmuckler-style correlation.
    
    Args:
        notes_data: List of (pitch, start_time, duration) tuples
        
    Returns:
        Tuple of (key, mode, confidence)
    """
    # Build pitch class histogram
    pitch_class_counts = [0.0] * 12 # Initialize with floats to avoid type errors
    for pitch, start_time, duration in notes_data:
        pitch_class = pitch % 12
        pitch_class_counts[pitch_class] += duration  # Weight by duration
    
    # Krumhansl-Schmuckler key profiles (simplified)
    # Major key profiles (C, D, E, F, G, A, B)
    major_profiles = [
        [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.6, 2.29, 2.8],  # C maj
        [2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29],  # D maj
        [2.29, 2.8, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66],  # E maj
        [3.66, 2.29, 2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39],  # F maj
        [2.39, 3.66, 2.29, 2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19],  # G maj
        [5.19, 2.39, 3.66, 2.29, 2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52],  # A maj
        [4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88, 6.35, 2.23, 3.48, 2.33, 4.38],  # B maj
    ]
    
    # Minor key profiles (C, D, E, F, G, A, B)
    minor_profiles = [
        [6.3, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17],  # C min
        [3.17, 6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34],  # D min
        [3.34, 3.17, 6.3, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69],  # E min
        [2.69, 3.34, 3.17, 6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98],  # F min
        [3.98, 2.69, 3.34, 3.17, 6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75],  # G min
        [4.75, 3.98, 2.69, 3.34, 3.17, 6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54],  # A min
        [2.54, 4.75, 3.98, 2.69, 3.34, 3.17, 6.33, 2.68, 3.52, 5.38, 2.60, 3.53],  # B min
    ]
    
    # Calculate correlations with each major and minor key
    major_correlations = []
    minor_correlations = []
    
    for profile in major_profiles:
        correlation = sum(pc_count * profile_val for pc_count, profile_val in zip(pitch_class_counts, profile))
        major_correlations.append(correlation)
    
    for profile in minor_profiles:
        correlation = sum(pc_count * profile_val for pc_count, profile_val in zip(pitch_class_counts, profile))
        minor_correlations.append(correlation)
    
    # Find the best matching major and minor keys
    max_major_corr = max(major_correlations)
    max_minor_corr = max(minor_correlations)
    
    if max_major_corr >= max_minor_corr:
        best_key_idx = major_correlations.index(max_major_corr)
        keys = ['C', 'C#', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        key = keys[best_key_idx]
        mode = 'major'
        confidence = safe_divide(max_major_corr, max_minor_corr) if max_minor_corr > 0 else float('inf')
    else:
        best_key_idx = minor_correlations.index(max_minor_corr)
        keys = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        key = keys[best_key_idx]
        mode = 'minor'
        confidence = safe_divide(max_minor_corr, max_major_corr) if max_major_corr > 0 else float('inf')
    
    # If confidence is too low, mark as Unknown
    if confidence < 1.15:
        return 'Unknown', 'Unknown', 0.0
    
    return key, mode, confidence


def parse_midi_file(filepath: str) -> Optional[Dict]:
    """
    Parse a MIDI file and extract relevant properties.
    This is a simplified parser that doesn't require external libraries.
    """
    try:
        with open(filepath, 'rb') as f:
            data = f.read()
        
        # Check for valid MIDI header
        if not data.startswith(b'MThd'):
            return None
        
        # Parse header
        header_size = int.from_bytes(data[4:8], byteorder='big')
        if header_size < 6:
            return None
        
        format_type = int.from_bytes(data[8:10], byteorder='big')
        num_tracks = int.from_bytes(data[10:12], byteorder='big')
        division = int.from_bytes(data[12:14], byteorder='big')
        
        # Check if division is in ticks per beat (positive) or SMPTE (negative)
        if division & 0x8000:  # Negative means SMPTE, positive means ticks per beat
            ppq = division & 0x7FFF  # Ticks per beat
        else:
            ppq = 480  # Default PPQ if division is in SMPTE format
        
        # Extract tempo and time signature changes from track events
        offset = 14  # Start after header
        tempo_changes = []
        time_signature_changes = []
        note_events = []
        program_changes = set()
        
        for track_idx in range(num_tracks):
            if offset >= len(data):
                break
                
            # Find track header
            if offset + 8 > len(data) or data[offset:offset+4] != b'MTrk':
                break
                
            track_size = int.from_bytes(data[offset+4:offset+8], byteorder='big')
            track_end = offset + 8 + track_size
            
            # Process track events
            pos = offset + 8
            current_time = 0
            running_status = 0
            
            while pos < track_end and pos < len(data):
                # Read delta time
                delta_time = 0
                while pos < len(data):
                    byte = data[pos]
                    pos += 1
                    delta_time = (delta_time << 7) | (byte & 0x7F)
                    if not (byte & 0x80):
                        break
                
                current_time += delta_time
                
                # Read event
                if pos >= len(data):
                    break
                    
                status = data[pos]
                if status & 0x80:  # Status byte (not running status)
                    running_status = status
                    pos += 1
                else:
                    # Running status - use previous status
                    status = running_status
                
                event_type = status & 0xF0
                channel = status & 0x0F
                
                # Process different event types
                if event_type == 0xFF:  # Meta event
                    if pos >= len(data):
                        break
                    meta_type = data[pos]
                    pos += 1
                    
                    # Read length
                    length = 0
                    while pos < len(data):
                        byte = data[pos]
                        pos += 1
                        length = (length << 7) | (byte & 0x7F)
                        if not (byte & 0x80):
                            break
                    
                    if pos + length > len(data):
                        break
                    
                    meta_data = data[pos:pos+length]
                    pos += length
                    
                    if meta_type == 0x51: # Tempo change
                        if len(meta_data) >= 3:
                            tempo_bpm = 600000.0 / int.from_bytes(meta_data[:3], byteorder='big')
                            tempo_changes.append((current_time, tempo_bpm))
                    elif meta_type == 0x58:  # Time signature
                        if len(meta_data) >= 2:
                            numerator = meta_data[0]
                            denominator = 2 ** meta_data[1]  # Denominator is stored as power of 2
                            time_signature_changes.append((current_time, (numerator, denominator)))
                    elif meta_type == 0x59:  # Key signature
                        # Key signature data: first byte is key (-7 to +7 flats/sharps), second is mode (0=major, 1=minor)
                        if len(meta_data) >= 2:
                            key_signature = meta_data[0]
                            mode_signature = meta_data[1]
                
                elif event_type == 0x90: # Note on
                    if pos + 2 > len(data):
                        break
                    note = data[pos]
                    velocity = data[pos+1]
                    pos += 2
                    if velocity > 0:  # Only count actual note-ons, note-offs
                        note_events.append((note, current_time, channel))
                
                elif event_type == 0xC0:  # Program change
                    if pos >= len(data):
                        break
                    program = data[pos]
                    program_changes.add(program)
                    pos += 1
                
                elif event_type in [0x80, 0xA0, 0xB0, 0xE0]:  # Other channel events
                    if pos + 1 >= len(data):
                        break
                    # Skip 2-byte data events
                    if event_type in [0xA0, 0xB0, 0xE0]:
                        pos += 2
                    else:  # 0x80 (note off) - also 2 bytes
                        pos += 1
                
                elif event_type == 0xF0:  # System exclusive
                    # Skip variable length data
                    length = 0
                    while pos < len(data):
                        byte = data[pos]
                        pos += 1
                        length = (length << 7) | (byte & 0x7F)
                        if not (byte & 0x80):
                            break
                    pos += length
            
            offset = track_end
        
        # Calculate total duration in ticks
        total_ticks = max([event[1] for event in note_events], default=0)
        
        # Determine primary tempo and time signature
        primary_tempo = tempo_changes[0][1] if tempo_changes else 120.0
        additional_tempos = [tc[1] for tc in tempo_changes[1:]] if len(tempo_changes) > 1 else []
        
        primary_time_signature = time_signature_changes[0][1] if time_signature_changes else (4, 4)
        additional_time_signatures = [tsc[1] for tsc in time_signature_changes[1:]] if len(time_signature_changes) > 1 else []
        
        # Calculate length in measures and seconds
        if ppq > 0 and primary_time_signature[1] > 0:
            measures = safe_divide(total_ticks, (ppq * primary_time_signature[0]))
            seconds = safe_divide(total_ticks, (ppq * safe_divide(60, primary_tempo)))
        else:
            measures = 0
            seconds = 0
        
        # Extract pitch data for key detection (simplified)
        pitch_data = [(event[0], event[1], 0.5) for event in note_events]  # Using 0.5 as default duration
        
        # Detect key and mode
        key, mode, confidence = analyze_key_from_pitch_histogram(pitch_data)
        
        # Extract style from path
        style, style_inferred_from = extract_style_from_path(filepath)
        
        # Extract tags from filename
        filename = Path(filepath).stem.lower()
        tags = []
        if 'loop' in filename:
            tags.append('loop')
        if 'riff' in filename:
            tags.append('riff')
        if 'chord' in filename:
            tags.append('chord')
        if 'progression' in filename:
            tags.append('progression')
        
        return {
            'file_path': filepath,
            'file_hash': hashlib.sha256(data).hexdigest(),
            'ppq': ppq,
            'track_count': num_tracks,
            'note_on_count': len([event for event in note_events if event[2] > 0]),
            'key': key,
            'mode': mode,
            'key_confidence': confidence,
            'tempo_bpm_primary': primary_tempo,
            'tempo_bpm_additional': additional_tempos,
            'time_signature_primary': {
                'numerator': primary_time_signature[0],
                'denominator': primary_time_signature[1]
            },
            'time_signature_additional': [{'numerator': ts[0], 'denominator': ts[1]} for ts in additional_time_signatures],
            'length_measures': measures,
            'length_seconds': seconds,
            'instrument_programs': list(program_changes),
            'style': style,
            'style_inferred_from': style_inferred_from,
            'dataset_tier': 'tier0',
            'source': 'reference',
            'quality_tag': 'Unknown',  # Will be assigned later
            'creation_date': datetime.fromtimestamp(os.path.getmtime(filepath)).isoformat() + 'Z',
            'generator_version': 'generate_reference_manifest.py v1.0',
            'benchmark_scores': None,  # Will be set to null in JSON
            'tags': tags,
            'remarks': '',
            'filename': os.path.basename(filepath)
        }
    
    except Exception as e:
        print(f"Error parsing {filepath}: {str(e)}", file=sys.stderr)
        return None


def assign_quality_tag(file_data: Dict, gold_threshold: float, silver_threshold: float) -> str:
    """Assign quality tag based on rules from the policy."""
    # Check for valid tempo and time signature
    has_valid_tempo = file_data['tempo_bpm_primary'] is not None and 20 <= file_data['tempo_bpm_primary'] <= 300
    has_valid_time_signature = file_data['time_signature_primary']['denominator'] in [1, 2, 4, 8, 16, 32]
    
    if not has_valid_tempo or not has_valid_time_signature:
        return 'bronze'
    
    # Check key confidence and length
    has_good_key_confidence = file_data['key_confidence'] >= gold_threshold
    has_good_length = file_data['length_measures'] >= 4
    
    if has_good_key_confidence and has_good_length:
        return 'gold'
    elif file_data['key_confidence'] >= silver_threshold or file_data['length_measures'] < 4:
        return 'silver'
    else:
        return 'bronze'


def validate_manifest_entry(entry: Dict) -> List[str]:
    """Validate a manifest entry against schema requirements."""
    errors = []
    
    # Check required fields exist
    required_fields = [
        'file_path', 'file_hash', 'ppq', 'track_count', 'note_on_count',
        'key', 'mode', 'key_confidence', 'tempo_bpm_primary',
        'time_signature_primary', 'length_measures', 'length_seconds',
        'instrument_programs', 'dataset_tier', 'quality_tag',
        'creation_date', 'tags'
    ]
    
    for field in required_fields:
        if field not in entry:
            errors.append(f"Missing required field: {field}")
    
    # Validate key enumeration
    valid_keys = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B", "Unknown"]
    if entry.get('key') not in valid_keys:
        errors.append(f"Invalid key value: {entry.get('key')}")
    
    # Validate mode enumeration
    valid_modes = [
        "major", "minor", "lydian", "dorian", "phrygian", "mixolydian",
        "locrian", "harmonic_minor", "melodic_minor", "Unknown"
    ]
    if entry.get('mode') not in valid_modes:
        errors.append(f"Invalid mode value: {entry.get('mode')}")
    
    # Validate tempo range
    tempo_primary = entry.get('tempo_bpm_primary')
    if tempo_primary is not None and (tempo_primary < 20.0 or tempo_primary > 300.0):
        errors.append(f"Tempo out of range: {tempo_primary}")
    
    # Validate time signature
    time_sig_primary = entry.get('time_signature_primary')
    if time_sig_primary:
        if not isinstance(time_sig_primary, dict):
            errors.append("time_signature_primary must be an object")
        else:
            if 'numerator' not in time_sig_primary or 'denominator' not in time_sig_primary:
                errors.append("time_signature_primary must have numerator and denominator")
            else:
                if not (1 <= time_sig_primary['numerator'] <= 32):
                    errors.append(f"Time signature numerator out of range: {time_sig_primary['numerator']}")
                if time_sig_primary['denominator'] not in [1, 2, 4, 8, 16, 32]:
                    errors.append(f"Invalid time signature denominator: {time_sig_primary['denominator']}")
    
    # Validate non-negative lengths
    if entry.get('length_measures', 0) < 0:
        errors.append(f"Negative length_measures: {entry.get('length_measures')}")
    if entry.get('length_seconds', 0) < 0:
        errors.append(f"Negative length_seconds: {entry.get('length_seconds')}")
    
    # Validate instrument programs
    for prog in entry.get('instrument_programs', []):
        if not (0 <= prog <= 127):
            errors.append(f"Invalid instrument program: {prog}")
    
    # Validate key confidence range
    if entry.get('key_confidence', 0) < 0.0 or entry.get('key_confidence', 0) > 1.0:
        errors.append(f"Key confidence out of range: {entry.get('key_confidence')}")
    
    # Validate dataset tier
    valid_tiers = ["tier0", "tier1", "tier2"]
    if entry.get('dataset_tier') not in valid_tiers:
        errors.append(f"Invalid dataset tier: {entry.get('dataset_tier')}")
    
    # Validate quality tag
    valid_quality_tags = ["gold", "silver", "bronze", "Unknown"]
    if entry.get('quality_tag') not in valid_quality_tags:
        errors.append(f"Invalid quality tag: {entry.get('quality_tag')}")
    
    return errors


def generate_reference_manifest(root_dir: str, out_json: str, out_csv: str, notes: str, 
                               tier: str, source: str, gold_threshold: float, silver_threshold: float) -> Dict:
    """Generate the reference collection manifest."""
    print("Scanning reference collection...")
    midi_files = find_midi_files(root_dir)
    print(f"Found {len(midi_files)} MIDI files to analyze")
    
    # Initialize manifest structure
    manifest = {
        "manifest_version": "1.0.0",
        "created_at": datetime.utcnow().isoformat() + 'Z',
        "generator": {
            "name": "generate_reference_manifest",
            "version": "1.0.0"
        },
        "dataset_tier": tier,
        "source": source,
        "notes": notes,
        "files": []
    }
    
    # Process each file
    processed_count = 0
    quality_counts = Counter()
    
    for i, filepath in enumerate(midi_files):
        if i % 50 == 0:
            print(f"Processing file {i+1}/{len(midi_files)}: {os.path.basename(filepath)}")
        
        file_data = parse_midi_file(filepath)
        if file_data:
            # Assign quality tag
            file_data['quality_tag'] = assign_quality_tag(file_data, gold_threshold, silver_threshold)
            quality_counts[file_data['quality_tag']] += 1
            
            # Validate the entry
            validation_errors = validate_manifest_entry(file_data)
            if validation_errors:
                file_data['remarks'] = file_data['remarks'] + '; '.join(validation_errors) + ' - downgraded to bronze'
                file_data['quality_tag'] = 'bronze'
                quality_counts['bronze'] += 1  # Increment bronze count for validation issues
            
            # Remove filename field which is not in the schema
            if 'filename' in file_data:
                del file_data['filename']
            
            manifest['files'].append(file_data)
            processed_count += 1
    
    print(f"Successfully processed {processed_count} files")
    print(f"Quality distribution: {dict(quality_counts)}")
    
    # Create output directories if they don't exist
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    
    # Write JSON manifest
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
    print(f"JSON manifest saved to {out_json}")
    
    # Write CSV manifest
    if manifest['files']:
        with open(out_csv, 'w', newline='', encoding='utf-8') as f:
            fieldnames = [
                'file_path', 'file_hash', 'ppq', 'track_count', 'note_on_count',
                'key', 'mode', 'key_confidence', 'tempo_bpm_primary',
                'time_signature_primary', 'length_measures', 'length_seconds',
                'style', 'dataset_tier', 'quality_tag', 'creation_date'
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for file_entry in manifest['files']:
                # Format time_signature_primary as a string for CSV
                ts_primary = file_entry['time_signature_primary']
                ts_primary_str = f"{ts_primary['numerator']}/{ts_primary['denominator']}"
                
                # Create a row with the necessary fields
                row = {
                    'file_path': file_entry['file_path'],
                    'file_hash': file_entry['file_hash'],
                    'ppq': file_entry['ppq'],
                    'track_count': file_entry['track_count'],
                    'note_on_count': file_entry['note_on_count'],
                    'key': file_entry['key'],
                    'mode': file_entry['mode'],
                    'key_confidence': file_entry['key_confidence'],
                    'tempo_bpm_primary': file_entry['tempo_bpm_primary'],
                    'time_signature_primary': ts_primary_str,
                    'length_measures': file_entry['length_measures'],
                    'length_seconds': file_entry['length_seconds'],
                    'style': file_entry['style'],
                    'dataset_tier': file_entry['dataset_tier'],
                    'quality_tag': file_entry['quality_tag'],
                    'creation_date': file_entry['creation_date']
                }
                writer.writerow(row)
    
    print(f"CSV manifest saved to {out_csv}")
    
    return manifest


def main():
    parser = argparse.ArgumentParser(description="Generate reference collection manifest")
    parser.add_argument("--root", default="reference_midis", help="Root directory containing MIDI files")
    parser.add_argument("--out-json", default="docs/quality/reference_manifest.json", 
                       help="Output JSON file path")
    parser.add_argument("--out-csv", default="docs/quality/reference_manifest.csv", 
                       help="Output CSV file path")
    parser.add_argument("--notes", default="", help="Optional notes about this manifest")
    parser.add_argument("--tier", default="tier0", help="Dataset tier (default: tier0)")
    parser.add_argument("--source", default="reference", help="Source classification (default: reference)")
    parser.add_argument("--quality-threshold-gold", type=float, default=0.6, 
                       help="Gold quality threshold for key confidence (default: 0.6)")
    parser.add_argument("--quality-threshold-silver", type=float, default=0.3, 
                       help="Silver quality threshold for key confidence (default: 0.3)")
    
    args = parser.parse_args()
    
    print("Starting reference collection manifest generation...")
    
    # Generate the manifest
    manifest = generate_reference_manifest(
        args.root, 
        args.out_json, 
        args.out_csv, 
        args.notes, 
        args.tier, 
        args.source,
        args.quality_threshold_gold,
        args.quality_threshold_silver
    )
    
    print("Manifest generation complete!")
    
    # Print summary
    print(f"\nSummary:")
    print(f"- Total files processed: {len(manifest['files'])}")
    quality_counts = Counter(f['quality_tag'] for f in manifest['files'])
    print(f"- Quality distribution: {dict(quality_counts)}")


if __name__ == "__main__":
    main()