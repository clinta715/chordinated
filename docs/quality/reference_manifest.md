# Reference Collection Manifest Schema Specification

## Purpose and Scope

This document defines the canonical manifest schema for the ChordMaster reference collection. The manifest serves as the authoritative metadata and quality record for all MIDI files in the `reference_midis/` directory, establishing the gold standard for training, benchmarking, and curation activities.

### Relationship to Training Prioritization Policy

The manifest schema aligns with the [Training Prioritization Policy](training_prioritization_policy.md), particularly:

- **Tier-0 Alignment**: Manifest serves as the definitive quality record for Tier-0 (reference) datasets
- **Benchmark Gating**: Provides structured metadata for benchmark dimensions (key detection accuracy, mode classification, chord labeling agreement, metadata parsing reliability, progression plausibility)
- **Quality Assurance**: Establishes canonical field definitions and normalization rules for consistent metadata across all collection activities

## JSON Schema v1.0.0 Specification

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://chordmaster.dev/schemas/reference-manifest-v1.0.0.json",
  "title": "ChordMaster Reference Collection Manifest",
  "description": "Canonical schema for reference collection metadata and quality records",
  "version": "1.0.0",
  "type": "object",
  "required": ["manifest_version", "created_at", "files"],
  "properties": {
    "manifest_version": {
      "type": "string",
      "description": "Semantic version of this manifest specification",
      "pattern": "^\\d+\\.\\d+\\.\\d+$",
      "examples": ["1.0.0"]
    },
    "created_at": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 timestamp when this manifest was generated"
    },
    "generator": {
      "type": "object",
      "description": "Information about the tool that generated this manifest",
      "properties": {
        "name": {
          "type": "string",
          "description": "Name of the manifest generation tool"
        },
        "version": {
          "type": "string",
          "description": "Version of the manifest generation tool"
        }
      }
    },
    "dataset_tier": {
      "type": "string",
      "enum": ["tier0", "tier1", "tier2"],
      "description": "Dataset tier classification per Training Prioritization Policy",
      "default": "tier0"
    },
    "source": {
      "type": "string",
      "enum": ["reference", "generated", "external"],
      "description": "Source classification of the dataset"
    },
    "notes": {
      "type": "string",
      "description": "Optional notes about this manifest or dataset"
    },
    "files": {
      "type": "array",
      "description": "Array of file metadata objects",
      "items": {
        "type": "object",
        "required": [
          "file_path", "file_hash", "ppq", "track_count", "note_on_count",
          "key", "mode", "key_confidence", "tempo_bpm_primary",
          "time_signature_primary", "length_measures", "length_seconds",
          "instrument_programs", "dataset_tier", "quality_tag",
          "creation_date", "tags"
        ],
        "properties": {
          "file_path": {
            "type": "string",
            "description": "Relative path to the MIDI file from manifest root"
          },
          "file_hash": {
            "type": "string",
            "pattern": "^[a-f0-9]{8,64}$",
            "description": "SHA-256 hash of the file content"
          },
          "ppq": {
            "type": "integer",
            "minimum": 1,
            "description": "Pulses (ticks) per quarter note"
          },
          "track_count": {
            "type": "integer",
            "minimum": 1,
            "description": "Number of tracks in the MIDI file"
          },
          "note_on_count": {
            "type": "integer",
            "minimum": 0,
            "description": "Total number of note-on events"
          },
          "key": {
            "type": "string",
            "enum": [
              "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B", "Unknown"
            ],
            "description": "Normalized musical key"
          },
          "mode": {
            "type": "string",
            "enum": [
              "major", "minor", "lydian", "dorian", "phrygian", "mixolydian",
              "locrian", "harmonic_minor", "melodic_minor", "Unknown"
            ],
            "description": "Normalized musical mode"
          },
          "key_confidence": {
            "type": "number",
            "minimum": 0.0,
            "maximum": 1.0,
            "description": "Confidence score for key/mode detection (0-1)"
          },
          "tempo_bpm_primary": {
            "type": "number",
            "minimum": 20.0,
            "maximum": 300.0,
            "description": "Primary tempo in beats per minute"
          },
          "tempo_bpm_additional": {
            "type": "array",
            "items": {
              "type": "number",
              "minimum": 20.0,
              "maximum": 300.0
            },
            "description": "Additional tempo changes within the piece"
          },
          "time_signature_primary": {
            "type": "object",
            "required": ["numerator", "denominator"],
            "properties": {
              "numerator": {
                "type": "integer",
                "minimum": 1,
                "maximum": 32
              },
              "denominator": {
                "type": "integer",
                "enum": [1, 2, 4, 8, 16, 32]
              }
            },
            "description": "Primary time signature as numerator/denominator"
          },
          "time_signature_additional": {
            "type": "array",
            "items": {
              "type": "object",
              "required": ["numerator", "denominator"],
              "properties": {
                "numerator": {
                  "type": "integer",
                  "minimum": 1,
                  "maximum": 32
                },
                "denominator": {
                  "type": "integer",
                  "enum": [1, 2, 4, 8, 16, 32]
                }
              }
            },
            "description": "Additional time signature changes"
          },
          "length_measures": {
            "type": "number",
            "minimum": 0.0,
            "description": "Length of piece in measures"
          },
          "length_seconds": {
            "type": "number",
            "minimum": 0.0,
            "description": "Length of piece in seconds"
          },
          "instrument_programs": {
            "type": "array",
            "items": {
              "type": "integer",
              "minimum": 0,
              "maximum": 127
            },
            "description": "MIDI program numbers used in the file"
          },
          "style": {
            "type": "string",
            "description": "Musical style or genre classification"
          },
          "style_inferred_from": {
            "type": "string",
            "enum": ["folder", "filename", "manual", "Unknown"],
            "description": "Method used to infer the style classification"
          },
          "dataset_tier": {
            "type": "string",
            "enum": ["tier0", "tier1", "tier2"],
            "description": "Dataset tier per Training Prioritization Policy"
          },
          "quality_tag": {
            "type": "string",
            "enum": ["gold", "silver", "bronze", "Unknown"],
            "description": "Quality classification within the tier"
          },
          "creation_date": {
            "type": "string",
            "format": "date-time",
            "description": "ISO 8601 creation timestamp of the original file"
          },
          "generator_version": {
            "type": "string",
            "description": "Version of the system that created/generated the file"
          },
          "benchmark_scores": {
            "type": "object",
            "description": "Benchmark scores against Training Prioritization Policy thresholds",
            "properties": {
              "key_accuracy": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0
              },
              "mode_accuracy": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0
              },
              "chord_label_agreement": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0
              },
              "metadata_reliability": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0
              },
              "plausibility": {
                "type": "number",
                "minimum": 0.0,
                "maximum": 1.0
              }
            }
          },
          "tags": {
            "type": "array",
            "items": {
              "type": "string"
            },
            "description": "Array of descriptive tags for the file"
          },
          "remarks": {
            "type": "string",
            "description": "Additional remarks or notes about the file"
          }
        }
      }
    },
    "distributions": {
      "type": "object",
      "description": "Optional reference to profiling distributions (mirrored from reference_collection_profile.json)"
    }
  }
}
```

## Normalization and Canonical Values

### Key and Mode Normalization

#### Canonical Key Enumeration
Keys are normalized to the following canonical forms:
- **Major Keys**: C, C#, D, D#, E, F, F#, G, G#, A, A#, B
- **Special Case**: Unknown (when confidence < 1.15 ratio)

#### Canonical Mode Enumeration
Modes are normalized to the following canonical forms:
- **Diatonic Modes**: major, minor, lydian, dorian, phrygian, mixolydian, locrian
- **Minor Variants**: harmonic_minor, melodic_minor
- **Special Case**: Unknown (when confidence < 1.15 ratio)

#### Normalization Rules
- **Input**: Filename abbreviations (KC, KC#, Mmajo, Mmino) → **Output**: Canonical forms (C, C#, major, minor)
- **Confidence Threshold**: Keys/modes with confidence < 1.15 ratio are marked as "Unknown"
- **Consistency**: All manifest entries must use canonical forms regardless of original filename conventions

### Time Signature Normalization

#### Canonical Denominator Values
Time signatures use only these denominator values (as powers of 2):
- 1 (whole note)
- 2 (half note)
- 4 (quarter note)
- 8 (eighth note)
- 16 (sixteenth note)
- 32 (thirty-second note)

#### Compound Meter Handling
- **6/8**: Stored as {"numerator": 6, "denominator": 8} (compound duple)
- **9/8**: Stored as {"numerator": 9, "denominator": 8} (compound triple)
- **12/8**: Stored as {"numerator": 12, "denominator": 8} (compound quadruple)

#### Normalization Rules
- Numerator range: 1-32 (reasonable upper bound for musical practice)
- Denominator must be a power of 2 from the canonical set
- Primary time signature is the first encountered in the MIDI file
- Additional time signatures capture any changes within the piece

### Tempo Normalization

#### Canonical BPM Ranges
- **Minimum**: 20 BPM (slowest reasonable musical tempo)
- **Maximum**: 300 BPM (fastest reasonable musical tempo)
- **Buckets** (for alignment with profiling data):
  - 60-79 BPM (slow)
  - 80-99 BPM (moderate-slow)
  - 100-119 BPM (moderate)
  - 120-139 BPM (moderate-fast)
  - 140+ BPM (fast)

#### Normalization Rules
- **Primary Tempo**: First tempo event encountered in MIDI file
- **Additional Tempos**: Array of any subsequent tempo changes
- **Current Collection**: All files currently at 120 BPM (as per profiling data)
- **Future Growth**: Schema accommodates tempo variety for collection expansion

## Versioning Strategy

### Manifest Semantic Versioning

The manifest version follows semantic versioning (MAJOR.MINOR.PATCH):

- **Major Version (X.y.z)**: Breaking changes to schema structure or required fields
- **Minor Version (x.Y.z)**: New optional fields or backward-compatible extensions
- **Patch Version (x.y.Z)**: Bug fixes, clarifications, or non-breaking changes

#### Version 1.0.0 (Current)
- Initial release with comprehensive field coverage
- Full alignment with Training Prioritization Policy
- Support for all three dataset tiers (tier0, tier1, tier2)

### Generator Version Independence

The `manifest_version` is independent of `generator_version`:
- **Manifest Version**: Schema specification version
- **Generator Version**: Tool/algorithm version that created the manifest

### Backward Compatibility Guarantees

#### Version 1.x.x Compatibility
- All 1.x.x versions maintain the same core structure
- New optional fields may be added in minor versions
- Existing fields will not be removed or have breaking changes
- Validation rules may be tightened but not relaxed

#### Migration Strategy
- **Patch Updates**: Automatic migration (no data changes required)
- **Minor Updates**: Optional field additions (existing manifests remain valid)
- **Major Updates**: Require data migration and validation updates

### Changelog Template

```markdown
# Manifest Changelog

## Version 1.0.0 (2025-09-26)

### Added
- Initial release with comprehensive schema
- Full field coverage for MIDI metadata
- Benchmark scores integration
- Quality tag system
- Dataset tier classification

### Changed
- None (initial release)

### Deprecated
- None (initial release)

### Removed
- None (initial release)

### Fixed
- None (initial release)
```

## Validation Rules and Examples

### Validation Requirements

All JSON manifests must pass these validation checks:

1. **Schema Compliance**: Must validate against the JSON Schema specification
2. **Field Consistency**: All required fields must be present and properly typed
3. **Key/Mode Logic**: Key/mode combinations must be musically valid
4. **Range Validation**: All numeric fields must be within specified ranges
5. **Hash Verification**: File hashes must match actual file content
6. **Path Validation**: File paths must exist and be readable
7. **Benchmark Thresholds**: Benchmark scores must align with policy requirements

### Example JSON Instances

#### Example 1: Typical Tier-0 Reference File

```json
{
  "manifest_version": "1.0.0",
  "created_at": "2025-09-26T08:49:45.000Z",
  "generator": {
    "name": "reference_collection_profiler",
    "version": "1.0.0"
  },
  "dataset_tier": "tier0",
  "source": "reference",
  "files": [
    {
      "file_path": "latin_trap/94_BPM_DESGRACIADA_C#_MENOR.mid",
      "file_hash": "a1b2c3d4e5f6789012345678901234567890123456789012345678901234567890",
      "ppq": 480,
      "track_count": 3,
      "note_on_count": 1247,
      "key": "C#",
      "mode": "minor",
      "key_confidence": 0.95,
      "tempo_bpm_primary": 94.0,
      "tempo_bpm_additional": [],
      "time_signature_primary": {
        "numerator": 4,
        "denominator": 4
      },
      "time_signature_additional": [],
      "length_measures": 32.0,
      "length_seconds": 204.25,
      "instrument_programs": [0, 33, 48],
      "style": "latin_trap",
      "style_inferred_from": "folder",
      "dataset_tier": "tier0",
      "quality_tag": "gold",
      "creation_date": "2025-01-15T10:30:00.000Z",
      "tags": ["professional", "verified", "complete_metadata"],
      "remarks": "High-quality professional production"
    }
  ]
}
```

#### Example 2: File with Unknown Key/Mode and Multiple Tempos

```json
{
  "manifest_version": "1.0.0",
  "created_at": "2025-09-26T08:49:45.000Z",
  "generator": {
    "name": "reference_collection_profiler",
    "version": "1.0.0"
  },
  "dataset_tier": "tier0",
  "source": "reference",
  "files": [
    {
      "file_path": "experimental/unknown_key_complex_piece.mid",
      "file_hash": "b2c3d4e5f678901234567890123456789012345678901234567890123456789012",
      "ppq": 960,
      "track_count": 5,
      "note_on_count": 3421,
      "key": "Unknown",
      "mode": "Unknown",
      "key_confidence": 0.45,
      "tempo_bpm_primary": 120.0,
      "tempo_bpm_additional": [132.0, 108.0],
      "time_signature_primary": {
        "numerator": 6,
        "denominator": 8
      },
      "time_signature_additional": [
        {
          "numerator": 4,
          "denominator": 4
        }
      ],
      "length_measures": 48.0,
      "length_seconds": 360.0,
      "instrument_programs": [0, 25, 48, 73, 118],
      "style": "experimental",
      "style_inferred_from": "folder",
      "dataset_tier": "tier0",
      "quality_tag": "silver",
      "creation_date": "2025-03-22T14:15:00.000Z",
      "tags": ["complex_meter", "tempo_changes", "ambiguous_key"],
      "remarks": "Complex piece with ambiguous tonality and meter changes"
    }
  ]
}
```

#### Example 3: Generated Progression Candidate (Tier-1) with Benchmark Scores

```json
{
  "manifest_version": "1.0.0",
  "created_at": "2025-09-26T08:49:46.000Z",
  "generator": {
    "name": "reference_collection_profiler",
    "version": "1.0.0"
  },
  "dataset_tier": "tier1",
  "source": "generated",
  "files": [
    {
      "file_path": "generated/chord_prog_20250926_084946_L8_C3_KC_Mmajo_R0.2_aecc94.mid",
      "file_hash": "c3d4e5f678901234567890123456789012345678901234567890123456789012345",
      "ppq": 480,
      "track_count": 2,
      "note_on_count": 892,
      "key": "C",
      "mode": "major",
      "key_confidence": 0.98,
      "tempo_bpm_primary": 120.0,
      "tempo_bpm_additional": [],
      "time_signature_primary": {
        "numerator": 4,
        "denominator": 4
      },
      "time_signature_additional": [],
      "length_measures": 8.0,
      "length_seconds": 32.0,
      "instrument_programs": [0, 33],
      "style": "chord_progression",
      "style_inferred_from": "filename",
      "dataset_tier": "tier1",
      "quality_tag": "bronze",
      "creation_date": "2025-09-26T08:49:46.000Z",
      "generator_version": "2.1.0",
      "benchmark_scores": {
        "key_accuracy": 0.98,
        "mode_accuracy": 0.95,
        "chord_label_agreement": 0.92,
        "metadata_reliability": 1.0,
        "plausibility": 0.88
      },
      "tags": ["generated", "candidate", "benchmark_pending"],
      "remarks": "Generated progression awaiting benchmark validation"
    }
  ]
}
```

## How to Apply

### Maintainer Checklist for Manifest Generation and Review

#### Pre-Generation Setup
- [ ] Ensure all target MIDI files are present in `reference_midis/` directory
- [ ] Verify file permissions allow read access to all MIDI files
- [ ] Check that the profiling script dependencies are available
- [ ] Review any existing manifests for consistency patterns

#### Manifest Generation Process
- [ ] Run the profiling script: `python tools/data_quality/profile_reference_midis.py`
- [ ] Validate generated manifest against JSON Schema v1.0.0
- [ ] Check file hash integrity against actual files
- [ ] Verify key/mode confidence thresholds (≥1.15 ratio for reliable detection)
- [ ] Ensure all required fields are populated
- [ ] Cross-reference with Training Prioritization Policy benchmarks

#### Quality Assurance Review
- [ ] Review key/mode distributions for alignment with collection profile
- [ ] Check tempo and time signature normalization
- [ ] Verify dataset tier classifications (tier0, tier1, tier2)
- [ ] Validate benchmark scores against policy thresholds
- [ ] Confirm style classifications are consistent
- [ ] Check for any outlier values requiring special attention

#### Integration and Validation
- [ ] Test manifest loading in target systems
- [ ] Verify cross-references with `reference_collection_profile.json`
- [ ] Check integration points for CLI/GUI components
- [ ] Validate against future enforcement hooks
- [ ] Document any exceptions or special cases
- [ ] Update version numbers and changelog

#### Finalization
- [ ] Commit manifest to version control with appropriate tags
- [ ] Update related documentation references
- [ ] Archive previous manifest versions if applicable
- [ ] Schedule next manifest update based on collection changes

### Alignment with Profiling Script

The manifest schema is designed to work seamlessly with the existing profiling infrastructure:

1. **Data Source**: Fields populated by `tools/data_quality/profile_reference_midis.py`
2. **Distribution Reference**: Optional `distributions` field references `docs/quality/reference_collection_profile.json`
3. **Quality Integration**: Benchmark scores align with Training Prioritization Policy thresholds
4. **Future Automation**: Schema supports automated manifest generation and validation

### Future Enforcement Hooks (Planning Notes)

The manifest schema provides the foundation for future integration points:

#### CLI Integration (`chordmaster/cli/tools/batch_cli.py`)
- Pre-generation validation against manifest requirements
- Post-generation manifest updates
- Batch manifest generation for new collections

#### GUI Integration (`chordmaster/gui/components/validation_manager.py`)
- Real-time manifest validation during file operations
- Visual indicators for manifest compliance
- Bulk manifest operations through GUI

#### Plugin Integration (`chordmaster/plugins/registry.py`)
- Manifest-based plugin registration validation
- Cross-plugin consistency checking
- Automated quality gate enforcement

This manifest schema establishes the canonical standard for metadata management across the ChordMaster ecosystem, ensuring consistency, quality, and alignment with established policies.