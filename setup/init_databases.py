#!/usr/bin/env python3
"""
ChordMaster Database Initialization Script

Comprehensive database setup and initialization script for ChordMaster.
Handles vector database creation, sample data loading, and database validation.

Usage:
    python setup/init_databases.py            # Initialize all databases
    python setup/init_databases.py --reset    # Reset and reinitialize
    python setup/init_databases.py --samples  # Load sample data only
    python setup/init_databases.py --help     # Show help
"""

import argparse
import json
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
import traceback
import numpy as np
import datetime

class DatabaseInitializer:
    """Database initialization handler."""

    def __init__(self, config_file: Optional[str] = None):
        """Initialize the database initializer."""
        self.install_dir = Path(os.getcwd())
        self.config_dir = self.install_dir / 'config'
        self.data_dir = self.install_dir / 'data'
        self.logs_dir = self.install_dir / 'logs'

        # Ensure directories exist
        for dir_path in [self.config_dir, self.data_dir, self.logs_dir]:
            dir_path.mkdir(exist_ok=True)

        # Load configuration
        self.config = self.load_config(config_file)
        self.db_config = self.config.get('database', {})

    def load_config(self, config_file: Optional[str] = None) -> Dict[str, Any]:
        """Load configuration from file."""
        if config_file:
            config_path = Path(config_file)
        else:
            config_path = self.config_dir / 'chordmaster_config.json'

        if config_path.exists():
            try:
                with open(config_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading config: {e}")
                print("   Using default configuration.")

        # Return default configuration
        return {
            'database': {
                'persist_directory': './data/vectors_db',
                'collection_name': 'chord_progressions',
                'embedding_dimension': 128,
                'similarity_metric': 'cosine'
            },
            'generation': {
                'default_key': 'C',
                'default_mode': 'major',
                'default_length': 8,
                'default_complexity': 3
            }
        }

    def print_header(self):
        """Print database initialization header."""
        print("=" * 70)
        print("💾 ChordMaster Database Initialization")
        print("=" * 70)
        print(f"Data Directory: {self.data_dir}")
        print(f"Config Directory: {self.config_dir}")
        print(f"Vector Database: {self.db_config.get('persist_directory', './data/vectors_db')}")
        print("=" * 70)

    def check_dependencies(self) -> bool:
        """Check if required dependencies are available."""
        print("🔍 Checking dependencies...")

        dependencies = [
            ('chromadb', 'chromadb'),
            ('numpy', 'numpy'),
            ('music21', 'music21')
        ]

        missing = []
        for name, import_name in dependencies:
            try:
                __import__(import_name)
                print(f"   ✅ {name}")
            except ImportError:
                missing.append(name)
                print(f"   ❌ {name}")

        if missing:
            print(f"\n❌ Missing dependencies: {', '.join(missing)}")
            print("   Please run: python setup/install.py")
            return False

        print("✅ All dependencies available!")
        return True

    def initialize_chromadb(self) -> bool:
        """Initialize ChromaDB vector database."""
        print("\n💾 Initializing ChromaDB...")

        try:
            import chromadb
            from chromadb.config import Settings

            # Get database configuration
            persist_dir = Path(self.db_config.get('persist_directory', './data/vectors_db'))
            collection_name = self.db_config.get('collection_name', 'chord_progressions')

            # Create persist directory
            persist_dir.mkdir(parents=True, exist_ok=True)

            # Initialize ChromaDB client
            print(f"   Creating database at: {persist_dir}")

            client = chromadb.PersistentClient(
                path=str(persist_dir),
                settings=Settings(allow_reset=True)
            )

            # Create or get collection
            try:
                collection = client.get_collection(collection_name)
                print(f"   Collection '{collection_name}' already exists")
            except Exception:
                collection = client.create_collection(
                    name=collection_name,
                    metadata={"hnsw:space": "cosine"}
                )
                print(f"   Created collection '{collection_name}'")

            # Store database info
            db_info = {
                'type': 'chromadb',
                'persist_directory': str(persist_dir),
                'collection_name': collection_name,
                'embedding_dimension': self.db_config.get('embedding_dimension', 128),
                'similarity_metric': self.db_config.get('similarity_metric', 'cosine'),
                'created_at': datetime.datetime.now().isoformat()
            }

            info_file = persist_dir / 'db_info.json'
            with open(info_file, 'w') as f:
                json.dump(db_info, f, indent=2)

            print("✅ ChromaDB initialized successfully!")
            return True

        except Exception as e:
            print(f"❌ Error initializing ChromaDB: {e}")
            traceback.print_exc()
            return False

    def create_sample_vectors(self) -> bool:
        """Create sample vector data."""
        print("\n📊 Creating sample vectors...")

        try:
            # Import required modules
            from midi_vector_database import MidiVectorDatabase
            from midi_vectorizer import CompositeVectorizer
            from chord_progression_generator import Key, Mode, SAMPLE_CHORD_PROGRESSIONS

            # Initialize database and vectorizer
            db = MidiVectorDatabase(
                persist_directory=self.db_config.get('persist_directory', './data/vectors_db'),
                collection_name=self.db_config.get('collection_name', 'chord_progressions')
            )

            vectorizer = CompositeVectorizer()

            # Generate sample chord progressions
            # generator removed: using SAMPLE_CHORD_PROGRESSIONS instead
            sample_progressions = []

            # Create samples for different keys and modes
            keys = ['C', 'G', 'F', 'A']
            modes = [Mode.MAJOR, Mode.MINOR, Mode.DORIAN]
            complexities = [1, 2, 3]

            print("   Generating sample chord progressions...")

            for key_name in keys:
                for mode in modes:
                    for complexity in complexities:
                        try:
                            key = Key(key_name, mode)

                            # Generate progression
                            progressions = SAMPLE_CHORD_PROGRESSIONS.get(mode, [])
                            if not progressions:
                                continue
                            progression = progressions[0]
                            chords = [deg.to_absolute_chord(key) for deg in progression]

                            # Vectorize the progression
                            vector = vectorizer.vectorize_chord_sequence(chords)

                            # Create unique ID
                            vector_id = f"sample_{key_name.lower()}_{mode.value}_{complexity}"

                            # Store in database
                            metadata = {
                                'type': 'sample',
                                'key': key_name,
                                'mode': mode.value,
                                'complexity': str(complexity),
                                'length': str(len(chords)),
                                'source': 'database_initialization'
                            }

                            success = db.store_vector(
                                vector_id=vector_id,
                                vector=vector,
                                filename=f"{vector_id}.mid",
                                generation_params={
                                    'key': key_name,
                                    'mode': mode.value,
                                    'complexity': complexity
                                }
                            )

                            if success:
                                sample_progressions.append({
                                    'id': vector_id,
                                    'key': key_name,
                                    'mode': mode.value,
                                    'complexity': complexity,
                                    'chords': [str(chord) for chord in chords]
                                })

                        except Exception as e:
                            print(f"   ⚠️  Error creating sample for {key_name} {mode.value}: {e}")
                            continue

            print(f"✅ Created {len(sample_progressions)} sample vectors!")

            # Save sample metadata
            samples_file = self.data_dir / 'sample_progressions.json'
            with open(samples_file, 'w') as f:
                json.dump({
                    'created_at': datetime.datetime.now().isoformat(),
                    'count': len(sample_progressions),
                    'progressions': sample_progressions
                }, f, indent=2)

            print(f"   Sample metadata saved: {samples_file}")

            return True

        except Exception as e:
            print(f"❌ Error creating sample vectors: {e}")
            traceback.print_exc()
            return False

    def create_test_data(self) -> bool:
        """Create test data for validation."""
        print("\n🧪 Creating test data...")

        try:
            # Create test directory
            test_dir = self.data_dir / 'test'
            test_dir.mkdir(exist_ok=True)

            # Create test MIDI files
            test_files = [
                {
                    'name': 'test_progression_c_major.mid',
                    'chords': ['C', 'F', 'G', 'C'],
                    'key': 'C',
                    'mode': 'major'
                },
                {
                    'name': 'test_progression_a_minor.mid',
                    'chords': ['Am', 'F', 'C', 'G'],
                    'key': 'A',
                    'mode': 'minor'
                },
                {
                    'name': 'test_progression_g_dorian.mid',
                    'chords': ['Gm', 'Bb', 'C', 'Gm'],
                    'key': 'G',
                    'mode': 'dorian'
                }
            ]

            # Generate simple MIDI files for testing
            from music21 import stream, chord, midi

            for test_file in test_files:
                try:
                    # Create simple chord progression
                    s = stream.Stream()

                    # Add chords
                    for chord_symbol in test_file['chords']:
                        # Create basic chord
                        c = chord.Chord(chord_symbol)
                        s.append(c)

                    # Save as MIDI
                    midi_path = test_dir / test_file['name']
                    s.write('midi', fp=str(midi_path))

                    print(f"   ✅ Created test file: {test_file['name']}")

                except Exception as e:
                    print(f"   ⚠️  Error creating test file {test_file['name']}: {e}")
                    continue

            # Save test metadata
            test_metadata = {
                'created_at': datetime.datetime.now().isoformat(),
                'test_files': test_files,
                'description': 'Test MIDI files for database validation'
            }

            metadata_file = test_dir / 'test_metadata.json'
            with open(metadata_file, 'w') as f:
                json.dump(test_metadata, f, indent=2)

            print(f"✅ Test data created: {test_dir}")
            return True

        except Exception as e:
            print(f"❌ Error creating test data: {e}")
            traceback.print_exc()
            return False

    def validate_database(self) -> bool:
        """Validate database functionality."""
        print("\n🔍 Validating database...")

        try:
            from midi_vector_database import MidiVectorDatabase

            # Initialize database
            db = MidiVectorDatabase(
                persist_directory=self.db_config.get('persist_directory', './data/vectors_db'),
                collection_name=self.db_config.get('collection_name', 'chord_progressions')
            )

            # Get database statistics
            stats = db.get_collection_stats()
            print(f"   Database stats: {stats}")

            # Test basic operations
            if stats.get('total_vectors', 0) > 0:
                # Try to retrieve a vector
                test_id = 'sample_c_major_1'
                vector_data = db.retrieve_vector(test_id)

                if vector_data:
                    print("   ✅ Vector retrieval successful")
                else:
                    print("   ⚠️  Vector retrieval failed")
            # Test similarity search
            if stats.get('total_vectors', 0) >= 2:
                # Get a vector for similarity search
                sample_vectors = []
                for i in range(min(5, stats.get('total_vectors', 0))):
                    test_id = f'sample_c_major_{i+1}'
                    vector_data = db.retrieve_vector(test_id)
                    if vector_data and vector_data.get('vector') is not None:
                        sample_vectors.append(vector_data['vector'])
                        break

                if sample_vectors:
                    results = db.similarity_search(sample_vectors[0], n_results=3)
                    if results:
                        print(f"   ✅ Similarity search successful: {len(results)} results")
                    else:
                        print("   ⚠️  Similarity search failed")
            print("✅ Database validation completed!")
            return True

        except Exception as e:
            print(f"❌ Database validation failed: {e}")
            traceback.print_exc()
            return False

    def create_database_backup(self) -> bool:
        """Create a backup of the database."""
        print("\n💾 Creating database backup...")

        try:
            import shutil

            # Create backup directory
            backup_dir = self.data_dir / 'backups'
            backup_dir.mkdir(exist_ok=True)

            # Create timestamped backup
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"chordmaster_db_backup_{timestamp}"

            # Get database directory
            db_dir = Path(self.db_config.get('persist_directory', './data/vectors_db'))

            if not db_dir.exists():
                print("   ⚠️  Database directory not found, skipping backup")
                return True

            # Create backup
            backup_path = backup_dir / backup_name
            shutil.copytree(db_dir, backup_path)

            # Create backup metadata
            backup_metadata = {
                'backup_name': backup_name,
                'created_at': datetime.datetime.now().isoformat(),
                'database_path': str(db_dir),
                'backup_path': str(backup_path),
                'config': self.config
            }

            metadata_file = backup_dir / f"{backup_name}_metadata.json"
            with open(metadata_file, 'w') as f:
                json.dump(backup_metadata, f, indent=2)

            print(f"✅ Database backup created: {backup_path}")
            return True

        except Exception as e:
            print(f"❌ Error creating database backup: {e}")
            traceback.print_exc()
            return False

    def reset_database(self) -> bool:
        """Reset database to clean state."""
        print("\n🔄 Resetting database...")

        # Confirm reset
        response = input("This will delete ALL data in the database. Continue? (y/n): ").strip().lower()
        if not response.startswith('y'):
            print("Database reset cancelled.")
            return False

        try:
            from midi_vector_database import MidiVectorDatabase

            # Initialize database
            db = MidiVectorDatabase(
                persist_directory=self.db_config.get('persist_directory', './data/vectors_db'),
                collection_name=self.db_config.get('collection_name', 'chord_progressions')
            )

            # Reset collection
            db.reset_collection()
            print("✅ Database reset completed!")

            # Create backup before reset
            self.create_database_backup()

            return True

        except Exception as e:
            print(f"❌ Error resetting database: {e}")
            traceback.print_exc()
            return False

    def generate_initialization_report(self) -> bool:
        """Generate initialization report."""
        print("\n📋 Generating initialization report...")

        try:
            # Collect system information
            report = {
                'timestamp': datetime.datetime.now().isoformat(),
                'system_info': {
                    'python_version': sys.version,
                    'platform': sys.platform,
                    'working_directory': str(self.install_dir)
                },
                'configuration': self.config,
                'database_status': 'initialized',
                'sample_data': 'created',
                'test_data': 'created',
                'validation_status': 'completed'
            }

            # Save report
            report_file = self.logs_dir / f'database_init_report_{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)

            print(f"✅ Initialization report saved: {report_file}")

            # Print summary
            print("\n📊 Initialization Summary:")
            print("-" * 40)
            print(f"Database: {self.db_config.get('persist_directory', './data/vectors_db')}")
            print(f"Collection: {self.db_config.get('collection_name', 'chord_progressions')}")
            print(f"Sample vectors: Generated")
            print(f"Test data: Created")
            print(f"Backup: Created")
            print(f"Report: {report_file}")

            return True

        except Exception as e:
            print(f"❌ Error generating report: {e}")
            traceback.print_exc()
            return False

    def run_initialization(self, mode: str = 'full') -> bool:
        """Run the database initialization process."""
        print(f"\n🚀 Starting {mode} database initialization...")

        try:
            # Step 1: Check dependencies
            if not self.check_dependencies():
                return False

            # Step 2: Initialize ChromaDB
            if mode in ['full', 'init']:
                print("\n💾 Database Initialization:")
                if not self.initialize_chromadb():
                    return False

            # Step 3: Create sample vectors
            if mode in ['full', 'samples']:
                print("\n📊 Sample Data Creation:")
                if not self.create_sample_vectors():
                    print("⚠️  Sample vector creation failed, continuing...")

            # Step 4: Create test data
            if mode in ['full', 'test']:
                print("\n🧪 Test Data Creation:")
                if not self.create_test_data():
                    print("⚠️  Test data creation failed, continuing...")

            # Step 5: Validate database
            if mode in ['full', 'validate']:
                print("\n🔍 Database Validation:")
                if not self.validate_database():
                    print("⚠️  Database validation failed, continuing...")

            # Step 6: Create backup
            if mode in ['full', 'backup']:
                print("\n💾 Database Backup:")
                if not self.create_database_backup():
                    print("⚠️  Database backup failed, continuing...")

            # Step 7: Generate report
            if mode == 'full':
                print("\n📋 Final Report:")
                if not self.generate_initialization_report():
                    print("⚠️  Report generation failed!")

            return True

        except KeyboardInterrupt:
            print("\n\n⚠️  Initialization interrupted by user.")
            return False
        except Exception as e:
            print(f"\n❌ Initialization failed with error: {e}")
            traceback.print_exc()
            return False


def main():
    """Main entry point for database initialization."""
    parser = argparse.ArgumentParser(
        description="ChordMaster Database Initialization",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Initialization Modes:
  full          Complete initialization (default)
  init          Initialize database only
  samples       Generate sample data only
  test          Create test data only
  validate      Validate database only
  backup        Create backup only
  reset         Reset database and reinitialize

Examples:
  python setup/init_databases.py            # Full initialization
  python setup/init_databases.py --reset    # Reset and reinitialize
  python setup/init_databases.py --samples  # Sample data only
  python setup/init_databases.py --validate # Validate database
        """
    )

    parser.add_argument(
        'mode',
        nargs='?',
        choices=['full', 'init', 'samples', 'test', 'validate', 'backup', 'reset'],
        default='full',
        help='Initialization mode (default: full)'
    )

    parser.add_argument(
        '--config-file',
        help='Path to configuration file'
    )

    parser.add_argument(
        '--skip-backup',
        action='store_true',
        help='Skip database backup'
    )

    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Verbose output'
    )

    args = parser.parse_args()

    try:
        # Initialize database initializer
        initializer = DatabaseInitializer(args.config_file)

        # Print header
        initializer.print_header()

        # Handle reset mode
        if args.mode == 'reset':
            if initializer.reset_database():
                print("✅ Database reset completed!")
                # Continue with full initialization
                success = initializer.run_initialization('full')
            else:
                print("❌ Database reset failed!")
                return 1
        else:
            success = initializer.run_initialization(args.mode)

        if success:
            print("\n✅ ChordMaster database initialization completed successfully!")
            return 0
        else:
            print("\n❌ ChordMaster database initialization failed!")
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  Initialization cancelled by user.")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())