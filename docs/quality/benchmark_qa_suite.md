# Benchmark QA Suite Specification

## Purpose and Scope

This specification defines the Benchmark QA Suite, a comprehensive quality assurance framework that establishes Tier-0 reference collection as the gold standard for evaluating generated (Tier-1) and external (Tier-2) datasets in the ChordMaster project. The suite serves as the gatekeeper for dataset promotion and usage in training, validation, and production workflows.

### Alignment with Training Prioritization Policy

The Benchmark QA Suite directly implements the [Training Prioritization Policy](training_prioritization_policy.md), which designates the reference collection (`reference_midis/`) as Tier-0 with verified key signatures, chord progressions, consistent tempo markings, and time signatures. Generated progressions (Tier-1) and external datasets (Tier-2) must pass all benchmark thresholds before inclusion in extensive training or release activities.

### Scope and Objectives

The suite evaluates datasets against five core dimensions:
- Key Detection Accuracy
- Mode Classification Accuracy
- Chord Labeling Agreement
- Metadata Parsing Reliability
- Chord Progression Plausibility

Success criteria are defined with minimum, target, and critical thresholds, ensuring that only high-quality datasets advance through the quality tiers. The suite is designed for automation while supporting human-in-the-loop validation for edge cases.

### Dataset Tiers and Gates

- **Tier-0 (Reference)**: Gold standard, used for benchmarking only
- **Tier-1 (Generated)**: Must pass all thresholds for promotion to training usage
- **Tier-2 (External)**: Requires full validation and curation before any use

## Metrics and Thresholds

The suite defines precise, measurable tests with explicit thresholds for each benchmark dimension. All metrics are computed against Tier-0 reference data with confidence intervals and statistical significance testing.

### 1. Key Detection Accuracy

**Definition**: Percentage of correctly identified musical keys against Tier-0 ground truth.

**Target Threshold**: ≥95%

**Minimum Threshold**: 90%

**Critical Threshold**: 98%

**Measurement Method**:
- Pitch-class histogram analysis using Krumhansl-Schmuckler algorithm
- Correlation coefficient comparison with reference keys
- Confidence scoring with 1.15 ratio threshold for reliability

**True Positive Cases**:
- Exact key match (C major detected as C)
- Enharmonic equivalents treated as correct (C# = Db, but normalized to sharp notation)

**False Cases**:
- Wrong key identification
- Unknown/ambiguous results (counted as failures unless confidence <0.15)

**Ambiguity Handling**:
- Modal keys (e.g., C dorian vs C minor) resolved by mode detection
- Low-confidence detections (<1.15 ratio) marked as Unknown

### 2. Mode Classification Accuracy

**Definition**: Correct identification of major/minor and modal variants.

**Target Threshold**: ≥90%

**Minimum Threshold**: 85%

**Critical Threshold**: 95%

**Measurement Method**:
- Combined key-mode histogram analysis
- Reference to established modal patterns in Tier-0 collection
- Confidence scoring for mode-specific features

**True Cases**:
- Major → ionian
- Minor → aeolian
- Modal variants (dorian, mixolydian, etc.) correctly classified

**False Cases**:
- Major classified as minor
- Modal confusion (lydian classified as major)

**Mode Categories**:
- Diatonic: major, minor, dorian, phrygian, lydian, mixolydian, locrian
- Compound: harmonic_minor, melodic_minor

### 3. Chord Labeling Agreement

**Definition**: Chord symbol accuracy and consistency against Tier-0 annotations.

**Target Threshold**: ≥90% agreement

**Minimum Threshold**: 85%

**Critical Threshold**: 95%

**Measurement Method**:
- Symbol-by-symbol comparison with reference chord labels
- Functional equivalence scoring (Cm7 = C-7)
- Tolerance for acceptable variations (add9 vs maj9)

**Agreement Types**:
- Exact match: Cmaj7 = Cmaj7
- Functional equivalent: Cm7b5 = Cø7
- Roman numeral agreement: I vs i (normalized)

**Acceptable Ambiguities**:
- Inversions (C/G vs C)
- Extensions with same function (Cm9 vs Cm7)
- Voice-leading equivalent progressions

### 4. Metadata Parsing Reliability

**Definition**: Complete and accurate extraction of musical metadata.

**Target Threshold**: 100% success rate

**Minimum Threshold**: 95%

**Critical Threshold**: 100%

**Measurement Method**:
- Validation of required MIDI meta events
- Cross-verification against file content
- Length computation accuracy

**Required Meta Events**:
- Tempo (0x51): Primary tempo in BPM
- Time Signature (0x58): Primary meter
- Key Signature (0x59): Key and mode
- Length calculations: measures and seconds

**Parsing Errors**:
- Missing required events
- Incorrect tempo extraction
- Wrong time signature interpretation
- Length computation discrepancies

### 5. Chord Progression Plausibility

**Definition**: Musical coherence and stylistic appropriateness.

**Target Threshold**: ≥85% plausibility score

**Minimum Threshold**: 80%

**Critical Threshold**: 90%

**Measurement Method**:
- Rule-based heuristics evaluation
- Markov chain transition probability analysis
- Voice-leading constraint validation
- Harmonic function sequence verification

**Plausibility Rules**:
- Cadence presence (authentic, plagal, deceptive)
- Voice-leading smoothness (no parallel fifths/octaves)
- Chord function progression (tonic → dominant → tonic)
- Modal consistency within progression

**Scoring Method**:
- Weighted sum of rule violations
- Human-in-the-loop sampling for borderline cases
- Style-specific rule sets (pop, jazz, classical)

**Human Review Protocol**:
- 50 samples per evaluation bucket
- Expert music theory validation
- Inter-rater reliability scoring

## Datasets and Splits

### Gold Standard Dataset

**Source**: Tier-0 reference collection defined by [reference_manifest.md](reference_manifest.md) (or temporarily by [reference_collection_profile.json](reference_collection_profile.json) until manifest generation).

**Characteristics**:
- 3,620 MIDI files analyzed
- Keys: C major (44.5%), Unknown (51%), B minor (1.4%), etc.
- Tempos: Uniform 120 BPM
- Time signatures: 4/4 only
- Lengths: 1-4 measures (51%), 5-8 (7%), longer variations

### Evaluation Splits

**Validation-Only Approach**: Use full Tier-0 collection for validation, separate training data for model development.

**Stratification Strategy**:
- **Key Distribution**: Ensure representation across all keys in profile
- **Mode Coverage**: Balance major/minor/modal distributions
- **Tempo Buckets**: Include planned expansion beyond current 120 BPM
- **Time Signatures**: Support compound meters (6/8, 9/8, 12/8)
- **Length Diversity**: Proportional sampling from measure buckets

**Minimum Sample Requirements**:
- 100+ files per evaluation run
- Stratified sampling maintaining profile distributions
- Confidence interval computation for threshold validation

## Test Procedures

### Input Normalization

**Schema Alignment**: All inputs normalized to [reference_manifest.md](reference_manifest.md) field definitions.

**Preprocessing Steps**:
1. Parse MIDI files to extract metadata
2. Apply key/mode normalization rules
3. Compute derived fields (lengths, confidence scores)
4. Validate against JSON schema requirements

### Algorithmic Steps

#### Key/Mode Evaluation

1. **Pitch-Class Analysis**: Generate 12-bin histogram from note events
2. **Correlation Computation**: Compare against Krumhansl-Schmuckler profiles
3. **Confidence Scoring**: Calculate correlation ratio
4. **Threshold Application**: Accept if ratio ≥1.15, else mark Unknown
5. **Mode Refinement**: Apply mode-specific profile adjustments

#### Chord Labeling Comparison

1. **Chord Extraction**: Infer chords from MIDI note patterns
2. **Symbol Generation**: Convert to chord symbols (Cmaj7, Dm, etc.)
3. **Reference Matching**: Compare against Tier-0 annotations
4. **Agreement Scoring**: Exact match = 1.0, functional equivalent = 0.8, no match = 0.0
5. **Aggregate Calculation**: Mean agreement across progression

#### Metadata Validation

1. **Event Parsing**: Extract meta events from MIDI tracks
2. **Presence Check**: Verify required events (tempo, time sig, key sig)
3. **Correctness Validation**: Cross-check values against expected ranges
4. **Length Computation**: Calculate measures from PPQ and events
5. **Hash Verification**: Confirm file integrity

#### Plausibility Assessment

1. **Rule-Based Scoring**: Apply harmonic constraints
2. **Transition Analysis**: Evaluate chord movement probabilities
3. **Voice-Leading Check**: Assess contrapuntal validity
4. **Style Consistency**: Compare against genre expectations
5. **Human Sampling**: Flag uncertain cases for expert review

### Confidence Handling

**Unknown Value Policy**:
- Key: Unknown if confidence <1.15 ratio
- Mode: Unknown if modal classification uncertain
- Chord Labels: Unknown if extraction fails
- Metadata: Fail if required fields missing

**Scoring Impact**:
- Unknown keys/modes count as test failures
- Partial extractions receive proportional scores
- Confidence weights applied to final metrics

## Acceptance Thresholds and Gating Rules

### Pass/Fail Criteria

**Tier-1 Promotion Gates**:
- **Gold**: All metrics ≥110% of target thresholds
- **Silver**: All metrics ≥100% of target thresholds
- **Bronze**: All metrics ≥85% of minimum thresholds

**Aggregation Rules**:
- Minimum sample size: 100 files
- 95% confidence intervals computed
- Statistical significance testing (p < 0.05)

**Re-test Requirements**:
- Quarterly for stable pipelines
- After any algorithm changes
- When new reference data added

### Quality Tag Mapping

**Promotion/Demotion Rules**:
- Gold → Full training inclusion
- Silver → Limited training, full benchmarking
- Bronze → Experimental use only
- Fail → Reject from training workflows

**Escalation Process**:
- Automatic quality tag assignment
- Human review for borderline cases
- Appeal process for disputed results

## Reproducibility and Reporting

### Standard Report Artifacts

**Markdown Summary**:
- Executive summary with pass/fail status
- Detailed metrics breakdown
- Confidence intervals and statistical significance
- Recommendations for improvement

**JSON Report Structure**:
```json
{
  "suite_version": "1.0.0",
  "evaluation_timestamp": "2025-09-26T16:00:00Z",
  "dataset_info": {
    "tier": "tier1",
    "file_count": 150,
    "source": "generated"
  },
  "metrics": {
    "key_accuracy": 0.96,
    "mode_accuracy": 0.92,
    "chord_agreement": 0.89,
    "metadata_reliability": 1.0,
    "plausibility": 0.87
  },
  "thresholds": {
    "gold": true,
    "silver": true,
    "bronze": true
  },
  "recommendations": ["Consider modal training data expansion"]
}
```

### Versioning Strategy

**Suite Versioning**: Semantic versioning (MAJOR.MINOR.PATCH)
- Major: Breaking changes to metrics/thresholds
- Minor: New metrics or refinements
- Patch: Bug fixes, documentation updates

**Linkage to Manifest Version**:
- Suite v1.x.x compatible with manifest v1.x.x
- Version synchronization required for compatibility
- Changelog tracking for both components

### Deterministic Execution

**Seeded Sampling**: Fixed random seeds for reproducible splits
**Pipeline Determinism**: Identical inputs produce identical outputs
**Version Pinning**: All dependencies version-locked

## Integration Hooks (Planning Notes)

### CLI Runner Outlines

**Command Structure** (`chordmaster/cli/tools/batch_cli.py`):
- `chordmaster benchmark run --dataset <path> --gold-standard <manifest> --output <report>`
- `chordmaster benchmark validate --input <manifest> --thresholds <config>`
- `chordmaster benchmark report --evaluation <json> --format markdown`

### GUI Gating and Visualization

**Validation Manager Integration** (`chordmaster/gui/components/validation_manager.py`):
- Pre-upload benchmark validation
- Real-time quality scoring
- Visual threshold indicators

**UI Schema Components**:
- Benchmark result displays (`ui_schemas.json`)
- Parameter validation controls (`parameter_schemas.json`)
- Layout for QA dashboards (`layout_schemas.json`)

### Plugin Lifecycle Checks

**Registry Integration** (`chordmaster/plugins/registry.py`):
- Pre-registration QA validation
- Quality gate enforcement
- Automated tag assignment

## How to Apply

### Preparation Checklist
- [ ] Prepare input dataset in manifest format (JSON/CSV per reference_manifest.md)
- [ ] Ensure Tier-0 reference manifest is available and current
- [ ] Verify benchmark suite installation and dependencies
- [ ] Set up output directories for reports and artifacts

### Execution Steps
- [ ] Run benchmark evaluation: `chordmaster benchmark run --dataset input.json --gold-standard reference.json`
- [ ] Review generated reports for pass/fail status
- [ ] Check confidence intervals and statistical significance
- [ ] Validate against policy thresholds

### Approval Criteria
- [ ] All target thresholds met for intended quality tier
- [ ] Statistical significance achieved (p < 0.05)
- [ ] No critical failures in metadata parsing
- [ ] Human review completed for flagged cases

### Periodic Re-benchmarking Schedule
- [ ] Monthly sampling for active datasets
- [ ] After model/pipeline changes
- [ ] When reference collection expands
- [ ] Before major training runs

---

This Benchmark QA Suite specification provides the authoritative framework for quality assurance in ChordMaster, ensuring that all datasets meet established standards before use in production workflows. The suite is designed for automation while maintaining flexibility for human oversight and continuous improvement.