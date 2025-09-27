# ChordMaster Quality Standards Overview

This document provides a consolidated overview of the quality standards, policies, and ongoing curation guidelines for the ChordMaster project. It cross-links all the key quality documents and explains how they work together to ensure high-quality dataset management and model training.

## Table of Contents

1. [Training Prioritization Policy](#training-prioritization-policy)
2. [Reference Collection Management](#reference-collection-management)
3. [Generated Progressions Metadata Policy](#generated-progressions-metadata-policy)
4. [Benchmark QA Suite](#benchmark-qa-suite)
5. [Data Migration and Curation](#data-migration-and-curation)
6. [Ongoing Curation Guidelines](#ongoing-curation-guidelines)

## Training Prioritization Policy

The [Training Prioritization Policy](./training_prioritization_policy.md) establishes a clear hierarchy for dataset usage in training and evaluation:

- **Tier-0 (Reference Collection)**: Curated, high-quality, consistent; primary training and benchmarking dataset
- **Tier-1 (Generated Progressions)**: Internal outputs; allowed for experimentation; require passing QA gates before inclusion in training or release
- **Tier-2 (External/Unvetted)**: Optional; must undergo full validation and curation steps

This policy ensures that only the highest quality data is used for training, preventing degradation of model performance through poor quality inputs.

## Reference Collection Management

### Profiling and Inventory

The reference collection has been inventoried and profiled using the [Reference Collection Profile](./reference_collection_profile.md) and [Reference Collection Profile JSON](./reference_collection_profile.json). This includes:

- Analysis of 3,620 MIDI files covering keys, tempos, time signatures, and lengths
- Distribution analysis showing dominant patterns (C major, 120 BPM, 4/4 time signature)
- Identification of coverage gaps and diversity metrics

### Canonical Manifest Schema

The [Reference Manifest Schema](./reference_manifest.md) defines the canonical structure for metadata and quality tags:

- JSON Schema v1.0.0 specification with standardized fields
- Quality tagging system (gold/silver/bronze/Unknown)
- Normalized metadata fields for key, mode, tempo, time signature, and length
- Integration with dataset tiering policy

### Manifest Generation

The [Reference Manifest Generator](../../tools/data_quality/generate_reference_manifest.py) creates machine-readable manifests for the reference collection:

- Automated metadata extraction and normalization
- Quality assessment based on key confidence, tempo reliability, and structural completeness
- Export to both JSON and CSV formats for different use cases

## Generated Progressions Metadata Policy

The [Generated Metadata Policy](./generated_metadata_policy.md) and [Migration Plan](./generated_metadata_migration_plan.md) ensure consistency in generated progressions:

### Filename Schema

Standardized filename format:
```
chord_prog_{YYYYMMDD}_{HHMMSS}_L{measures}_C{complexity}_K{KEY}_{SCALEMODE}_R{randomness}_{hash}.mid
```

With canonical mappings for:
- Keys: C, C#, D, D#, E, F, F#, G, G#, A, A#, B (with consistent sharp/flat handling)
- Scale modes: ionian, dorian, phrygian, lydian, mixolydian, aeolian, locrian, harmonic_minor, melodic_minor

### Embedded Metadata Requirements

All generated progressions must include:
- Key Signature (0x59) meta events
- Time Signature (0x58) meta events
- Tempo (0x51) meta events
- Text meta events for project identification and quality tagging

### Migration Utility

The [Migration Utility](../../tools/data_quality/migrate_generated_metadata.py) ensures all existing generated progressions are brought up to the new standard:

- Automated filename normalization
- Embedded metadata correction
- Backward compatibility preservation
- Dry-run and apply modes with backup creation

## Benchmark QA Suite

The [Benchmark QA Suite](./benchmark_qa_suite.md) provides quantitative evaluation of dataset quality:

### Key Metrics

1. **Key Detection Accuracy**: ≥95% against Tier-0 reference
2. **Mode Classification Accuracy**: ≥90%
3. **Chord Labeling Agreement**: ≥90%
4. **Metadata Parsing Reliability**: 100%
5. **Chord Progression Plausibility**: ≥85%

### Implementation

The QA suite is implemented in [benchmark_qa_suite.py](../../tools/data_quality/benchmark_qa_suite.py) and provides:

- Automated evaluation of datasets against reference standards
- Detailed reporting with pass/fail status for each metric
- Quality tier assignment (gold/silver/bronze/Unknown)
- Integration with training prioritization policy

### CLI Integration

The QA suite is integrated with the batch processing CLI through a new `validate` operation:

```bash
# Validate a dataset against reference manifest
python -m chordmaster.cli.tools.batch_cli --operation validate \
  --input-files path/to/dataset/*.mid \
  --reference-manifest ./docs/quality/reference_manifest.json \
  --output-directory ./validation_results
```

### GUI Integration

The QA suite is integrated with the GUI validation manager, providing real-time quality feedback in the interface.

## Data Migration and Curation

### Migration Process

The migration process follows the [Generated Metadata Migration Plan](./generated_metadata_migration_plan.md):

1. **Inventory Phase**: Discovery of all legacy generated progressions
2. **Analysis Phase**: Parsing of legacy filenames and metadata
3. **Transformation Phase**: Conversion to canonical schema
4. **Validation Phase**: Quality checking of migrated files
5. **Application Phase**: Actual renaming and metadata embedding

### Quality Gates

Quality gates are enforced at multiple points:

- **Pre-processing**: All Tier-1 datasets must pass QA validation
- **During processing**: Continuous monitoring of quality metrics
- **Post-processing**: Final validation before dataset promotion

## Ongoing Curation Guidelines

### Reference Collection Maintenance

1. **Regular Profiling**: Monthly analysis of reference collection diversity
2. **Gap Identification**: Quarterly review of coverage gaps and remediation plans
3. **Quality Auditing**: Annual comprehensive quality audit of reference files
4. **Expansion Planning**: Strategic planning for reference collection growth

### Generated Progressions Curation

1. **Automated Validation**: Continuous validation of newly generated progressions
2. **Quality Monitoring**: Tracking of quality metrics across generations
3. **Threshold Adjustment**: Periodic review and adjustment of quality thresholds
4. **Curation Workflows**: Standardized workflows for promoting Tier-1 to Tier-0

### Integration Points

The quality standards are enforced at key integration points:

- **CLI Tools**: Batch processing with built-in quality gates
- **GUI Components**: Real-time validation in user interface
- **Plugin Registry**: Quality checks during plugin loading
- **Training Pipelines**: Pre-training validation of datasets

## Conclusion

This consolidated quality framework ensures that ChordMaster maintains high standards for dataset quality while enabling efficient curation and expansion. The tiered approach, combined with automated validation and clear policies, provides a robust foundation for continued development and improvement of the project.