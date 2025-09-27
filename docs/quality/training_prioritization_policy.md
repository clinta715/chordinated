# Training Prioritization Policy

## Purpose and Scope

This policy establishes the canonical framework for dataset management, quality assurance, and training prioritization within the ChordMaster project. The reference collection in `reference_midis/` is designated as Tier-0 (gold standard) for all chord analysis training and benchmarking activities.

**Scope**: This policy applies to all MIDI datasets used for training, validation, testing, and benchmarking of chord progression generation and analysis systems. Generated chord progressions and external datasets are considered secondary and must meet established benchmarks before large-scale use in production systems.

## Dataset Tiering System

### Tier-0 (Reference Midis)
- **Definition**: Curated, high-quality, professionally produced MIDI files with verified musical accuracy and consistent metadata.
- **Location**: `reference_midis/` directory
- **Characteristics**:
  - Verified key signatures and chord progressions
  - Consistent tempo markings and time signatures
  - Professional production quality
  - Comprehensive metadata coverage
- **Usage**: Primary source for training, validation, and benchmarking
- **Examples**:
  - `94 BPM - DESGRACIADA- C# MENOR.mid`
  - `90 BPM - BEBESITA - E MENOR.mid`
  - `94 BPM -ARCA- C MENOR.mid`

### Tier-1 (Generated Progressions)
- **Definition**: Internally generated chord progressions and MIDI outputs from ChordMaster systems.
- **Characteristics**:
  - Algorithmically generated content
  - Experimental or developmental outputs
  - Variable quality requiring validation
- **Usage**: Allowed for experimentation, development, and small-scale testing
- **Requirements**: Must pass QA gates before inclusion in training or release
- **Examples**:
  - `chord_prog_20250926_084945_L4_C1_KC_Mmajo_R0.0_5090d5.mid`
  - `chord_prog_20250926_084946_L8_C3_KA_Mmino_R0.3_6e8e12.mid`

### Tier-2 (External/Unvetted)
- **Definition**: External datasets, unverified MIDI collections, or third-party sources not yet validated.
- **Characteristics**:
  - Unknown or unverified quality
  - Potential metadata inconsistencies
  - May contain errors or inaccuracies
- **Usage**: Optional supplemental material only
- **Requirements**: Must undergo full validation and curation before any use

## Benchmark QA Usage

The reference collection serves as the gold standard for accuracy, consistency, and musical validity across all ChordMaster systems.

### Benchmark Dimensions

#### 1. Key Detection Accuracy
- **Metric**: Percentage of correctly identified keys against Tier-0 reference
- **Target**: ≥95% accuracy
- **Measurement**: Automated comparison against known key signatures in reference collection
- **Example**: Generated progression `KC_Mmajo` must match C major key signature within 95% confidence

#### 2. Mode Classification
- **Metric**: Correct identification of major/minor and modal variants
- **Target**: ≥90% accuracy for mode detection
- **Measurement**: Comparison against reference collection modal patterns
- **Example**: `Mmino` vs `Mmajo` classification must match reference standards

#### 3. Chord Labeling Agreement
- **Metric**: Chord symbol accuracy and consistency
- **Target**: ≥90% chord label agreement with Tier-0
- **Measurement**: Symbol-by-symbol comparison with reference annotations
- **Example**: Generated C-F-G-Am progression must match established harmonic patterns

#### 4. Metadata Parsing Reliability
- **Metric**: Complete and accurate extraction of musical metadata
- **Target**: 100% metadata parsing success rate
- **Measurement**: BPM, time signature, and structural metadata verification
- **Example**: Tempo extraction must be consistent (e.g., 94 BPM detection accuracy)

#### 5. Chord Progression Plausibility
- **Metric**: Musical coherence and stylistic appropriateness
- **Target**: ≥85% plausibility score against reference patterns
- **Measurement**: Markov chain transition probability analysis
- **Example**: Progression follows established voice leading and harmonic principles

### Benchmark Thresholds

| Dimension | Minimum Threshold | Target Threshold | Critical Threshold |
|-----------|------------------|------------------|-------------------|
| Key Detection | 90% | 95% | 98% |
| Mode Classification | 85% | 90% | 95% |
| Chord Labeling | 85% | 90% | 95% |
| Metadata Parsing | 95% | 100% | 100% |
| Progression Plausibility | 80% | 85% | 90% |

### Periodic Re-benchmarking Requirements

- **Model Changes**: Full re-benchmarking required when core algorithms are modified
- **Pipeline Updates**: Metadata parsing and key detection benchmarks must be re-run
- **Monthly Reviews**: Random sampling of Tier-1 outputs against Tier-0 standards
- **Version Control**: All benchmark results tracked with model versions

## Gating Rules for Generated Progressions

### Extensive Use Restrictions

Generated datasets (Tier-1) are prohibited from extensive use in the following scenarios unless they pass all benchmark thresholds:

1. **Training Data Inclusion**: No Tier-1 data may be added to training sets without passing QA gates
2. **Production Release**: Generated progressions cannot be released without validation
3. **GUI Promotion**: User-facing features cannot promote unvalidated generated content
4. **Batch Processing**: Large-scale generation requires prior validation

### Metadata Completeness Requirements

All generated progressions must include normalized metadata:

#### Required Fields
- **key**: Musical key (e.g., KC, KA, KD, KC#, KF#)
- **mode**: Musical mode (e.g., Mmajo, Mmino, Mlydi, Mdori)
- **tempo**: BPM value (e.g., 94, 120, 140)
- **time_signature**: Time signature (e.g., 4/4, 3/4, 6/8)
- **style/genre**: Musical style classification
- **length_measures**: Progression length in measures
- **source_quality**: Quality tier designation
- **dataset_tier**: Tier classification (0, 1, or 2)
- **creation_date**: ISO format timestamp
- **generator_version**: Version of generation system
- **benchmark_scores**: JSON object with benchmark results

### Naming Schema Compliance

#### Canonical Format
```
chord_prog_YYYYMMDD_HHMMSS_L{length}_C{complexity}_K{key}_M{mode}_R{randomness}_{hash}.mid
```

#### Schema Elements
- **Prefix**: `chord_prog_` (fixed)
- **Timestamp**: `YYYYMMDD_HHMMSS` (ISO format)
- **Length**: `L{number}` (e.g., L4, L8, L16, L32)
- **Complexity**: `C{number}` (e.g., C1, C3, C5)
- **Key**: `K{root}` (e.g., KC, KC#, KD, KF#)
- **Mode**: `M{mode}` (e.g., Mmajo, Mmino, Mlydi)
- **Randomness**: `R{decimal}` (e.g., R0.0, R0.5)
- **Hash**: 6-character alphanumeric suffix

#### Examples
```
chord_prog_20250926_084945_L4_C1_KC_Mmajo_R0.0_5090d5.mid
chord_prog_20250926_084946_L8_C3_KA_Mmino_R0.3_6e8e12.mid
chord_prog_20250926_084947_L12_C5_KBb_Mmajo_R0.2_ad4e63.mid
```

### Embedded Metadata Consistency

All MIDI files must contain embedded metadata matching the filename schema:
- Key signature embedded in MIDI events
- Tempo information in MIDI meta events
- Time signature in MIDI header
- Consistent naming in file info chunks

### Migration Path from Tier-1 to Tier-0

#### Promotion Requirements
Tier-1 datasets may be considered for Tier-0 promotion only under exceptional circumstances:

1. **Exceptional Quality**: Must exceed Tier-0 benchmarks by 10%+
2. **Professional Validation**: Third-party musical expert review required
3. **Consistency**: Must demonstrate superior consistency across multiple generations
4. **Documentation**: Complete provenance and validation documentation required

#### Migration Process
1. **Nomination**: Dataset nominated for promotion review
2. **Benchmarking**: Full Tier-0 benchmark suite execution
3. **Expert Review**: Professional music theory analysis
4. **Committee Approval**: Cross-functional team validation
5. **Gradual Integration**: Phased inclusion in Tier-0 collection

**Note**: Promotion from Tier-1 to Tier-0 is extremely rare and requires consensus approval.

## Metadata Schema Alignment

### Normative Field Definitions

#### Core Musical Metadata
```json
{
  "key": "KC",
  "mode": "Mmajo",
  "tempo": 94,
  "time_signature": "4/4",
  "style_genre": "Latin Trap",
  "length_measures": 8,
  "source_quality": "professional",
  "dataset_tier": 0
}
```

#### Generation Metadata
```json
{
  "creation_date": "2025-09-26T08:49:45",
  "generator_version": "v2.1.0",
  "benchmark_scores": {
    "key_detection_accuracy": 0.98,
    "mode_classification": 0.95,
    "chord_labeling_agreement": 0.92,
    "metadata_parsing_reliability": 1.0,
    "progression_plausibility": 0.88
  }
}
```

#### Quality Assurance Metadata
```json
{
  "validation_status": "verified",
  "validation_date": "2025-09-26T10:30:00",
  "validator_version": "v1.2.0",
  "quality_score": 0.95,
  "notes": "Validated against reference collection"
}
```

### Canonical Naming Schema

#### Key Abbreviations
- **KC**: C major/natural minor
- **KC#**: C# major/natural minor
- **KD**: D major/natural minor
- **KD#**: D# major/natural minor
- **KE**: E major/natural minor
- **KF**: F major/natural minor
- **KF#**: F# major/natural minor
- **KG**: G major/natural minor
- **KG#**: G# major/natural minor
- **KA**: A major/natural minor
- **KA#**: A# major/natural minor
- **KB**: B major/natural minor

#### Mode Abbreviations
- **Mmajo**: Major mode
- **Mmino**: Minor mode
- **Mlydi**: Lydian mode
- **Mdori**: Dorian mode
- **Mphry**: Phrygian mode
- **Mmixo**: Mixolydian mode
- **Mlocr**: Locrian mode
- **Mharm**: Harmonic minor
- **Mmelo**: Melodic minor

## Integration Hooks (Planning Notes)

### CLI Gating and Commands
- **Location**: `chordmaster/cli/tools/batch_cli.py`
- **Planned Enforcement**:
  - Pre-generation validation checks
  - Post-generation benchmark execution
  - Tier-based output filtering
  - Metadata validation before storage

### GUI Gating and Validation
- **Schema-Driven Constraints**:
  - `chordmaster/gui/config/ui_schemas.json`: UI validation rules
  - `chordmaster/gui/config/parameter_schemas.json`: Parameter validation
  - `chordmaster/gui/config/layout_schemas.json`: Layout constraints
  - `chordmaster/gui/config/component_schemas.json`: Component behavior
- **Validation Components**:
  - `chordmaster/gui/components/validation_manager.py`: Core validation logic
  - `chordmaster/gui/components/parameter_controls.py`: Parameter enforcement

### Plugin Lifecycle Checks
- **Location**: `chordmaster/plugins/registry.py`
- **Planned Checks**:
  - Registration-time tier validation
  - Pre-flight benchmark verification
  - Plugin output quality gates
  - Cross-plugin consistency validation

### Documentation Integration
- **Cross-links**: Add policy summary section to `docs/developer_guide.md`
- **Implementation Tracking**: Reference policy in all dataset-related documentation
- **Training Materials**: Include policy awareness in developer onboarding

## Acceptance Criteria

### Document Requirements
- [x] Policy document exists at `docs/quality/training_prioritization_policy.md`
- [x] All required sections included with clear, actionable definitions
- [x] Example thresholds, gating rules, and migration notes provided
- [x] Current file naming examples used to ground policy in reality
- [x] Comprehensive metadata schema definitions included

### Quality Standards
- [x] Clear distinction between Tier-0, Tier-1, and Tier-2 datasets
- [x] Measurable benchmark thresholds established
- [x] Practical gating rules for generated progressions defined
- [x] Realistic migration path from Tier-1 to Tier-0 outlined
- [x] Integration points clearly identified for future implementation

### Implementation Readiness
- [x] Ready to be referenced by other tasks
- [x] No code changes made in this subtask (documentation only)
- [x] Future implementation sections clearly marked as planning notes
- [x] Cross-references to existing files and components included

## How to Apply (Maintainer Checklist)

### For New Dataset Integration
- [ ] Verify dataset tier classification
- [ ] Run benchmark suite against Tier-0 reference
- [ ] Validate metadata completeness and consistency
- [ ] Apply appropriate naming schema
- [ ] Document validation results and methodology

### For Generated Progression Review
- [ ] Check benchmark scores against thresholds
- [ ] Verify metadata normalization
- [ ] Confirm naming schema compliance
- [ ] Validate embedded MIDI metadata
- [ ] Document any exceptions or special cases

### For Quality Assurance Reviews
- [ ] Review benchmark performance trends
- [ ] Assess metadata quality and completeness
- [ ] Evaluate naming consistency across collections
- [ ] Check integration point compliance
- [ ] Update policy as needed based on findings

## Future Implementation

This policy document provides the foundation for future enforcement mechanisms:

### Phase 1: Monitoring and Reporting
- Implement benchmark tracking and reporting
- Add metadata validation to generation pipeline
- Create naming schema validation utilities

### Phase 2: Automated Enforcement
- Integrate gating rules into CLI tools
- Add validation to GUI components
- Implement plugin lifecycle checks

### Phase 3: Advanced Quality Assurance
- Machine learning-based quality scoring
- Automated Tier-0 promotion evaluation
- Cross-system consistency validation

---

*This policy establishes the canonical framework for dataset quality management in ChordMaster. All team members should familiarize themselves with these guidelines to ensure consistent quality across all musical outputs.*