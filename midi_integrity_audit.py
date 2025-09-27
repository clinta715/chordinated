#!/usr/bin/env python3
"""
MIDI Integrity and Structure Audit

Scans all .mid/.midi files in the workspace and performs:
1) MIDI file format validation (header/chunk checks)
2) Data integrity checks (parseability, durations, offsets)
3) File naming pattern parsing and metadata consistency
4) Potential corruption/encoding checks
5) Basic music theory validation (key estimation vs filename key)
6) Organization notes

Outputs:
- ./midi_audit_report.json
- ./midi_audit_report.md
"""

import os
import sys
import re
import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

# Optional binary checks
import io
import struct
import traceback

# music21 import for musical parsing
try:
    from music21 import converter, stream, chord as m21_chord, note, tempo, meter, key as m21_key
except ImportError:
    print("music21 library required. Install with: pip install music21")
    sys.exit(1)


def read_bytes(p: Path) -> Optional[bytes]:
    try:
        return p.read_bytes()
    except Exception as e:
        return None


def check_midi_header(data: bytes) -> Tuple[bool, List[str], Dict[str, Any]]:
    """
    Minimal Standard MIDI header validation.
    Returns: (ok, issues, header_info)
    """
    issues: List[str] = []
    info: Dict[str, Any] = {}
    if data is None or len(data) < 14:
        issues.append("File too small for MIDI header")
        return False, issues, info

    # Check header chunk
    if data[0:4] != b'MThd':
        issues.append("Missing 'MThd' header chunk")
        return False, issues, info

    try:
        header_len = struct.unpack(">I", data[4:8])[0]
        info["header_length"] = header_len
        if header_len != 6:
            issues.append(f"Unexpected header length {header_len} (expected 6)")
        fmt = struct.unpack(">H", data[8:10])[0]
        ntrks = struct.unpack(">H", data[10:12])[0]
        division = struct.unpack(">H", data[12:14])[0]
        info.update({"format": fmt, "tracks_declared": ntrks, "division": division})
    except Exception as e:
        issues.append(f"Failed to parse MIDI header: {e}")
        return False, issues, info

    # Check at least one track chunk exists
    if b"MTrk" not in data:
        issues.append("No 'MTrk' track chunk found")
        return False, issues, info

    return (len(issues) == 0), issues, info


def parse_filename_metadata(name: str) -> Dict[str, Any]:
    """
    Parse metadata from filename.

    Supports both formats:
      - chord_prog_YYYYMMDD_HHMMSS_L{length}_C{complexity}_K{key}_M{mode}_R{randomness}_{hash}.mid
      - chord_prog_YYYYMMDD_HHMMSS_L{length}_C{complexity}_K{key}_R{randomness}_{hash}.mid  (without mode)

    Returns dict with any found fields as strings/numbers.
    """
    md: Dict[str, Any] = {"filename": name}

    # Timestamp
    m = re.search(r"chord_prog_(\d{8}_\d{6})", name)
    if m:
        md["timestamp"] = m.group(1)

    # Hash id
    m = re.search(r"_([a-f0-9]{6,})\.mid$", name)
    if m:
        md["hash_id"] = m.group(1)

    # Length
    m = re.search(r"_L(\d+)_", name)
    if m:
        md["length"] = int(m.group(1))

    # Complexity
    m = re.search(r"_C(\d+)_", name)
    if m:
        md["complexity"] = int(m.group(1))

    # Key
    m = re.search(r"_K([^_]+)_", name)
    if m:
        md["key"] = m.group(1)

    # Mode (optional block)
    m = re.search(r"_M([^_]+)_", name)
    if m:
        md["mode"] = m.group(1)

    # Randomness
    m = re.search(r"_R([\d.]+)_", name)
    if m:
        try:
            md["randomness"] = float(m.group(1))
        except ValueError:
            md["randomness"] = m.group(1)

    return md


def extract_music_features(midi_path: Path) -> Tuple[bool, Dict[str, Any], List[str]]:
    """
    Use music21 to parse and extract structure/features.
    Returns: (ok, features, issues)
    """
    issues: List[str] = []
    features: Dict[str, Any] = {}

    try:
        score = converter.parse(str(midi_path))
    except Exception as e:
        issues.append(f"music21 parse error: {e}")
        return False, features, issues

    try:
        # Track/part count
        if isinstance(score, stream.Score):
            parts = list(score.parts)
            features["parts_count"] = len(parts)
        else:
            parts = [score]
            features["parts_count"] = 1

        # Tempo marks
        tempos = score.recurse().getElementsByClass(tempo.MetronomeMark)
        features["tempo_marks"] = len(tempos)
        if len(tempos) == 0:
            issues.append("No tempo metadata found (MetronomeMark missing)")

        # Time signatures
        timesigs = score.recurse().getElementsByClass('TimeSignature')
        features["time_signatures"] = [ts.ratioString for ts in timesigs]
        if len(timesigs) == 0:
            issues.append("No time signature metadata found")

        # Element stats
        total_notes = 0
        total_chords = 0
        zero_or_negative_durs = 0
        non_monotonic_offsets = 0

        offsets_set: set = set()
        for part in parts:
            last_offset = -1.0
            for el in part.flatten():
                if isinstance(el, note.Note):
                    total_notes += 1
                    d = float(el.duration.quarterLength)
                    if d <= 0:
                        zero_or_negative_durs += 1
                    off = float(el.offset)
                    if off < last_offset:
                        non_monotonic_offsets += 1
                    last_offset = off
                elif isinstance(el, m21_chord.Chord):
                    total_chords += 1
                    d = float(el.duration.quarterLength)
                    if d <= 0:
                        zero_or_negative_durs += 1
                    off = float(el.offset)
                    if off < last_offset:
                        non_monotonic_offsets += 1
                    last_offset = off

        features["total_notes"] = total_notes
        features["total_chords"] = total_chords
        features["zero_or_negative_durations"] = zero_or_negative_durs
        features["non_monotonic_offsets"] = non_monotonic_offsets

        if zero_or_negative_durs > 0:
            issues.append(f"{zero_or_negative_durs} elements with zero/negative durations")
        if non_monotonic_offsets > 0:
            issues.append(f"{non_monotonic_offsets} elements with decreasing offsets (timing irregularities)")

        # Key estimation vs filename key
        detected_key = None
        try:
            ana = score.analyze('key')
            if ana is not None:
                detected_key = str(ana.tonic).replace('-', 'b')  # normalize flats to 'b'
                mode_str = ana.mode
                features["detected_key"] = detected_key
                features["detected_mode"] = mode_str
        except Exception as e:
            # Key analysis can fail on sparse/ambiguous material
            features["detected_key"] = None
            features["detected_mode"] = None

    except Exception as e:
        issues.append(f"Unexpected error during feature extraction: {e}")
        return False, features, issues

    return True, features, issues


def compare_filename_vs_content(file_meta: Dict[str, Any], features: Dict[str, Any]) -> List[str]:
    """
    Cross-validate filename-derived metadata against content-derived features.
    """
    warnings: List[str] = []

    # Check L{length} vs chord count if available
    if "length" in file_meta and "total_chords" in features:
        expected = file_meta["length"]
        actual = features["total_chords"]
        if isinstance(expected, int) and isinstance(actual, int) and expected != actual:
            warnings.append(f"Filename length L{expected} != chord events {actual}")

    # Compare key heuristic if both present
    if "key" in file_meta and features.get("detected_key"):
        # Filename key like 'C', 'D#', 'Eb'
        file_key = str(file_meta["key"]).replace('-', 'b')
        det_key = str(features["detected_key"])
        # Only compare tonic letter with optional accidental (mode not embedded in filename reliably)
        if file_key and det_key and file_key[0] != det_key[0]:
            warnings.append(f"Filename key {file_key} differs from detected tonic {det_key} (heuristic)")

    # Mode from filename is truncated in generator (e.g., 'majo', 'mino', etc.)
    # We can do a loose comparison
    if "mode" in file_meta and features.get("detected_mode"):
        fname_mode = str(file_meta["mode"]).lower()
        det_mode = str(features["detected_mode"]).lower()
        if fname_mode and det_mode and not det_mode.startswith(fname_mode[:2]):
            warnings.append(f"Filename mode '{fname_mode}' differs from detected mode '{det_mode}' (heuristic)")

    return warnings


def audit_files(root: Path) -> Dict[str, Any]:
    results: List[Dict[str, Any]] = []
    summary = {
        "total_files": 0,
        "parsed_ok": 0,
        "header_ok": 0,
        "files_with_issues": 0,
        "missing_tempo": 0,
        "missing_timesig": 0,
        "filename_mismatches": 0,
    }

    midi_files = list(root.rglob("*.mid")) + list(root.rglob("*.midi"))
    midi_files = sorted({p.resolve() for p in midi_files})

    for p in midi_files:
        file_report: Dict[str, Any] = {
            "path": str(p),
            "size_bytes": None,
            "header_ok": False,
            "parse_ok": False,
            "header_info": {},
            "file_meta": {},
            "features": {},
            "issues": [],
            "warnings": []
        }

        summary["total_files"] += 1

        try:
            size = p.stat().st_size
            file_report["size_bytes"] = size
        except Exception:
            file_report["issues"].append("Failed to stat file")

        data = read_bytes(p)
        ok_header, header_issues, header_info = check_midi_header(data if data else b"")
        file_report["header_ok"] = ok_header
        file_report["header_info"] = header_info
        file_report["issues"].extend(header_issues)
        if ok_header:
            summary["header_ok"] += 1

        # Filename metadata
        file_report["file_meta"] = parse_filename_metadata(p.name)

        # music21 parsing and features
        parse_ok, features, parse_issues = extract_music_features(p)
        file_report["parse_ok"] = parse_ok
        file_report["features"] = features
        file_report["issues"].extend(parse_issues)
        if parse_ok:
            summary["parsed_ok"] += 1

        # Specific counts
        if "No tempo metadata found" in " ; ".join(parse_issues):
            summary["missing_tempo"] += 1
        if "No time signature metadata found" in " ; ".join(parse_issues):
            summary["missing_timesig"] += 1

        # Cross-validation
        cross_warn = compare_filename_vs_content(file_report["file_meta"], features)
        file_report["warnings"].extend(cross_warn)
        if cross_warn:
            summary["filename_mismatches"] += 1

        # Aggregate "files_with_issues"
        if file_report["issues"] or file_report["warnings"]:
            summary["files_with_issues"] += 1

        results.append(file_report)

    return {"summary": summary, "files": results}


def write_reports(report: Dict[str, Any], json_path: Path, md_path: Path) -> None:
    # JSON
    try:
        json_path.write_text(json.dumps(report, indent=2))
    except Exception as e:
        print(f"Failed to write JSON report: {e}")

    # Markdown
    try:
        lines: List[str] = []
        s = report.get("summary", {})
        lines.append("# MIDI Integrity Audit Report")
        lines.append("")
        lines.append("## Summary")
        lines.append(f"- Total files: {s.get('total_files', 0)}")
        lines.append(f"- Parsed OK: {s.get('parsed_ok', 0)}")
        lines.append(f"- Header OK: {s.get('header_ok', 0)}")
        lines.append(f"- Files with issues: {s.get('files_with_issues', 0)}")
        lines.append(f"- Missing tempo metadata: {s.get('missing_tempo', 0)}")
        lines.append(f"- Missing time signature: {s.get('missing_timesig', 0)}")
        lines.append(f"- Filename/content mismatches: {s.get('filename_mismatches', 0)}")
        lines.append("")
        lines.append("## Per-file Details")
        for f in report.get("files", []):
            lines.append(f"### {f.get('path')}")
            lines.append(f"- Size: {f.get('size_bytes')} bytes")
            hdr = f.get("header_info", {})
            lines.append(f"- Header OK: {f.get('header_ok')} | format={hdr.get('format')} tracks_declared={hdr.get('tracks_declared')} division={hdr.get('division')}")
            fm = f.get("file_meta", {})
            lines.append(f"- Filename meta: {fm}")
            ft = f.get("features", {})
            lines.append(f"- Features: parts={ft.get('parts_count')} notes={ft.get('total_notes')} chords={ft.get('total_chords')} tempo_marks={ft.get('tempo_marks')} time_sigs={ft.get('time_signatures')}")
            lines.append(f"- Detected key/mode: {ft.get('detected_key')}/{ft.get('detected_mode')}")
            if f.get("issues"):
                lines.append(f"- Issues:")
                for i in f["issues"]:
                    lines.append(f"  - {i}")
            if f.get("warnings"):
                lines.append(f"- Warnings:")
                for w in f["warnings"]:
                    lines.append(f"  - {w}")
            lines.append("")
        md_path.write_text("\n".join(lines))
    except Exception as e:
        print(f"Failed to write Markdown report: {e}")


def main():
    root = Path(".").resolve()
    print("Starting MIDI integrity audit...")
    report = audit_files(root)
    json_path = root / "midi_audit_report.json"
    md_path = root / "midi_audit_report.md"
    write_reports(report, json_path, md_path)
    print("Audit complete.")
    print(f"Report JSON: {json_path}")
    print(f"Report MD:   {md_path}")

    # High-level recommendations based on findings
    s = report.get("summary", {})
    recs: List[str] = []
    if s.get("missing_tempo", 0) > 0:
        recs.append("Consider embedding a tempo MetronomeMark in generated MIDI files to improve downstream analysis.")
    if s.get("missing_timesig", 0) > 0:
        recs.append("Consider embedding a TimeSignature in generated MIDI files for rhythmic clarity.")
    if s.get("filename_mismatches", 0) > 0:
        recs.append("Review filename metadata format and align with generator/parser to ensure consistency (e.g., mode truncation).")
    if recs:
        print("\nRecommendations:")
        for r in recs:
            print(f"- {r}")


if __name__ == "__main__":
    main()