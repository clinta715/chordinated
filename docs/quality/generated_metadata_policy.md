# Generated Progressions Metadata Policy

## Purpose and Scope

This policy establishes the canonical metadata standards for generated chord progressions within the ChordMaster project. Generated progressions are classified as Tier-1 assets and must meet strict metadata and quality standards before extensive use in training, benchmarking, or production systems.

The policy defines:
- Canonical filename schema for consistent naming
- Required embedded MIDI metadata
- Normalized field definitions aligned with the reference manifest schema
- Quality tagging and gating rules for Tier-1 assets
- Validation rules and legacy compatibility mappings

**Scope**: All newly generated chord progressions and migration of existing files. Applies to files in `chord_prog_*.mid` pattern across workspace root and `archive/` subdirectory.

**Alignment**: This policy aligns with the [Training Prioritization Policy](training_prioritization_policy.md) and [Reference Manifest Schema](reference_manifest.md) to ensure Tier-1 assets meet quality standards before promotion or extensive use.

## Canonical Filename Schema

All generated chord progression MIDI files must follow this canonical naming schema:

```
chord_prog_{YYYYMMDD}_{HHMMSS}_L{measures}_C{complexity}_K{KEY}_{SCALEMODE}_R{randomness}_{hash}.mid
```

### Schema Elements

| Element | Format | Description | Validation |
|---------|--------|-------------|------------|
| `chord_prog_` | Fixed prefix | Identifies generated chord progression files | Required |
| `{YYYYMMDD}` | 8-digit date | Creation date in ISO format (e.g., 20250926) | Required, digits only |
| `{HHMMSS}` | 6-digit time | Creation time in 24-hour format (e.g., 084945) | Required, digits only |
| `L{measures}` | Integer ≥ 1 | Progression length in measures (e.g., L4, L8, L16) | Required, positive integer |
| `C{complexity}` | Integer 1-5 | Musical complexity level (e.g., C1, C3, C5) | Required, 1-5 range |
| `K{KEY}` | Key notation | Musical key root (e.g., K=C, K=C#, K=D, K=Eb) | Required, canonical form |
| `{SCALEMODE}` | Scale mode name | Musical mode/scale type (e.g., ionian, aeolian, dorian) | Required, canonical enum |
| `R{randomness}` | Decimal 0.0-1.0 | Randomness factor in 0.1 steps (e.g., R0.0, R0.5) | Required, 0.0-1.0 in 0.1 increments |
| `{hash}` | 6-8 hex chars | SHA-256 hash suffix (e.g., 5090d5) | Required, lowercase hex |

### KEY Canonical Values

Keys must use canonical sharp/flat notation:

| Canonical | Accepts | Notes |
|-----------|---------|-------|
| C | C | Natural |
| C# | C# | Sharp notation preferred |
| D | D | Natural |
| D# | D# | Sharp notation preferred |
| E | E | Natural |
| F | F | Natural |
| F# | F# | Sharp notation preferred |
| G | G | Natural |
| G# | G# | Sharp notation preferred |
| A | A | Natural |
| A# | A# | Sharp notation preferred |
| B | B | Natural |

**Normalization Rules**:
- Prefer sharps over flats for canonical representation
- Enforce consistent notation across all files
- Legacy flat notation (e.g., Eb) converted to canonical (e.g., D#) during migration

### SCALEMODE Canonical Values

Scale modes must use full canonical names:

| Canonical | Description | Mode Derivation |
|-----------|-------------|-----------------|
| ionian | Major scale / Ionian mode | Derives major mode |
| dorian | Dorian mode | Derives Unknown mode |
| phrygian | Phrygian mode | Derives Unknown mode |
| lydian | Lydian mode | Derives Unknown mode |
| mixolydian | Mixolydian mode | Derives Unknown mode |
| aeolian | Natural minor / Aeolian mode | Derives minor mode |
| locrian | Locrian mode | Derives Unknown mode |
| harmonic_minor | Harmonic minor scale | Derives Unknown mode |
| melodic_minor | Melodic minor scale | Derives Unknown mode |

**Mode Derivation Rules**:
- ionian → major
- aeolian → minor
- All others → Unknown (for mode field, but scale_mode preserves the specific mode)

## Legacy Compatibility Mappings

### KEY Token Mapping

Legacy abbreviated KEY tokens must be converted to canonical form:

| Legacy Token | Canonical KEY | Notes |
|--------------|---------------|-------|
| KC | C | C major/minor |
| KC# | C# | C# major/minor |
| KD | D | D major/minor |
| KD# | D# | D# major/minor |
| KE | E | E major/minor |
| KF | F | F major/minor |
| KF# | F# | F# major/minor |
| KG | G | G major/minor |
| KG# | G# | G# major/minor |
| KA | A | A major/minor |
| KA# | A# | A# major/minor |
| KB | B | B major/minor |
| KEb | Eb | E-flat (converted to D#) |
| KGb | Gb | G-flat (converted to F#) |
| KAb | Ab | A-flat (converted to G#) |
| KBb | Bb | B-flat (converted to A#) |

**Conversion Algorithm**:
1. Parse legacy token (e.g., KA, KD, KEb)
2. Map to canonical key using above table
3. Apply sharp/flat normalization rules

### Mode Token Mapping

Legacy abbreviated mode tokens must be converted to canonical SCALEMODE:

| Legacy Token | Canonical SCALEMODE | Mode Derivation |
|--------------|---------------------|-----------------|
| Mmajo | ionian | major |
| Mmino | aeolian | minor |
| Mdori | dorian | Unknown |
| Mphry | phrygian | Unknown |
| Mlydi | lydian | Unknown |
| Mmixo | mixolydian | Unknown |
| Mharm | harmonic_minor | Unknown |
| Mlocr | locrian | Unknown |

## Embedded MIDI Metadata Requirements

All generated MIDI files must contain embedded metadata events for consistency and machine readability:

### Required Meta Events

| Meta Event Type | MIDI Code | Requirements | Description |
|-----------------|-----------|--------------|-------------|
| Key Signature | 0x59 | Required, first event | Set to nearest major/minor relative to SCALEMODE |
| Time Signature | 0x58 | Required, first event | Primary time signature (typically 4/4) |
| Tempo | 0x51 | Required, first event | Primary tempo in BPM |
| Text Events | 0x01 | Required, multiple | Project and generation metadata |

### Key Signature Mapping

Key signatures must be set based on SCALEMODE derivation:

| SCALEMODE | Key Signature | MIDI Value |
|-----------|---------------|------------|
| ionian | Major (relative to KEY) | Calculated from KEY |
| aeolian | Minor (relative to KEY) | Calculated from KEY |
| All others | Unknown/mode-specific | 0x00 (no key signature) |

**Implementation**: If SCALEMODE maps to Unknown mode, set key_signature to Unknown and store extended scale information in a Text meta event.

### Required Text Meta Events

| Text Event | Content Format | Example |
|------------|----------------|---------|
| project | `ChordMaster` | ChordMaster |
| generator_version | `v{X.Y.Z}` | v2.1.0 |
| dataset_tier | `tier1` | tier1 |
| source | `generated` | generated |
| file_hash | SHA-256 hex | a1b2c3d4... |
| quality_tag | gold/silver/bronze | silver |

**Placement**: Text events should be placed at the beginning of the MIDI file, after tempo/time/key signature events.

## Normalized Fields Required

Generated progressions must provide normalized metadata fields aligned with the reference manifest schema:

### Core Musical Metadata

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| key | string | Yes | Canonical key root | "C", "F#" |
| mode | string | Yes | Derived mode (major/minor/Unknown) | "major", "minor", "Unknown" |
| key_confidence | number | Yes | Detection confidence (0.0-1.0) | 0.95 |
| tempo_bpm_primary | number | Yes | Primary tempo in BPM | 120.0 |
| time_signature_primary | object | Yes | Primary time signature | {"numerator": 4, "denominator": 4} |
| length_measures | number | Yes | Length in measures | 8.0 |
| length_seconds | number | Yes | Length in seconds | 32.0 |
| scale_mode | string | Yes | Canonical SCALEMODE | "ionian", "aeolian" |

### Extended Generation Metadata

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| creation_date | string | Yes | ISO 8601 timestamp | "2025-09-26T08:49:45Z" |
| generator_version | string | Yes | System version | "v2.1.0" |
| dataset_tier | string | Yes | Always "tier1" | "tier1" |
| source | string | Yes | Always "generated" | "generated" |
| quality_tag | string | Yes | gold/silver/bronze | "bronze" |
| complexity | integer | Yes | Complexity level 1-5 | 3 |
| randomness | number | Yes | Randomness factor 0.0-1.0 | 0.2 |

## Gating and Quality Tagging for Tier-1

### Quality Tag System

Tier-1 assets are tagged with quality levels based on benchmark alignment:

| Quality Tag | Criteria | Usage Restrictions |
|-------------|----------|-------------------|
| gold | Exceeds all benchmark thresholds by 10%+ | Full access, training inclusion |
| silver | Meets or exceeds all benchmark thresholds | Limited training, full benchmarking |
| bronze | Meets minimum thresholds, minor issues | Experimental use only |

### Benchmark Threshold Alignment

Quality tags are assigned based on [Training Prioritization Policy](training_prioritization_policy.md) benchmark dimensions:

- **gold**: All metrics ≥110% of target thresholds
- **silver**: All metrics ≥100% of target thresholds
- **bronze**: All metrics ≥85% of minimum thresholds

### Gating Rules

Generated progressions are blocked from extensive use until they pass validation:

1. **Filename Compliance**: Must follow canonical schema
2. **Metadata Completeness**: All required fields present and valid
3. **Embedded Meta**: MIDI file contains required meta events
4. **Benchmark Scores**: Meet minimum quality thresholds
5. **Hash Verification**: File content matches filename hash

## Validation Rules and Regex

### Filename Validation Regex

**Canonical Filename Regex**:
```
^chord_prog_(?P<date>\d{8})_(?P<time>\d{6})_L(?P<measures>\d+)_C(?P<complexity>[1-5])_K(?P<key>[A-G]#?)_(?P<scale_mode>ionian|dorian|phrygian|lydian|mixolydian|aeolian|locrian|harmonic_minor|melodic_minor)_R(?P<randomness>0\.\d|1\.0)_(?P<hash>[0-9a-f]{6,8})\.mid$
```

**Legacy Filename Regex** (for migration):
```
^chord_prog_(?P<date>\d{8})_(?P<time>\d{6})_L(?P<measures>\d+)_C(?P<complexity>\d+)_K(?P<legacy_key>[A-G]#?|Eb|Bb)_(?P<legacy_mode>[a-z]{4,5})_R(?P<randomness>[0-1](\.\d)?)_(?P<hash>[0-9a-f]{6,8})\.mid$
```

### Invalid Cases and Remediation

| Invalid Case | Detection | Remediation |
|--------------|-----------|-------------|
| Missing hash | Regex non-match | Recalculate SHA-256, append |
| Non-canonical key | Key not in enum | Convert using mapping table |
| Non-canonical mode | Mode not in enum | Convert using mapping table |
| Invalid randomness | Not in 0.1 steps | Round to nearest 0.1 increment |
| Wrong complexity | Outside 1-5 range | Clamp to valid range |
| Malformed date/time | Non-digit characters | Use file modification time |

### MIDI Metadata Validation

| Check | Method | Failure Action |
|-------|--------|----------------|
| Key signature present | Parse MIDI meta events | Add missing key signature |
| Time signature present | Parse MIDI meta events | Add default 4/4 signature |
| Tempo present | Parse MIDI meta events | Add default 120 BPM |
| Text events present | Parse MIDI meta events | Add required text metadata |
| Musical content intact | Compare hash before/after | Reject if content changed |

## Examples

### Legacy to Canonical Conversion

1. **Input**: `chord_prog_20250926_084945_L4_C1_KA_Mmino_R0.0_5090d5.mid`
   **Output**: `chord_prog_20250926_084945_L4_C1_KA_aeolian_R0.0_5090d5.mid`
   **Changes**: Mmino → aeolian, KA remains A

2. **Input**: `chord_prog_20250926_084945_L4_C1_KC_Mmajo_R0.0_24ce03.mid`
   **Output**: `chord_prog_20250926_084945_L4_C1_KC_ionian_R0.0_24ce03.mid`
   **Changes**: Mmajo → ionian, KC remains C

3. **Input**: `chord_prog_20250926_084946_L8_C3_KC_Mmajo_R0.2_aecc94.mid`
   **Output**: `chord_prog_20250926_084946_L8_C3_KC_ionian_R0.2_aecc94.mid`
   **Changes**: Mmajo → ionian, KC remains C

4. **Input**: `chord_prog_20250923_221950_L16_C5_KC_Mlydi_R0.0_45d061.mid`
   **Output**: `chord_prog_20250923_221950_L16_C5_KC_lydian_R0.0_45d061.mid`
   **Changes**: Mlydi → lydian, KC remains C

### Complete Metadata Example

For file: `chord_prog_20250926_084945_L4_C1_KA_aeolian_R0.0_5090d5.mid`

**Normalized Fields**:
```json
{
  "key": "A",
  "mode": "minor",
  "scale_mode": "aeolian",
  "key_confidence": 0.98,
  "tempo_bpm_primary": 120.0,
  "time_signature_primary": {"numerator": 4, "denominator": 4},
  "length_measures": 4.0,
  "length_seconds": 16.0,
  "complexity": 1,
  "randomness": 0.0,
  "creation_date": "2025-09-26T08:49:45Z",
  "generator_version": "v2.1.0",
  "dataset_tier": "tier1",
  "source": "generated",
  "quality_tag": "silver"
}
```

**Embedded MIDI Meta Events**:
- Key Signature (0x59): A minor
- Time Signature (0x58): 4/4
- Tempo (0x51): 120 BPM
- Text: "ChordMaster"
- Text: "v2.1.0"
- Text: "tier1"
- Text: "generated"
- Text: "5090d5"
- Text: "silver"

## Integration Points

### Generation Systems
- [`chord_progression_generator_fixed.py`](chord_progression_generator_fixed.py:1): Update to emit canonical filenames and embedded metadata
- [`chord_progression_generator.py`](chord_progression_generator.py:1): Update to emit canonical filenames and embedded metadata
- [`batch_generator.py`](batch_generator.py:1): Update to emit canonical filenames and embedded metadata

### CLI Integration
- [`chordmaster/cli/tools/batch_cli.py`](chordmaster/cli/tools/batch_cli.py:1): Add validation commands and pre-generation checks

### GUI Validation
- [`chordmaster/gui/components/validation_manager.py`](chordmaster/gui/components/validation_manager.py:1): Add filename and metadata validation

### Plugin Registry
- [`chordmaster/plugins/registry.py`](chordmaster/plugins/registry.py:1): Add metadata validation during plugin registration

---

*This policy ensures generated chord progressions meet quality standards and integrate seamlessly with the ChordMaster ecosystem. All generation systems must implement these standards before extensive production use.*