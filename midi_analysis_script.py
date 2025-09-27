#!/usr/bin/env python3
"""
MIDI Analysis Script for ChordMaster Project

This script processes all MIDI files in the workspace directory, vectorizes them
using the CompositeVectorizer, and stores them in the MidiVectorDatabase.
Includes progress tracking, error handling, and rebuild/incremental options.
"""

import os
import sys
import glob
import time
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from midi_vectorizer import CompositeVectorizer, VectorizationConfig
from midi_vector_database import MidiVectorDatabase


class ProcessingMode(Enum):
    """Processing modes for the database."""
    REBUILD = "rebuild"  # Clear and rebuild database
    INCREMENTAL = "incremental"  # Add new files only


@dataclass
class ProcessingStats:
    """Statistics for the processing operation."""
    total_files: int = 0
    processed_files: int = 0
    failed_files: int = 0
    skipped_files: int = 0
    start_time: float = 0.0
    end_time: float = 0.0

    @property
    def processing_time(self) -> float:
        """Total processing time in seconds."""
        if self.end_time > 0:
            return self.end_time - self.start_time
        return time.time() - self.start_time

    @property
    def success_rate(self) -> float:
        """Success rate as a percentage."""
        if self.total_files == 0:
            return 0.0
        return (self.processed_files / self.total_files) * 100.0


class MidiAnalysisProcessor:
    """Main processor for MIDI analysis and vectorization."""

    def __init__(self,
                 workspace_dir: str = ".",
                 db_dir: str = "./midi_analysis_db",
                 mode: ProcessingMode = ProcessingMode.INCREMENTAL,
                 vectorizer_config: Optional[VectorizationConfig] = None,
                 log_level: str = "INFO"):

        self.workspace_dir = Path(workspace_dir)
        self.db_dir = Path(db_dir)
        self.mode = mode
        self.vectorizer_config = vectorizer_config or VectorizationConfig()

        # Setup logging
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)

        # Initialize components
        self.vectorizer = CompositeVectorizer(self.vectorizer_config)
        self.database = MidiVectorDatabase(
            persist_directory=str(self.db_dir),
            collection_name="midi_analysis_vectors"
        )

        self.stats = ProcessingStats()

    def find_midi_files(self) -> List[Path]:
        """Find all MIDI files in the workspace directory."""
        midi_patterns = ["*.mid", "*.midi"]
        midi_files = []

        for pattern in midi_patterns:
            midi_files.extend(self.workspace_dir.glob(f"**/{pattern}"))

        # Remove duplicates and sort
        midi_files = list(set(midi_files))
        midi_files.sort()

        self.logger.info(f"Found {len(midi_files)} MIDI files in {self.workspace_dir}")
        return midi_files

    def should_process_file(self, midi_file: Path) -> bool:
        """Check if a file should be processed based on the mode."""
        if self.mode == ProcessingMode.REBUILD:
            return True

        # For incremental mode, check if file exists in database
        vector_id = midi_file.stem
        try:
            existing = self.database.retrieve_vector(vector_id)
            return existing is None or existing.get('vector') is None
        except Exception:
            # If we can't check, assume we should process
            return True

    def process_midi_file(self, midi_file: Path) -> bool:
        """Process a single MIDI file."""
        try:
            self.logger.debug(f"Processing: {midi_file}")

            # Vectorize the file
            vector = self.vectorizer.vectorize_midi_file(str(midi_file))

            # Generate vector ID from filename
            vector_id = midi_file.stem

            # Store in database
            success = self.database.store_vector(
                vector_id=vector_id,
                vector=vector,
                filename=midi_file.name
            )

            if success:
                self.logger.debug(f"Successfully processed: {midi_file.name}")
                return True
            else:
                self.logger.error(f"Failed to store vector for: {midi_file.name}")
                return False

        except Exception as e:
            self.logger.error(f"Error processing {midi_file}: {str(e)}")
            return False

    def process_files(self, midi_files: List[Path]) -> ProcessingStats:
        """Process all MIDI files with progress tracking."""
        self.stats = ProcessingStats()
        self.stats.total_files = len(midi_files)
        self.stats.start_time = time.time()

        self.logger.info(f"Starting processing in {self.mode.value} mode")
        self.logger.info(f"Total files to process: {self.stats.total_files}")

        # Clear database if rebuilding
        if self.mode == ProcessingMode.REBUILD:
            self.logger.info("Rebuilding database - clearing existing data")
            self.database.reset_collection()

        processed_count = 0

        for midi_file in midi_files:
            # Check if we should process this file
            if not self.should_process_file(midi_file):
                self.logger.debug(f"Skipping (already exists): {midi_file.name}")
                self.stats.skipped_files += 1
                continue

            # Process the file
            if self.process_midi_file(midi_file):
                self.stats.processed_files += 1
            else:
                self.stats.failed_files += 1

            processed_count += 1

            # Progress reporting
            if processed_count % 10 == 0 or processed_count == len(midi_files):
                progress = (processed_count / len(midi_files)) * 100
                self.logger.info(f"Success rate: {self.stats.success_rate:.1f}%")

        self.stats.end_time = time.time()

        # Log final statistics
        self.log_statistics_fixed()

        return self.stats

    def log_statistics_fixed(self):
        """Log processing statistics."""
        self.logger.info("Processing completed!")
        self.logger.info(f"Total files: {self.stats.total_files}")
        self.logger.info(f"Processed: {self.stats.processed_files}")
        self.logger.info(f"Failed: {self.stats.failed_files}")
        self.logger.info(f"Skipped: {self.stats.skipped_files}")
        self.logger.info(f"Success rate: {self.stats.success_rate:.1f}%")
        self.logger.info(f"Success rate: {self.stats.success_rate:.1f}%")

        # Database statistics
        try:
            db_stats = self.database.get_collection_stats()
            self.logger.info(f"Database vectors: {db_stats.get('total_vectors', 'N/A')}")
        except Exception as e:
            self.logger.error(f"Could not get database stats: {e}")

    def run_analysis(self) -> ProcessingStats:
        """Main analysis function."""
        try:
            self.logger.info("Starting MIDI Analysis Script")
            self.logger.info(f"Workspace: {self.workspace_dir.absolute()}")
            self.logger.info(f"Database: {self.db_dir.absolute()}")
            self.logger.info(f"Mode: {self.mode.value}")

            # Find MIDI files
            midi_files = self.find_midi_files()

            if not midi_files:
                self.logger.warning("No MIDI files found!")
                return self.stats

            # Process files
            return self.process_files(midi_files)

        except KeyboardInterrupt:
            self.logger.info("Processing interrupted by user")
            self.stats.end_time = time.time()
            return self.stats
        except Exception as e:
            self.logger.error(f"Fatal error during analysis: {str(e)}")
            raise


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="MIDI Analysis Script")
    parser.add_argument(
        "--workspace",
        "-w",
        default=".",
        help="Workspace directory containing MIDI files"
    )
    parser.add_argument(
        "--database",
        "-d",
        default="./midi_analysis_db",
        help="Database directory for storing vectors"
    )
    parser.add_argument(
        "--mode",
        "-m",
        choices=["rebuild", "incremental"],
        default="incremental",
        help="Processing mode: rebuild (clear and rebuild) or incremental (add new files only)"
    )
    parser.add_argument(
        "--log-level",
        "-l",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level"
    )
    parser.add_argument(
        "--aggregation",
        choices=["mean", "max", "concat"],
        default="mean",
        help="Vector aggregation method"
    )
    parser.add_argument(
        "--embedding-dim",
        type=int,
        default=32,
        help="Chord embedding dimension"
    )

    args = parser.parse_args()

    # Create vectorizer config
    config = VectorizationConfig(
        aggregation_method=args.aggregation,
        chord_embedding_dim=args.embedding_dim
    )
    # Override default aggregation to 'concat' if using 'mean' with different vector sizes
    if config.aggregation_method == 'mean':
        print("Warning: Using 'concat' instead of 'mean' to handle different vector sizes")
        config.aggregation_method = 'concat'

    # Create processor
    processor = MidiAnalysisProcessor(
        workspace_dir=args.workspace,
        db_dir=args.database,
        mode=ProcessingMode(args.mode),
        vectorizer_config=config,
        log_level=args.log_level
    )

    # Run analysis
    try:
        stats = processor.run_analysis()

        # Exit with appropriate code
        if stats.failed_files > 0:
            sys.exit(1)  # Some files failed
        elif stats.processed_files == 0 and stats.total_files > 0:
            sys.exit(2)  # No files processed (all skipped or failed)
        else:
            sys.exit(0)  # Success

    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()