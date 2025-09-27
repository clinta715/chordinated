# Generated Progressions Metadata Migration Plan

## Purpose and Scope

This migration plan provides a step-by-step process to audit and correct metadata issues in generated chord progressions, ensuring compliance with the [Generated Progressions Metadata Policy](generated_metadata_policy.md). The migration transforms legacy filenames and embedded MIDI metadata to canonical standards while preserving musical content integrity.

**Scope**: All `chord_prog_*.mid` files in workspace root and `archive/` subdirectory that do not already conform to the canonical schema.

**Goals**:
- Convert legacy filename patterns to canonical schema
- Add missing embedded MIDI metadata
- Normalize KEY and SCALEMODE tokens
- Ensure deterministic, repeatable migration
- Provide rollback capabilities

## Inventory Scope

### Target Files

1. **Workspace Root**: All files matching `chord_prog_*.mid` in the project root directory
2. **Archive Directory**: All files matching legacy pattern in `archive/` subdirectory

### Current File Patterns Observed

**Canonical (already compliant)**:
- Files following: `chord_prog_{YYYYMMDD}_{HHMMSS}_L{measures}_C{complexity}_K{KEY}_{SCALEMODE}_R{randomness}_{hash}.mid`

**Legacy (requires migration)**:
- Files with abbreviated tokens: `chord_prog_20250926_084945_L4_C1_KA_Mmino_R0.0_5090d5.mid`
- Files with legacy KEY tokens: `chord_prog_20250923_221950_L16_C5_KC_Mlydi_R0.0_45d061.mid`
- Files with missing embedded metadata

### Estimated Volume

Based on current workspace:
- **Root directory**: ~15-20 files (recent generations)
- **Archive directory**: ~100+ files (accumulated historical generations)

Total estimated: 120-140 files requiring migration.

## Migration Algorithm

The migration process is deterministic and idempotent - running multiple times produces the same result. The algorithm processes each file through sequential steps:

### Step 1: Filename Parsing

Parse legacy filenames using regex pattern:

```
^chord_prog_(?P<date>\d{8})_(?P<time>\d{6})_L(?P<measures>\d+)_C(?P<complexity>\d+)_K(?P<legacy_key>[A-G]#?|Eb|Bb)_(?P<legacy_mode>[a-z]{4,5})_R(?P<randomness>[0-1](\.\d)?)_(?P<claimed_hash>[0-9a-f]{6,8})\.mid$
```

**Captured Groups**:
- `date`: YYYYMMDD (e.g., 20250926)
- `time`: HHMMSS (e.g., 084945)
- `measures`: Integer ≥ 1 (e.g., 4)
- `complexity`: Integer (e.g., 1)
- `legacy_key`: Legacy KEY token (e.g., KA, KC, KEb)
- `legacy_mode`: Legacy mode token (e.g., Mmino, Mmajo)
- `randomness`: Randomness value (e.g., 0.0, 0.5)
- `claimed_hash`: Trailing hash (e.g., 5090d5)

### Step 2: KEY Normalization

Convert legacy KEY tokens to canonical form:

| Legacy Token | Canonical KEY |
|--------------|---------------|
| KC | C |
| KA | A |
| KD | D |
| KE | E |
| KF | F |
| KG | G |
| KEb | Eb |
| KBb | Bb |

**Algorithm**:
1. Identify legacy token from parsed filename
2. Map to canonical KEY using lookup table
3. Apply sharp/flat normalization (Eb remains Eb, Bb remains Bb for now - handled in final form)

### Step 3: SCALEMODE Mapping

Convert legacy mode tokens to canonical SCALEMODE:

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

**Algorithm**:
1. Identify legacy mode token from parsed filename
2. Map to canonical SCALEMODE using lookup table
3. Derive mode (major/minor/Unknown) for manifest alignment

### Step 4: MIDI Metadata Validation and Enhancement

**Read MIDI File**:
1. Parse existing MIDI structure
2. Extract tempo, time signature, key signature if present
3. Compute length_measures and length_seconds from MIDI content
4. Preserve all musical note and control events

**Add Missing Meta Events**:
1. **Key Signature (0x59)**: Set based on KEY and derived mode
   - ionian → Major key signature
   - aeolian → Minor key signature
   - Others → No key signature (Unknown)
2. **Time Signature (0x58)**: Add 4/4 if missing
3. **Tempo (0x51)**: Add 120 BPM if missing
4. **Text Events (0x01)**: Add required metadata texts

**Required Text Events**:
- "ChordMaster"
- Generator version (from filename or default "v1.0.0")
- "tier1"
- "generated"
- File hash (computed)
- Quality tag (default "bronze")

### Step 5: Hash Verification and Recomputation

**Algorithm**:
1. Compute SHA-256 of current MIDI file content
2. Take first 6-8 characters as new hash
3. Compare with claimed hash from filename
4. If mismatch, record remark and use computed hash
5. Update filename with correct hash

### Step 6: Canonical Filename Construction

Construct new filename using canonical schema:

```
chord_prog_{date}_{time}_L{measures}_C{complexity}_K{canonical_key}_{scale_mode}_R{randomness}_{computed_hash}.mid
```

**Collision Handling**:
- If target filename exists, append `_{short_hash2}` where short_hash2 is 4 additional hex characters
- short_hash2 derived from original filename to ensure deterministic collision resolution

### Step 7: Mapping and Reporting

**Generate Outputs**:
1. **Migration Mapping CSV**: `old_filename,new_filename,remarks`
2. **Validation Report**: Summary of changes, errors, and unmigrated files
3. **Dry-run Report**: Preview of all proposed changes

## Execution Plan

### Phase 1: Dry-Run and Validation

**Steps**:
1. **Inventory Collection**: Scan all target directories for chord_prog_*.mid files
2. **Regex Validation**: Test filename parsing against legacy regex
3. **MIDI Validation**: Verify MIDI files are readable and contain musical content
4. **Hash Verification**: Check filename hash against computed hash
5. **Mapping Generation**: Create proposed old→new filename mappings
6. **Report Generation**: Produce detailed dry-run report with:
   - Files successfully parsed
   - Files with parsing errors
   - Hash mismatches detected
   - Proposed filename changes
   - Embedded metadata additions

**Acceptance Gates**:
- ≥95% of files successfully parsed
- No critical MIDI corruption detected
- Mapping CSV generated without conflicts

### Phase 2: Backup Creation

**Backup Strategy**:
1. **Backup Directory**: Create `archive/migration_backup_YYYYMMDD` (using current date)
2. **Full Copy**: Copy all target files to backup directory maintaining relative paths
3. **Verification**: Confirm backup integrity (file count, sizes, hashes)
4. **Documentation**: Record backup location and contents in migration log

### Phase 3: Migration Execution

**Batch Processing**:
1. **Sequential Processing**: Process files one by one to avoid conflicts
2. **Atomic Operations**: For each file:
   - Read and validate MIDI content
   - Add missing embedded metadata
   - Write updated MIDI to temporary file
   - Verify temporary file integrity
   - Rename/move to canonical filename
   - Record success/failure in log

3. **Progress Tracking**: Update progress log after each file
4. **Error Handling**: Continue processing other files if individual file fails
5. **Rollback Triggers**: Stop on critical errors (>5% failure rate)

**Post-Migration Validation**:
1. **File Count Verification**: Confirm all files migrated or accounted for
2. **Hash Integrity**: Verify all new files have correct hashes
3. **MIDI Validity**: Confirm all migrated files remain playable
4. **Metadata Presence**: Verify required embedded metadata added

### Phase 4: Cleanup and Documentation

**Cleanup**:
1. **Temporary Files**: Remove any temporary files created during migration
2. **Old References**: Update any internal references if discovered (none expected)
3. **Log Archival**: Move migration logs to `docs/quality/migration_logs/`

**Documentation Updates**:
1. **Migration Record**: Add entry to project changelog
2. **Updated Inventory**: Generate post-migration file inventory
3. **Success Metrics**: Document migration statistics and outcomes

## Rollback Plan

### Rollback Triggers

**Automatic Rollback**:
- Migration failure rate >10%
- Critical MIDI corruption detected
- Backup verification failure

**Manual Rollback**:
- Significant post-migration issues discovered
- User-initiated rollback request

### Rollback Procedure

**Step 1: Halt Operations**
1. Stop any dependent processes using migrated files
2. Notify team of rollback initiation

**Step 2: Restore from Backup**
1. Locate backup directory `archive/migration_backup_YYYYMMDD`
2. Restore files to original locations using mapping CSV
3. Verify restoration integrity

**Step 3: Revert Metadata Changes**
1. Use mapping CSV to identify reverted filenames
2. Confirm original embedded metadata restored
3. Check MIDI file integrity

**Step 4: Validation and Verification**
1. Confirm all files restored to pre-migration state
2. Test dependent systems with restored files
3. Generate rollback completion report

### Rollback Validation

**Success Criteria**:
- 100% of files restored to original state
- No data loss or corruption
- Dependent systems functioning normally
- Original file hashes match pre-migration state

## Acceptance Criteria

### Migration Success Requirements

1. **Parsing Completeness**:
   - 100% of targeted files successfully parsed with legacy regex
   - Unresolved files documented with specific parsing failure reasons
   - Remediation suggestions provided for failed files

2. **Metadata Compliance**:
   - All migrated files contain required embedded MIDI metadata
   - Key signatures set according to SCALEMODE derivation rules
   - Text events include all required project metadata

3. **Filename Standardization**:
   - All migrated files follow canonical filename schema
   - KEY and SCALEMODE tokens converted correctly
   - Hash suffixes match computed SHA-256 values

4. **Data Integrity**:
   - 100% of migrated files pass MIDI validity checks
   - Musical content preserved (note events, timing, etc.)
   - No data loss during MIDI metadata enhancement

5. **Deterministic Operation**:
   - Multiple migration runs produce identical results
   - Collision resolution is deterministic and repeatable
   - Mapping CSV remains consistent across runs

### Quality Assurance Metrics

- **Pre-migration**: Baseline inventory with file counts, sizes, hashes
- **Post-migration**: Verification of all files migrated successfully
- **Error Rate**: <5% of files requiring manual intervention
- **Hash Accuracy**: 100% of migrated files have correct filename hashes

### Documentation Completeness

- Migration mapping CSV produced and archived
- Detailed execution logs with timestamps
- Error reports with remediation steps
- Rollback procedures tested and documented

## Implementation Integration Points

### CLI Integration (`chordmaster/cli/tools/batch_cli.py`)

**Planned Commands**:
- `chordmaster migrate-metadata --dry-run`: Preview migration changes
- `chordmaster migrate-metadata --execute`: Perform actual migration
- `chordmaster migrate-metadata --rollback`: Execute rollback procedure
- `chordmaster validate-metadata`: Check compliance with policy

### GUI Integration (`chordmaster/gui/components/validation_manager.py`)

**Planned Features**:
- Migration progress visualization
- Pre/post migration file comparison
- Interactive validation reports
- Bulk migration operations

### Plugin Integration (`chordmaster/plugins/registry.py`)

**Planned Checks**:
- Pre-migration validation gates
- Post-migration compliance verification
- Automatic quality tag assignment based on migration results

## Risk Mitigation

### Technical Risks

1. **MIDI Corruption**: Risk of damaging musical content during metadata addition
   - **Mitigation**: Comprehensive pre/post validation, backup requirements

2. **Filename Collisions**: Multiple files resolving to same canonical name
   - **Mitigation**: Deterministic collision resolution with hash suffixes

3. **Hash Mismatches**: Filename hash not matching file content
   - **Mitigation**: Always use computed hash, record discrepancies in remarks

### Operational Risks

1. **Partial Migration**: Some files migrated, others not
   - **Mitigation**: Atomic operations, transaction-like processing

2. **Dependency Impact**: Downstream systems affected during migration
   - **Mitigation**: Dry-run validation, rollback capability

3. **Data Loss**: Backup or migration process corrupts files
   - **Mitigation**: Multiple validation checkpoints, hash verification

---

*This migration plan ensures systematic transformation of generated chord progressions to canonical metadata standards, enabling their use as Tier-1 assets in the ChordMaster ecosystem.*