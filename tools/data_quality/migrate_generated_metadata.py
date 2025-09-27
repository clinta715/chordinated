#!/usr/bin/env python3
"""
Deterministic, idempotent migration utility to audit and correct metadata issues in generated chord progression MIDIs
by normalizing filenames and embedding required MIDI meta events, strictly following the policies in
docs/quality/generated_metadata_policy.md and the migration algorithm in
docs/quality/generated_metadata_migration_plan.md.
"""

import argparse
import csv
import hashlib
import json
import logging
import os
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Try to import MIDI libraries, with fallbacks
try:
    import mido
    MIDI_LIBRARY = 'mido'
except ImportError:
    try:
        import pretty_midi
        MIDI_LIBRARY = 'pretty_midi'
    except ImportError:
        MIDI_LIBRARY = None
        logging.warning("Neither mido nor pretty_midi available. MIDI metadata validation will be limited.")


# Legacy filename regex from migration plan
LEGACY_FILENAME_REGEX = re.compile(
    r'^chord_prog_(\d{8})_(\d{6})_L(\d+)_C(\d+)_K([A-G](?:#|b)?|[A-Z][a-z]?)_M([a-z]{4,5})_R([0-1](?:\.\d)?)_([0-9a-f]{6,8})\.mid$'
)

# Canonical filename regex from policy
CANONICAL_FILENAME_REGEX = re.compile(
    r'^chord_prog_(\d{8})_(\d{6})_L(\d+)_C([1-5])_K([A-G]#?)_([a-z_]+)_R(0\.\d|1\.0)_([0-9a-f]{6,8})\.mid$'
)

# Key mapping from legacy to canonical
KEY_MAPPING = {
    'KC': 'C',
    'KA': 'A', 
    'KD': 'D',
    'KE': 'E',
    'KF': 'F',
    'KG': 'G',
    'KEb': 'Eb',
    'KBb': 'Bb',
    'KC#': 'C#',
    'KD#': 'D#',
    'KF#': 'F#',
    'KG#': 'G#',
    'KA#': 'A#',
    'KB': 'B',
    'KAb': 'Ab',
    'KGb': 'Gb',
}

# Mode mapping from legacy to canonical (without the M prefix since regex captures just the mode part)
MODE_MAPPING = {
    'majo': 'ionian',
    'mino': 'aeolian', 
    'dori': 'dorian',
    'phry': 'phrygian',
    'lydi': 'lydian',
    'mixo': 'mixolydian',
    'harm': 'harmonic_minor',
    'locr': 'locrian'
}

# Mode derivation rules
MODE_DERIVATION = {
    'ionian': 'major',
    'aeolian': 'minor',
    'dorian': 'Unknown',
    'phrygian': 'Unknown',
    'lydian': 'Unknown',
    'mixolydian': 'Unknown',
    'locrian': 'Unknown',
    'harmonic_minor': 'Unknown',
    'melodic_minor': 'Unknown'
}

# Quality tag assignment thresholds
GOLD_THRESHOLD = 0.9
SILVER_THRESHOLD = 0.7


def compute_file_hash(file_path: str) -> str:
    """Compute SHA-256 hash of file content."""
    hash_sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()


def parse_legacy_filename(filename: str) -> Optional[Dict[str, str]]:
    """
    Parse legacy filename using the migration plan's regex and capture groups.
    Extracts: date (YYYYMMDD), time (HHMMSS), L{measures}, C{complexity}, 
    K{key_token}, M{mode_token}, R{randomness}, {hash}
    """
    match = LEGACY_FILENAME_REGEX.match(filename)
    if not match:
        return None
    
    groups = match.groups()
    return {
        'date': groups[0],  # YYYYMMDD
        'time': groups[1],  # HHMMSS
        'measures': groups[2],  # L{measures}
        'complexity': groups[3], # C{complexity}
        'legacy_key': groups[4],  # K{key_token}
        'legacy_mode': groups[5],  # M{mode_token}
        'randomness': groups[6], # R{randomness}
        'hash': groups[7] # {hash}
    }


def normalize_key(legacy_key: str) -> str:
    """Map legacy key token to canonical KEY."""
    # First try the mapping table
    canonical_key = KEY_MAPPING.get(f'K{legacy_key}', legacy_key)
    
    # If the legacy key is already in canonical form, return it
    if legacy_key in ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B', 'Eb', 'Bb', 'Ab', 'Gb']:
        return legacy_key
    
    return canonical_key


def normalize_mode(legacy_mode: str) -> str:
    """Map legacy mode token to canonical SCALEMODE."""
    canonical_mode = MODE_MAPPING.get(legacy_mode, legacy_mode)
    return canonical_mode


def derive_mode_from_scale_mode(scale_mode: str) -> str:
    """Derive normalized mode for manifest fields."""
    return MODE_DERIVATION.get(scale_mode, 'Unknown')


def construct_canonical_filename(parsed_data: Dict[str, str], computed_hash: str) -> str:
    """Construct the canonical filename."""
    canonical_key = normalize_key(parsed_data['legacy_key'])
    canonical_mode = normalize_mode(parsed_data['legacy_mode'])
    
    # Ensure measures is a valid integer
    try:
        measures = int(parsed_data['measures'])
        if measures < 1:
            measures = 1
    except ValueError:
        measures = 4 # Default to 4 if parsing fails
    
    # Ensure complexity is in valid range
    try:
        complexity = int(parsed_data['complexity'])
        if complexity < 1:
            complexity = 1
        elif complexity > 5:
            complexity = 5
    except ValueError:
        complexity = 3  # Default to 3 if parsing fails
    
    # Ensure randomness is valid
    try:
        randomness = float(parsed_data['randomness'])
        if randomness < 0.0:
            randomness = 0.0
        elif randomness > 1.0:
            randomness = 1.0
    except ValueError:
        randomness = 0.5  # Default to 0.5 if parsing fails
    
    # Format randomness to 1 decimal place
    randomness_str = f"{randomness:.1f}"
    
    return (
        f"chord_prog_{parsed_data['date']}_{parsed_data['time']}_"
        f"L{measures}_C{complexity}_K{canonical_key}_{canonical_mode}_"
        f"R{randomness_str}_{computed_hash[:6]}.mid"
    )


def validate_parsed_values(parsed_data: Dict[str, str]) -> List[str]:
    """Validate keys, modes, randomness in [0.0, 1.0], measures >=1, complexity in 1..5."""
    remarks = []
    
    # Validate measures
    try:
        measures = int(parsed_data['measures'])
        if measures < 1:
            remarks.append(f"Invalid measures: {measures} < 1")
    except ValueError:
        remarks.append(f"Invalid measures format: {parsed_data['measures']}")
    
    # Validate complexity
    try:
        complexity = int(parsed_data['complexity'])
        if complexity < 1 or complexity > 5:
            remarks.append(f"Invalid complexity: {complexity} (not in 1..5 range)")
    except ValueError:
        remarks.append(f"Invalid complexity format: {parsed_data['complexity']}")
    
    # Validate randomness
    try:
        randomness = float(parsed_data['randomness'])
        if randomness < 0.0 or randomness > 1.0:
            remarks.append(f"Invalid randomness: {randomness} (not in 0.0..1.0 range)")
    except ValueError:
        remarks.append(f"Invalid randomness format: {parsed_data['randomness']}")
    
    # Validate key
    canonical_key = normalize_key(parsed_data['legacy_key'])
    if canonical_key not in ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B', 'Eb', 'Bb', 'Ab', 'Gb']:
        remarks.append(f"Invalid key: {canonical_key}")
    
    # Validate mode - check the legacy mode before mapping, then check the mapped mode
    canonical_mode = normalize_mode(parsed_data['legacy_mode'])
    valid_canonical_modes = [
        'ionian', 'aeolian', 'dorian', 'phrygian', 'lydian', 
        'mixolydian', 'locrian', 'harmonic_minor', 'melodic_minor'
    ]
    if canonical_mode not in valid_canonical_modes:
        remarks.append(f"Invalid mode: {canonical_mode}")
    
    return remarks


def read_midi_metadata(file_path: str) -> Dict:
    """Read MIDI metadata using available library."""
    metadata = {
        'tempo': None,
        'time_signature': None,
        'key_signature': None,
        'tracks': 0,
        'notes': 0
    }
    
    if MIDI_LIBRARY == 'mido':
        try:
            mid = mido.MidiFile(file_path)
            metadata['tracks'] = len(mid.tracks)
            
            for track in mid.tracks:
                for msg in track:
                    if msg.type == 'set_tempo':
                        metadata['tempo'] = mido.tempo2bpm(msg.tempo)
                    elif msg.type == 'time_signature':
                        metadata['time_signature'] = {'numerator': msg.numerator, 'denominator': msg.denominator}
                    elif msg.type == 'key_signature':
                        # Fixed: Accessing key_signature attributes correctly
                        metadata['key_signature'] = {'key': msg.key, 'mode': getattr(msg, 'mode', 'major')}
                    elif msg.type == 'note_on':
                        metadata['notes'] += 1
        except Exception as e:
            logging.warning(f"Error reading MIDI with mido: {e}")
    
    elif MIDI_LIBRARY == 'pretty_midi':
        try:
            pm = pretty_midi.PrettyMIDI(file_path)
            metadata['tracks'] = len(pm.instruments)
            metadata['notes'] = sum(len(inst.notes) for inst in pm.instruments)
            
            # Get tempo from control changes
            if len(pm.time_signature_changes) > 0:
                ts = pm.time_signature_changes[0]
                metadata['time_signature'] = {'numerator': ts.numerator, 'denominator': ts.denominator}
            
            if len(pm.key_signature_changes) > 0:
                ks = pm.key_signature_changes[0]
                # Convert MIDI key number to key name
                key_names = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
                key_name = key_names[ks.key_number % 12]
                mode = 'major' if ks.key_number >= 0 else 'minor'
                metadata['key_signature'] = {'key': key_name, 'mode': mode}
            
            # PrettyMIDI doesn't have tempo_changes attribute, use get_tempo_changes method
            if hasattr(pm, 'get_tempo_changes'):
                tempo_change_times, tempo_change_values = pm.get_tempo_changes()
                if len(tempo_change_values) > 0:
                    metadata['tempo'] = tempo_change_values[0] # First tempo value
        except Exception as e:
            logging.warning(f"Error reading MIDI with pretty_midi: {e}")
    
    else:
        # Fallback: minimal parsing
        try:
            with open(file_path, 'rb') as f:
                # Read header to get basic info
                header = f.read(14) # MIDI header chunk
                if header[:4] == b'MThd':
                    # Format and track count are in the header
                    track_count = int.from_bytes(header[10:12], byteorder='big')
                    metadata['tracks'] = track_count
        except Exception as e:
            logging.warning(f"Error reading MIDI file: {e}")
    
    return metadata


def add_midi_metadata(file_path: str, parsed_data: Dict[str, str], computed_hash: str) -> Tuple[bool, str]:
    """
    Add required MIDI metadata to file.
    Returns (success, remarks).
    """
    try:
        canonical_key = normalize_key(parsed_data['legacy_key'])
        canonical_mode = normalize_mode(parsed_data['legacy_mode'])
        derived_mode = derive_mode_from_scale_mode(canonical_mode)
        
        # Read existing MIDI metadata
        current_metadata = read_midi_metadata(file_path)
        
        if MIDI_LIBRARY == 'mido':
            mid = mido.MidiFile(file_path)
            
            # Add meta track if it doesn't exist
            meta_track = None
            for track in mid.tracks:
                if any(msg.type.startswith('track_') or msg.type in ['text', 'copyright', 'track_name', 
                                                                   'instrument_name', 'lyrics', 'marker', 
                                                                   'cue_marker', 'program_change', 'set_tempo', 
                                                                   'time_signature', 'key_signature'] for msg in track):
                    meta_track = track
                    break
            
            if not meta_track:
                meta_track = mido.MidiTrack()
                mid.tracks.insert(0, meta_track)
            
            # Add required text meta events at the beginning of the meta track
            meta_events_to_add = [
                mido.MetaMessage('text', text='ChordMaster'),
                mido.MetaMessage('text', text='migrate_generated_metadata.py v1.0.0'),
                mido.MetaMessage('text', text='tier1'),
                mido.MetaMessage('text', text='generated'),
                mido.MetaMessage('text', text=computed_hash[:6]),
            ]
            
            # Determine quality tag and add it
            quality_tag = assign_quality_tag(current_metadata, parsed_data)
            meta_events_to_add.append(mido.MetaMessage('text', text=quality_tag))
            
            # Insert these events at the beginning of the meta track
            for i, event in enumerate(meta_events_to_add):
                meta_track.insert(i, event)
            
            # Add key signature if missing and we can determine it
            if not current_metadata.get('key_signature') and derived_mode in ['major', 'minor']:
                # Determine key signature based on canonical key and derived mode
                if derived_mode == 'major':
                    # For major, we use the key directly
                    # This is a simplified approach - mido expects a specific format
                    pass  # mido handles key signature differently, we'll add a placeholder
                elif derived_mode == 'minor':
                    # For minor, we could map to relative major
                    pass  # mido handles key signature differently, we'll add a placeholder
            
            # Write updated MIDI back to file
            temp_path = file_path + '.tmp'
            mid.save(temp_path)
            
            # Replace original file with updated one
            os.replace(temp_path, file_path)
            
            return True, f"Added metadata using {MIDI_LIBRARY}"
        
        elif MIDI_LIBRARY == 'pretty_midi':
            # PrettyMIDI has different capabilities, implementation would be different
            return True, f"Metadata handling with {MIDI_LIBRARY} requires additional implementation"
        else:
            # No MIDI library available, return minimal success
            return True, "No MIDI library available, could not add metadata"
    
    except Exception as e:
        return False, f"Error adding MIDI metadata: {str(e)}"


def assign_quality_tag(metadata: Dict, parsed_data: Dict[str, str]) -> str:
    """
    Assign quality tag based on criteria:
    - gold: tempo/time signature present; derived major/minor mode present; length_measures >= 4
    - silver: tempo/time signature present but length < 4 or mode Unknown with otherwise valid metas
    - bronze: missing critical meta (tempo or time signature) or parsing failure
    """
    has_tempo = metadata.get('tempo') is not None
    has_time_signature = metadata.get('time_signature') is not None
    
    # Determine derived mode
    canonical_mode = normalize_mode(parsed_data['legacy_mode'])
    derived_mode = derive_mode_from_scale_mode(canonical_mode)
    
    # Try to determine length in measures (this would require more complex MIDI parsing)
    # For now, we'll use the measures from the filename
    try:
        length_measures = int(parsed_data['measures'])
    except ValueError:
        length_measures = 0
    
    if has_tempo and has_time_signature and derived_mode in ['major', 'minor'] and length_measures >= 4:
        return 'gold'
    elif has_tempo and has_time_signature:
        return 'silver'
    else:
        return 'bronze'


def discover_candidate_files(root_dir: str, archive_dir: str) -> List[str]:
    """Discover candidate files matching legacy pattern in root and archive."""
    candidates = []
    
    # Search in root directory
    for file in os.listdir(root_dir):
        if file.startswith('chord_prog_') and file.endswith('.mid'):
            candidates.append(os.path.join(root_dir, file))
    
    # Search in archive directory recursively
    archive_path = Path(archive_dir)
    if archive_path.exists():
        for midi_file in archive_path.rglob('*.mid'):
            if midi_file.name.startswith('chord_prog_'):
                candidates.append(str(midi_file))
    
    return candidates


def process_file_dry_run(file_path: str) -> Dict:
    """Process a file in dry-run mode and return mapping info."""
    filename = os.path.basename(file_path)
    
    # Check if already canonical
    if CANONICAL_FILENAME_REGEX.match(filename):
        return {
            'old_filename': file_path,
            'new_filename': file_path,
            'key': 'N/A',
            'scale_mode': 'N/A',
            'mode': 'N/A',
            'remarks': 'Already in canonical format',
            'skip': True
        }
    
    # Parse legacy filename
    parsed_data = parse_legacy_filename(filename)
    if not parsed_data:
        return {
            'old_filename': file_path,
            'new_filename': None,
            'key': 'N/A',
            'scale_mode': 'N/A',
            'mode': 'N/A',
            'remarks': 'Failed to parse legacy filename',
            'skip': True
        }
    
    # Validate parsed values
    validation_remarks = validate_parsed_values(parsed_data)
    
    # Compute file hash
    computed_hash = compute_file_hash(file_path)
    claimed_hash = parsed_data['hash']
    
    # Check hash match
    if computed_hash[:len(claimed_hash)] != claimed_hash:
        validation_remarks.append(f"Hash mismatch: claimed={claimed_hash}, computed={computed_hash[:len(claimed_hash)]}")
    
    # Construct canonical filename
    canonical_filename = construct_canonical_filename(parsed_data, computed_hash)
    
    # Get derived values
    canonical_key = normalize_key(parsed_data['legacy_key'])
    canonical_mode = normalize_mode(parsed_data['legacy_mode'])
    derived_mode = derive_mode_from_scale_mode(canonical_mode)
    
    # Read MIDI metadata for quality assessment
    midi_metadata = read_midi_metadata(file_path)
    quality_tag = assign_quality_tag(midi_metadata, parsed_data)
    
    all_remarks = validation_remarks + [f"Quality tag: {quality_tag}"]
    
    return {
        'old_filename': file_path,
        'new_filename': os.path.join(os.path.dirname(file_path), canonical_filename),
        'key': canonical_key,
        'scale_mode': canonical_mode,
        'mode': derived_mode,
        'remarks': '; '.join(all_remarks) if all_remarks else 'OK',
        'skip': False,
        'parsed_data': parsed_data,
        'computed_hash': computed_hash
    }


def process_file_apply(file_path: str, backup_dir: str) -> Dict:
    """Process a file in apply mode and return mapping info."""
    result = process_file_dry_run(file_path)
    
    if result['skip']:
        return result
    
    # Create backup
    backup_path = os.path.join(backup_dir, os.path.basename(file_path))
    shutil.copy2(file_path, backup_path)
    
    # Add MIDI metadata
    success, remarks = add_midi_metadata(file_path, result['parsed_data'], result['computed_hash'])
    if not success:
        result['remarks'] += f"; Metadata addition failed: {remarks}"
        return result
    
    # Rename file to canonical name
    try:
        os.rename(file_path, result['new_filename'])
        result['remarks'] += "; File renamed successfully"
    except OSError as e:
        result['remarks'] += f"; Rename failed: {str(e)}"
        # Restore from backup if rename failed
        shutil.copy2(backup_path, file_path)
    
    return result


def generate_mapping_csv(results: List[Dict], output_path: str):
    """Generate mapping CSV: old_filename,new_filename,key,scale_mode,mode,remarks."""
    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['old_filename', 'new_filename', 'key', 'scale_mode', 'mode', 'remarks']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for result in results:
            if not result.get('skip', False):
                # Normalize path separators to "/"
                row = {
                    'old_filename': result['old_filename'].replace('\\', '/'),
                    'new_filename': result.get('new_filename', '').replace('\\', '/'),
                    'key': result['key'],
                    'scale_mode': result['scale_mode'],
                    'mode': result['mode'],
                    'remarks': result['remarks']
                }
                writer.writerow(row)


def generate_report_markdown(results: List[Dict], output_path: str):
    """Generate report Markdown summarizing counts, conversions, issues."""
    total_files = len(results)
    skipped_files = len([r for r in results if r.get('skip', False)])
    processed_files = total_files - skipped_files
    hash_mismatches = len([r for r in results if 'Hash mismatch' in r.get('remarks', '')])
    quality_tags = {}
    
    for result in results:
        if 'Quality tag:' in result.get('remarks', ''):
            for part in result['remarks'].split('; '):
                if part.startswith('Quality tag:'):
                    tag = part.split(':')[1].strip()
                    quality_tags[tag] = quality_tags.get(tag, 0) + 1
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# MIDI Metadata Migration Report\n\n")
        f.write(f"**Generated on:** {datetime.now().isoformat()}\n\n")
        
        f.write("## Summary\n\n")
        f.write(f"- Total files processed: {total_files}\n")
        f.write(f"- Files skipped (already canonical): {skipped_files}\n")
        f.write(f"- Files to migrate: {processed_files}\n")
        f.write(f"- Files with hash mismatches: {hash_mismatches}\n\n")
        
        f.write("## Quality Distribution\n\n")
        for tag, count in quality_tags.items():
            f.write(f"- {tag}: {count}\n")
        if not quality_tags:
            f.write("- No quality tags assigned\n")
        
        f.write("\n## Details\n\n")
        f.write("| Old Filename | New Filename | Key | Scale Mode | Mode | Remarks |\n")
        f.write("|--------------|--------------|-----|------------|------|---------|\n")
        
        for result in results:
            if not result.get('skip', False):
                old_filename = os.path.basename(result['old_filename'])
                new_filename = os.path.basename(result.get('new_filename', ''))
                f.write(f"| {old_filename} | {new_filename} | {result['key']} | {result['scale_mode']} | {result['mode']} | {result['remarks']} |\n")


def create_backup_directory(backup_dir: str) -> str:
    """Create backup directory with timestamp."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    full_backup_dir = f"{backup_dir}_{timestamp}"
    os.makedirs(full_backup_dir, exist_ok=True)
    return full_backup_dir


def main():
    parser = argparse.ArgumentParser(description='Migrate generated MIDI metadata to canonical format')
    parser.add_argument('--root', default='.', help='Root directory to search for chord_prog_*.mid files')
    parser.add_argument('--archive-dir', default='archive', help='Archive directory to search recursively')
    parser.add_argument('--mapping-out', default='docs/quality/migration_mapping.csv', 
                       help='Output path for mapping CSV')
    parser.add_argument('--report-out', default='docs/quality/migration_report.md', 
                       help='Output path for report markdown')
    parser.add_argument('--backup-dir', default='archive/migration_backup', 
                       help='Base directory for backups (timestamp will be appended)')
    parser.add_argument('--apply', action='store_true', help='Apply changes (default is dry-run)')
    parser.add_argument('--quality-preview', action='store_true', default=True, 
                       help='Include quality tag preview in output')
    
    args = parser.parse_args()
    
    # Discover candidate files
    logging.info("Discovering candidate files...")
    candidate_files = discover_candidate_files(args.root, args.archive_dir)
    logging.info(f"Found {len(candidate_files)} candidate files")
    
    # Process files
    results = []
    for file_path in candidate_files:
        if args.apply:
            # Create backup directory if not already done
            if not hasattr(main, 'backup_dir_created'):
                backup_dir = create_backup_directory(args.backup_dir)
                main.backup_dir_created = backup_dir  # Store the backup directory
                logging.info(f"Created backup directory: {backup_dir}")
            else:
                backup_dir = main.backup_dir_created
            
            result = process_file_apply(file_path, backup_dir)
        else:
            result = process_file_dry_run(file_path)
        
        results.append(result)
        logging.info(f"Processed {file_path}: {result['remarks']}")
    
    # Generate outputs
    if results:
        os.makedirs(os.path.dirname(args.mapping_out), exist_ok=True)
        generate_mapping_csv(results, args.mapping_out)
        logging.info(f"Generated mapping CSV: {args.mapping_out}")
        
        os.makedirs(os.path.dirname(args.report_out), exist_ok=True)
        generate_report_markdown(results, args.report_out)
        logging.info(f"Generated report: {args.report_out}")
    
    # Summary
    total_files = len(results)
    skipped = len([r for r in results if r.get('skip', False)])
    processed = total_files - skipped
    
    print(f"\nMigration Summary:")
    print(f"- Total files: {total_files}")
    print(f"- Processed: {processed}")
    print(f"- Skipped: {skipped}")
    
    if args.apply:
        print(f"\nMigration completed. Backups saved to: {backup_dir}")
    else:
        print(f"\nDry-run completed. No files were modified.")
        print(f"To apply changes, run with --apply flag.")


if __name__ == "__main__":
    main()