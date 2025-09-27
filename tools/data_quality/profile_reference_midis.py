#!/usr/bin/env python3
"""
MIDI Reference Collection Profiler

This script analyzes the reference collection in reference_midis/ and generates
a comprehensive profile report with distributions and gap analysis.
"""

import os
import sys
import glob
import argparse
import json
import math
from pathlib import Path
from collections import defaultdict, Counter
from typing import Dict, List, Tuple, Optional, Any
import statistics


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


def extract_style_from_path(filepath: str) -> str:
    """Extract style/genre from file path (subdirectories and filename)."""
    path_parts = Path(filepath).parts
    # Look for style information in directory names or filename
    for part in path_parts:
        if part.lower() in ['jazz', 'classical', 'rock', 'pop', 'electronic', 'hiphop', 'country', 'blues']:
            return part.lower()
    
    # If no specific style found, return 'Unknown'
    return 'Unknown'


def analyze_key_from_pitch_histogram(notes_data: List[Tuple[int, float, float]]) -> Tuple[str, str, float]:
    """
    Analyze key and mode using pitch-class histogram with Krumhansl-Schmuckler-style correlation.
    
    Args:
        notes_data: List of (pitch, start_time, duration) tuples
        
    Returns:
        Tuple of (key, mode, confidence)
    """
    # Build pitch class histogram
    pitch_class_counts = [0.0] * 12  # Initialize with floats to avoid type errors
    for pitch, start_time, duration in notes_data:
        pitch_class = pitch % 12
        pitch_class_counts[pitch_class] += duration  # Weight by duration
    
    # Krumhansl-Schmuckler key profiles (simplified)
    # Major key profiles (C, D, E, F, G, A, B)
    major_profiles = [
        [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.8],  # C maj
        [2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29],  # D maj
        [2.29, 2.88, 6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66],  # E maj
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
        keys = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
        key = keys[best_key_idx]
        mode = 'major'
        confidence = safe_divide(max_major_corr, max_minor_corr) if max_minor_corr > 0 else float('inf')
    else:
        best_key_idx = minor_correlations.index(max_minor_corr)
        keys = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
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
                            tempo_bpm = 6000000.0 / int.from_bytes(meta_data[:3], byteorder='big')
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
        style = extract_style_from_path(filepath)
        
        return {
            'path': filepath,
            'filename': os.path.basename(filepath),
            'size_bytes': os.path.getsize(filepath),
            'tempo_primary': primary_tempo,
            'tempo_additional': additional_tempos,
            'time_signature_primary': primary_time_signature,
            'time_signature_additional': additional_time_signatures,
            'key': key,
            'mode': mode,
            'key_confidence': confidence,
            'length_measures': measures,
            'length_seconds': seconds,
            'num_tracks': num_tracks,
            'num_note_events': len(note_events),
            'program_numbers': list(program_changes),
            'style': style,
            'ppq': ppq
        }
    
    except Exception as e:
        print(f"Error parsing {filepath}: {str(e)}", file=sys.stderr)
        return None


def calculate_iqr_outliers(data: List[float]) -> List[float]:
    """Calculate outliers using IQR method."""
    if len(data) < 4:  # Need at least 4 points to calculate IQR
        return []
    
    sorted_data = sorted(data)
    n = len(sorted_data)
    
    q1_idx = n // 4
    q3_idx = 3 * n // 4
    q1 = sorted_data[q1_idx]
    q3 = sorted_data[q3_idx]
    
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    
    return [x for x in data if x < lower_bound or x > upper_bound]


def analyze_reference_collection(root_dir: str) -> Dict[str, Any]:
    """Analyze the entire reference collection."""
    print("Scanning reference collection...")
    midi_files = find_midi_files(root_dir)
    print(f"Found {len(midi_files)} MIDI files to analyze")
    
    # Initialize collections for aggregate data
    all_data = []
    key_mode_counts = Counter()
    tempo_values = []
    time_signature_counts = Counter()
    length_measures = []
    length_seconds = []
    instrument_counts = Counter()
    
    # Process each file
    for i, filepath in enumerate(midi_files):
        if i % 50 == 0:
            print(f"Processing file {i+1}/{len(midi_files)}: {os.path.basename(filepath)}")
        
        file_data = parse_midi_file(filepath)
        if file_data:
            all_data.append(file_data)
            
            # Update aggregate collections
            key_mode = f"{file_data['key']} {file_data['mode']}"
            key_mode_counts[key_mode] += 1
            
            tempo_values.append(file_data['tempo_primary'])
            time_signature_counts[file_data['time_signature_primary']] += 1
            length_measures.append(file_data['length_measures'])
            length_seconds.append(file_data['length_seconds'])
            
            for prog_num in file_data['program_numbers']:
                instrument_counts[prog_num] += 1
    
    print(f"Successfully analyzed {len(all_data)} files")
    
    # Prepare tempo histogram buckets
    tempo_buckets = {
        '60-79': 0,
        '80-99': 0,
        '100-119': 0,
        '120-139': 0,
        '140+': 0
    }
    
    for tempo in tempo_values:
        if tempo < 80:
            tempo_buckets['60-79'] += 1
        elif tempo < 100:
            tempo_buckets['80-99'] += 1
        elif tempo < 120:
            tempo_buckets['100-119'] += 1
        elif tempo < 140:
            tempo_buckets['120-139'] += 1
        else:
            tempo_buckets['140+'] += 1
    
    # Prepare length buckets
    length_buckets = {
        '1-4': 0,
        '5-8': 0,
        '9-16': 0,
        '17-32': 0,
        '33+': 0
    }
    
    for length in length_measures:
        if length <= 4:
            length_buckets['1-4'] += 1
        elif length <= 8:
            length_buckets['5-8'] += 1
        elif length <= 16:
            length_buckets['9-16'] += 1
        elif length <= 32:
            length_buckets['17-32'] += 1
        else:
            length_buckets['33+'] += 1
    
    # Calculate statistics
    tempo_stats = {}
    if tempo_values:
        tempo_stats = {
            'min': min(tempo_values),
            'max': max(tempo_values),
            'mean': statistics.mean(tempo_values),
            'median': statistics.median(tempo_values),
            'std': statistics.stdev(tempo_values) if len(tempo_values) > 1 else 0
        }
    
    length_seconds_stats = {}
    if length_seconds:
        length_seconds_stats = {
            'min': min(length_seconds),
            'max': max(length_seconds),
            'mean': statistics.mean(length_seconds),
            'median': statistics.median(length_seconds),
            'std': statistics.stdev(length_seconds) if len(length_seconds) > 1 else 0
        }
    
    # Gap analysis
    gaps = []
    
    # Key/mode gaps
    total_files = len(all_data)
    for key_mode, count in key_mode_counts.items():
        if count < 5 or safe_divide(count * 100, total_files) < 5:
            gaps.append({
                'type': 'key_mode',
                'key_mode': key_mode,
                'count': count,
                'percentage': safe_divide(count * 100, total_files),
                'details': f"Low representation: {count} files ({safe_divide(count * 100, total_files):.1f}%)"
            })
    
    # Time signature gaps
    if (4, 4) not in time_signature_counts or safe_divide(time_signature_counts.get((4, 4), 0) * 100, total_files) < 50:
        gaps.append({
            'type': 'time_signature',
            'time_signature': '4/4',
            'count': time_signature_counts.get((4, 4), 0),
            'percentage': safe_divide(time_signature_counts.get((4, 4), 0) * 100, total_files),
            'details': f"4/4 time signature underrepresented: {time_signature_counts.get((4, 4), 0)} files ({safe_divide(time_signature_counts.get((4, 4), 0) * 100, total_files):.1f}%)"
        })
    
    # Tempo gaps
    for bucket, count in tempo_buckets.items():
        if count == 0:
            gaps.append({
                'type': 'tempo_bucket',
                'bucket': bucket,
                'count': count,
                'details': f"Tempo desert: no files in {bucket} BPM range"
            })
    
    # Outlier analysis
    tempo_outliers = calculate_iqr_outliers(tempo_values)
    length_outliers = calculate_iqr_outliers(length_seconds)
    
    if tempo_outliers:
        gaps.append({
            'type': 'tempo_outliers',
            'count': len(tempo_outliers),
            'details': f"Tempo outliers detected: {len(tempo_outliers)} files with extreme tempo values"
        })
    
    if length_outliers:
        gaps.append({
            'type': 'length_outliers',
            'count': len(length_outliers),
            'details': f"Length outliers detected: {len(length_outliers)} files with extreme length values"
        })
    
    # Convert time signature tuples to strings for JSON serialization
    time_signature_counts_str = {f"{ts[0]}/{ts[1]}": count for ts, count in time_signature_counts.items()}
    
    # Prepare JSON-serializable result (exclude raw_data which contains complex objects)
    json_result = {
        'totals': {
            'file_count': len(all_data)
        },
        'distributions': {
            'keys_modes': dict(key_mode_counts),
            'tempos_bpm_histogram': tempo_buckets,
            'time_signatures': time_signature_counts_str,  # Use string keys for JSON
            'lengths_measures_buckets': length_buckets
        },
        'stats': {
            'tempos': tempo_stats,
            'lengths_seconds': length_seconds_stats
        },
        'gaps': gaps
    }
    
    return {
        'totals': {
            'file_count': len(all_data)
        },
        'distributions': {
            'keys_modes': dict(key_mode_counts),
            'tempos_bpm_histogram': tempo_buckets,
            'time_signatures': time_signature_counts_str,  # Use string keys for JSON
            'lengths_measures_buckets': length_buckets
        },
        'stats': {
            'tempos': tempo_stats,
            'lengths_seconds': length_seconds_stats
        },
        'gaps': gaps,
        'raw_data': all_data  # Note: raw_data will not be saved to JSON due to tuples in file paths
    }


def generate_markdown_report(analysis_data: Dict[str, Any]) -> str:
    """Generate a markdown report from the analysis data."""
    report = []
    report.append("# Reference Collection Profile Report\n")
    
    # Executive summary
    report.append("## Executive Summary\n")
    report.append(f"- Total files analyzed: {analysis_data['totals']['file_count']}\n")
    
    if analysis_data['distributions']['keys_modes']:
        unique_keys_modes = len(analysis_data['distributions']['keys_modes'])
        report.append(f"- Unique key/mode combinations: {unique_keys_modes}\n")
    
    if analysis_data['stats']['tempos']:
        tempo_stats = analysis_data['stats']['tempos']
        report.append(f"- Tempo range: {tempo_stats['min']:.0f} - {tempo_stats['max']:.0f} BPM\n")
    
    if analysis_data['distributions']['time_signatures']:
        unique_time_signatures = len(analysis_data['distributions']['time_signatures'])
        report.append(f"- Unique time signatures: {unique_time_signatures}\n")
    
    report.append("\n")
    
    # Keys/Modes section
    report.append("## Keys and Modes Distribution\n")
    if analysis_data['distributions']['keys_modes']:
        report.append("| Key/Mode | Count | Percentage |\n")
        report.append("|----------|-------|------------|\n")
        total_files = analysis_data['totals']['file_count']
        for key_mode, count in sorted(analysis_data['distributions']['keys_modes'].items(), key=lambda x: x[1], reverse=True):
            percentage = safe_divide(count * 100, total_files)
            report.append(f"| {key_mode} | {count} | {percentage:.1f}% |\n")
    else:
        report.append("No key/mode data available.\n")
    
    report.append("\n")
    
    # Tempos section
    report.append("## Tempo Distribution\n")
    if analysis_data['distributions']['tempos_bpm_histogram']:
        report.append("### BPM Histogram:\n")
        for bucket, count in analysis_data['distributions']['tempos_bpm_histogram'].items():
            report.append(f"- {bucket} BPM: {count} files\n")
        
        report.append("\n### Tempo Statistics:\n")
        if analysis_data['stats']['tempos']:
            tempo_stats = analysis_data['stats']['tempos']
            report.append(f"- Min: {tempo_stats['min']:.1f} BPM\n")
            report.append(f"- Max: {tempo_stats['max']:.1f} BPM\n")
            report.append(f"- Mean: {tempo_stats['mean']:.1f} BPM\n")
            report.append(f"- Median: {tempo_stats['median']:.1f} BPM\n")
            if 'std' in tempo_stats:
                report.append(f"- Std Dev: {tempo_stats['std']:.1f}\n")
    else:
        report.append("No tempo data available.\n")
    
    report.append("\n")
    
    # Time Signatures section
    report.append("## Time Signatures Distribution\n")
    if analysis_data['distributions']['time_signatures']:
        for time_sig, count in sorted(analysis_data['distributions']['time_signatures'].items(), key=lambda x: x[1], reverse=True):
            report.append(f"- {time_sig}: {count} files\n")  # Using string format for time signature
    else:
        report.append("No time signature data available.\n")
    
    report.append("\n")
    
    # Lengths section
    report.append("## Length Distribution (in Measures)\n")
    if analysis_data['distributions']['lengths_measures_buckets']:
        for bucket, count in analysis_data['distributions']['lengths_measures_buckets'].items():
            report.append(f"- {bucket} measures: {count} files\n")
    else:
        report.append("No length data available.\n")
    
    report.append("\n")
    
    # Instruments section (optional)
    report.append("## Instrument Program Distribution\n")
    # For this report, we'll note that we can extract program numbers but won't list them all
    report.append("Instrument program numbers are extracted from MIDI files but not detailed in this summary.\n")
    
    report.append("\n")
    
    # Gaps and Recommendations section
    report.append("## Gaps and Recommendations\n")
    if analysis_data['gaps']:
        for gap in analysis_data['gaps']:
            report.append(f"- {gap['details']}\n")
    else:
        report.append("No significant gaps detected in the reference collection.\n")
    
    report.append("\n")
    
    # Methodology section
    report.append("## Methodology and Limitations\n")
    report.append("- Key/Mode detection uses a pitch-class histogram with Krumhansl-Schmuckler-style correlation\n")
    report.append("- Confidence threshold of 1.15 ratio is used to determine if key detection is reliable\n")
    report.append("- Tempo detection uses the first tempo change in the MIDI file as primary tempo\n")
    report.append("- Length in measures is calculated using primary time signature for normalization\n")
    report.append("- File parsing is done with a custom MIDI parser to avoid external dependencies\n")
    report.append("- Style/genre inference is based on folder names and filename tokens\n")
    
    return "".join(report)


def main():
    parser = argparse.ArgumentParser(description="Profile MIDI reference collection")
    parser.add_argument("--root", default="reference_midis", help="Root directory containing MIDI files")
    parser.add_argument("--out-md", default="docs/quality/reference_collection_profile.md", 
                       help="Output markdown file path")
    parser.add_argument("--out-json", default="docs/quality/reference_collection_profile.json", 
                       help="Output JSON file path")
    
    args = parser.parse_args()
    
    print("Starting MIDI reference collection profiling...")
    
    # Perform analysis
    analysis_data = analyze_reference_collection(args.root)
    
    # Generate and save markdown report
    markdown_report = generate_markdown_report(analysis_data)
    os.makedirs(os.path.dirname(args.out_md), exist_ok=True)
    with open(args.out_md, 'w', encoding='utf-8') as f:
        f.write(markdown_report)
    print(f"Markdown report saved to {args.out_md}")
    
    # Save JSON data (using only JSON-serializable data)
    os.makedirs(os.path.dirname(args.out_json), exist_ok=True)
    json_serializable_data = {
        'totals': analysis_data['totals'],
        'distributions': analysis_data['distributions'],
        'stats': analysis_data['stats'],
        'gaps': analysis_data['gaps']
    }
    with open(args.out_json, 'w', encoding='utf-8') as f:
        json.dump(json_serializable_data, f, indent=2)
    print(f"JSON data saved to {args.out_json}")
    
    print("Analysis complete!")


if __name__ == "__main__":
    main()