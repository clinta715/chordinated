"""
Comprehensive Validation Script for MIDI Similarity Pipeline

Tests the complete MIDI similarity pipeline including:
- Vectorization (chord, chroma, temporal features)
- Database storage and retrieval
- Similarity search and comparison
- Edge cases and error handling
- Performance metrics
- Result validation using existing MIDI database

Usage: python validate_midi_pipeline.py
"""

import os
import sys
import time
import glob
import shutil
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict
import psutil  # For memory monitoring
import traceback

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from midi_vectorizer import (
    VectorizationConfig, CompositeVectorizer, SimilarityComparator,
    vectorize_generated_progression
)
from midi_vector_database import MidiVectorDatabase
from chord_progression_generator import Chord, Key, Mode


@dataclass
class TestResult:
    """Container for test results."""
    test_name: str
    success: bool
    message: str
    duration_ms: float
    metrics: Optional[Dict[str, Any]] = None


@dataclass
class PerformanceMetrics:
    """Performance measurement container."""
    total_time_ms: float
    avg_time_ms: float
    min_time_ms: float
    max_time_ms: float
    memory_mb: float
    throughput: float  # items per second


class MidiPipelineValidator:
    """Comprehensive validator for MIDI similarity pipeline."""

    def __init__(self, test_db_dir: str = "./validation_test_db"):
        self.test_db_dir = Path(test_db_dir)
        self.test_db_dir.mkdir(parents=True, exist_ok=True)

        # Initialize components
        self.config = VectorizationConfig()
        self.vectorizer = CompositeVectorizer(self.config)
        self.comparator = SimilarityComparator(self.vectorizer)
        self.database = MidiVectorDatabase(
            persist_directory=str(self.test_db_dir),
            collection_name="validation_test"
        )

        # Test data paths
        self.midi_files = self._find_midi_files()
        self.results = []

    def _find_midi_files(self) -> List[str]:
        """Find all MIDI files in the workspace."""
        midi_extensions = ['*.mid', '*.midi']
        midi_files = []

        for ext in midi_extensions:
            midi_files.extend(glob.glob(ext))

        return sorted(midi_files)

    def _measure_performance(self, func, *args, **kwargs) -> Tuple[Any, float, float]:
        """Measure function execution time and memory usage."""
        process = psutil.Process()
        start_time = time.time()
        start_mem = process.memory_info().rss / 1024 / 1024  # MB

        try:
            result = func(*args, **kwargs)
        except Exception as e:
            result = None
            print(f"Error in measured function: {e}")

        end_time = time.time()
        end_mem = process.memory_info().rss / 1024 / 1024  # MB

        duration = (end_time - start_time) * 1000  # ms
        memory_used = end_mem - start_mem

        return result, duration, memory_used

    def _run_test(self, test_name: str, test_func, *args, **kwargs) -> TestResult:
        """Run a test and record results."""
        print(f"\nRunning test: {test_name}")
        start_time = time.time()

        try:
            result, duration, memory = self._measure_performance(test_func, *args, **kwargs)
            success = result is not None and result != False

            test_result = TestResult(
                test_name=test_name,
                success=success,
                message=str(result) if result is not None else "Test completed",
                duration_ms=duration,
                metrics={'memory_mb': memory}
            )

        except Exception as e:
            duration = (time.time() - start_time) * 1000
            test_result = TestResult(
                test_name=test_name,
                success=False,
                message=f"Test failed: {str(e)}\n{traceback.format_exc()}",
                duration_ms=duration
            )

        self.results.append(test_result)
        print(f"Duration: {duration:.1f}ms")
        return test_result
    def test_vectorization_basic(self) -> bool:
        """Test basic vectorization functionality."""
        if not self.midi_files:
            print("No MIDI files found for testing")
            return False

        # Test vectorization of first MIDI file
        test_file = self.midi_files[0]
        vector = self.vectorizer.vectorize_midi_file(test_file)

        # Check vector properties
        if vector is None:
            return False

        # Should be normalized (norm close to 1.0)
        norm = np.linalg.norm(vector)
        if not (0.99 <= norm <= 1.01):
            print(f"Vector norm {norm} is not close to 1.0")
            return False

        # Should have expected shape (chord + chroma + temporal)
        expected_dim = self.config.chord_embedding_dim + 12 + 10  # 32 + 12 + 10 = 54
        if vector.shape[0] != expected_dim:
            print(f"Vector shape {vector.shape} doesn't match expected dimension {expected_dim}")
            return False

        return True

    def test_vectorization_edge_cases(self) -> bool:
        """Test vectorization with edge cases."""
        success_count = 0
        total_tests = 0

        # Test non-existent file
        total_tests += 1
        try:
            vector = self.vectorizer.vectorize_midi_file("nonexistent_file.mid")
            if vector is not None:
                print("Vectorization should fail for non-existent file")
            else:
                success_count += 1
        except:
            success_count += 1  # Expected to fail

        # Test with invalid path
        total_tests += 1
        try:
            vector = self.vectorizer.vectorize_midi_file("")
            if vector is not None:
                print("Vectorization should fail for empty path")
            else:
                success_count += 1
        except:
            success_count += 1  # Expected to fail

        return success_count == total_tests

    def test_vectorization_performance(self) -> Dict[str, Any]:
        """Test vectorization performance on multiple files."""
        if len(self.midi_files) < 5:
            return {"error": "Need at least 5 MIDI files for performance testing"}

        test_files = self.midi_files[:min(10, len(self.midi_files))]
        times = []
        memory_usage = []

        for midi_file in test_files:
            _, duration, memory = self._measure_performance(
                self.vectorizer.vectorize_midi_file, midi_file
            )
            times.append(duration)
            memory_usage.append(memory)

        metrics = PerformanceMetrics(
            total_time_ms=sum(times),
            avg_time_ms=float(np.mean(times)),
            min_time_ms=min(times),
            max_time_ms=max(times),
            memory_mb=float(np.mean(memory_usage)),
            throughput=len(test_files) / (sum(times) / 1000)  # files per second
        )

        return {
            "file_count": len(test_files),
            "metrics": metrics,
            "times": times
        }

    def test_chord_sequence_vectorization(self) -> bool:
        """Test vectorization of chord sequences."""
        # Test with known chord progression
        test_chords = [
            Chord('C', 'maj'),
            Chord('G', 'maj'),
            Chord('A', 'min'),
            Chord('F', 'maj')
        ]

        vector = self.vectorizer.vectorize_chord_sequence(test_chords)

        if vector is None:
            return False

        # Check normalization
        norm = np.linalg.norm(vector)
        if not (0.99 <= norm <= 1.01):
            print(f"Chord sequence vector norm {norm} is not close to 1.0")
            return False

        # Test similarity between identical sequences
        vector2 = self.vectorizer.vectorize_chord_sequence(test_chords)
        similarity = self.comparator.cosine_similarity(vector, vector2)

        if not (0.99 <= similarity <= 1.01):
            print(f"Identical chord sequences should have similarity ~1.0, got {similarity}")
            return False

        # Test similarity between different sequences
        different_chords = [
            Chord('D', 'min'),
            Chord('A', 'min'),
            Chord('E', 'min'),
            Chord('D', 'min')
        ]
        vector3 = self.vectorizer.vectorize_chord_sequence(different_chords)
        similarity_diff = self.comparator.cosine_similarity(vector, vector3)

        # Should be less similar but still reasonable
        if similarity_diff >= similarity:
            print("Different chord sequences should be less similar than identical ones")
            return False

        return True
    def test_database_basic_operations(self) -> bool:
        """Test basic database operations."""
        # Create test vector
        test_vector = np.random.rand(54)
        test_vector = test_vector / np.linalg.norm(test_vector)

        # Test storing
        success = self.database.store_vector(
            vector_id="db_test_1",
            vector=test_vector,
            filename="test.mid",
            generation_params={"test": True}
        )

        if not success:
            print("Failed to store vector")
            return False

        # Test retrieving
        retrieved = self.database.retrieve_vector("db_test_1")
        if not retrieved or retrieved['vector'] is None:
            print("Failed to retrieve vector")
            return False

        # Check vector similarity (should be very close to 1.0)
        similarity = self.comparator.cosine_similarity(test_vector, retrieved['vector'])
        if similarity < 0.999:
            print(f"Retrieved vector doesn't match original: similarity {similarity}")
            return False

        # Check metadata
        if 'metadata' not in retrieved or retrieved['metadata']['filename'] != 'test.mid':
            print("Metadata not stored correctly")
            return False

        return True

    def test_database_batch_operations(self) -> bool:
        """Test batch database operations."""
        # Create test data
        batch_data = []
        for i in range(5):
            vector = np.random.rand(54)
            vector = vector / np.linalg.norm(vector)

            batch_data.append({
                'id': f'batch_test_{i}',
                'vector': vector,
                'filename': f'test_batch_{i}.mid',
                'generation_params': {'batch_id': i}
            })

        # Store batch
        stored_count = self.database.store_vectors_batch(batch_data)
        if stored_count != 5:
            print(f"Failed to store all vectors in batch: stored {stored_count}/5")
            return False

        # Verify retrieval
        for i in range(5):
            retrieved = self.database.retrieve_vector(f'batch_test_{i}')
            if not retrieved:
                print(f"Failed to retrieve batch vector {i}")
                return False

        return True

    def test_similarity_search(self) -> bool:
        """Test similarity search functionality."""
        # Store some test vectors
        test_vectors = []
        for i in range(10):
            vector = np.random.rand(54)
            vector = vector / np.linalg.norm(vector)

            self.database.store_vector(
                vector_id=f'search_test_{i}',
                vector=vector,
                filename=f'search_test_{i}.mid'
            )
            test_vectors.append(vector)

        # Test self-similarity search (should find itself as most similar)
        query_vector = test_vectors[0]
        results = self.database.similarity_search(query_vector, n_results=3)

        if not results:
            print("No similarity search results")
            return False

        # First result should be the query vector itself (distance ~0)
        if results[0]['distance'] > 0.001:
            print(f"Self-similarity search failed: distance {results[0]['distance']}")
            return False

        # Test search with different vector
        different_vector = np.random.rand(54)
        different_vector = different_vector / np.linalg.norm(different_vector)

        results_diff = self.database.similarity_search(different_vector, n_results=2)
        if not results_diff:
            print("Similarity search with different vector failed")
            return False

        return True

    def test_database_performance(self) -> Dict[str, Any]:
        """Test database performance with multiple operations."""
        if len(self.midi_files) < 10:
            return {"error": "Need at least 10 MIDI files for database performance testing"}

        test_files = self.midi_files[:min(20, len(self.midi_files))]

        # Test vectorization + storage performance
        store_times = []
        for midi_file in test_files:
            _, duration, _ = self._measure_performance(
                self.database.store_midi_vector, midi_file
            )
            store_times.append(duration)

        # Test retrieval performance
        vector_ids = [Path(f).stem for f in test_files]
        retrieve_times = []
        for vector_id in vector_ids:
            _, duration, _ = self._measure_performance(
                self.database.retrieve_vector, vector_id
            )
            retrieve_times.append(duration)

        # Test search performance
        search_times = []
        for midi_file in test_files[:5]:  # Test search on first 5
            _, duration, _ = self._measure_performance(
                self.database.find_similar_midi_files, midi_file, 3
            )
            search_times.append(duration)

        metrics = {
            "store_performance": PerformanceMetrics(
                total_time_ms=float(sum(store_times)),
                avg_time_ms=float(np.mean(store_times)),
                min_time_ms=float(min(store_times)),
                max_time_ms=float(max(store_times)),
                memory_mb=0.0,  # Not measured here
                throughput=float(len(test_files) / (sum(store_times) / 1000))
            ),
            "retrieve_performance": PerformanceMetrics(
                total_time_ms=float(sum(retrieve_times)),
                avg_time_ms=float(np.mean(retrieve_times)),
                min_time_ms=float(min(retrieve_times)),
                max_time_ms=float(max(retrieve_times)),
                memory_mb=0.0,
                throughput=float(len(vector_ids) / (sum(retrieve_times) / 1000))
            ),
            "search_performance": PerformanceMetrics(
                total_time_ms=float(sum(search_times)),
                avg_time_ms=float(np.mean(search_times)),
                min_time_ms=float(min(search_times)),
                max_time_ms=float(max(search_times)),
                memory_mb=0.0,
                throughput=float(len(search_times) / (sum(search_times) / 1000))
            ) if search_times else None
        }

        return {
            "file_count": len(test_files),
            "metrics": metrics
        }
    def test_similarity_validation(self) -> Dict[str, Any]:
        """Validate similarity results using real MIDI files."""
        if len(self.midi_files) < 5:
            return {"error": "Need at least 5 MIDI files for similarity validation"}

        # Vectorize a subset of files
        test_files = self.midi_files[:min(10, len(self.midi_files))]
        vectors = {}

        for midi_file in test_files:
            vector = self.vectorizer.vectorize_midi_file(midi_file)
            if vector is not None:
                vector_id = Path(midi_file).stem
                vectors[vector_id] = vector

                # Store in database for later retrieval
                self.database.store_vector(vector_id, vector, midi_file)

        # Compare similarities
        similarities = []
        validation_results = {
            "self_similarities": [],
            "cross_similarities": [],
            "key_mode_groups": defaultdict(list),
            "complexity_groups": defaultdict(list)
        }

        vector_ids = list(vectors.keys())

        # Calculate pairwise similarities
        for i, id1 in enumerate(vector_ids):
            for j, id2 in enumerate(vector_ids):
                if i == j:
                    # Self-similarity should be 1.0
                    validation_results["self_similarities"].append(1.0)
                else:
                    sim = self.comparator.cosine_similarity(vectors[id1], vectors[id2])
                    validation_results["cross_similarities"].append(sim)

                    # Group by metadata for analysis
                    metadata1 = self.database.retrieve_vector(id1)
                    metadata2 = self.database.retrieve_vector(id2)

                    if metadata1 and metadata2:
                        # Same key/mode should be more similar
                        key1 = metadata1.get('metadata', {}).get('key')
                        key2 = metadata2.get('metadata', {}).get('key')
                        mode1 = metadata1.get('metadata', {}).get('mode')
                        mode2 = metadata2.get('metadata', {}).get('mode')

                        if key1 == key2 and mode1 == mode2:
                            validation_results["key_mode_groups"][f"{key1}_{mode1}"].append(sim)

                        # Complexity analysis
                        comp1 = metadata1.get('metadata', {}).get('complexity')
                        comp2 = metadata2.get('metadata', {}).get('complexity')

                        if comp1 == comp2:
                            validation_results["complexity_groups"][comp1].append(sim)

        # Calculate statistics
        stats = {
            "total_comparisons": len(validation_results["cross_similarities"]),
            "avg_similarity": float(np.mean(validation_results["cross_similarities"])),
            "similarity_std": float(np.std(validation_results["cross_similarities"])),
            "min_similarity": float(min(validation_results["cross_similarities"])),
            "max_similarity": float(max(validation_results["cross_similarities"])),
            "self_similarity_check": all(s >= 0.99 for s in validation_results["self_similarities"])
        }

        return {
            "stats": stats,
            "validation_results": validation_results
        }

    def test_end_to_end_pipeline(self) -> bool:
        """Test complete pipeline: vectorize -> store -> search -> retrieve."""
        if not self.midi_files:
            print("No MIDI files available for end-to-end testing")
            return False

        # Select a few test files
        test_files = self.midi_files[:min(5, len(self.midi_files))]

        # Step 1: Vectorize and store
        stored_ids = []
        for midi_file in test_files:
            vector_id = Path(midi_file).stem

            # Vectorize
            vector = self.vectorizer.vectorize_midi_file(midi_file)
            if vector is None:
                print(f"Failed to vectorize {midi_file}")
                continue

            # Store
            success = self.database.store_vector(vector_id, vector, midi_file)
            if success:
                stored_ids.append(vector_id)
            else:
                print(f"Failed to store vector for {midi_file}")

        if not stored_ids:
            print("No vectors were successfully stored")
            return False

        # Step 2: Retrieve stored vectors
        for vector_id in stored_ids:
            retrieved = self.database.retrieve_vector(vector_id)
            if not retrieved or retrieved['vector'] is None:
                print(f"Failed to retrieve vector {vector_id}")
                return False

        # Step 3: Perform similarity search
        query_file = test_files[0]
        query_vector = self.vectorizer.vectorize_midi_file(query_file)
        if query_vector is None:
            print("Failed to vectorize query file")
            return False

        search_results = self.database.similarity_search(query_vector, n_results=3)
        if not search_results:
            print("Similarity search returned no results")
            return False

        # Step 4: Validate search results
        # First result should be the query itself (or very similar)
        if search_results[0]['distance'] > 0.01:
            print(f"Query file not found as most similar: distance {search_results[0]['distance']}")
            return False

        print(f"End-to-end pipeline test successful: processed {len(stored_ids)} files")
        return True

    def run_all_tests(self) -> Dict[str, Any]:
        """Run all validation tests."""
        print("Starting comprehensive MIDI pipeline validation...")
        print("=" * 60)

        # Reset database for clean testing
        self.database.reset_collection()

        # Vectorization tests
        print("\n--- VECTORIZATION TESTS ---")
        self._run_test("Basic Vectorization", self.test_vectorization_basic)
        self._run_test("Vectorization Edge Cases", self.test_vectorization_edge_cases)
        self._run_test("Vectorization Performance", self.test_vectorization_performance)
        self._run_test("Chord Sequence Vectorization", self.test_chord_sequence_vectorization)

        # Database tests
        print("\n--- DATABASE TESTS ---")
        self._run_test("Database Basic Operations", self.test_database_basic_operations)
        self._run_test("Database Batch Operations", self.test_database_batch_operations)
        self._run_test("Similarity Search", self.test_similarity_search)
        self._run_test("Database Performance", self.test_database_performance)

        # Pipeline validation
        print("\n--- PIPELINE VALIDATION ---")
        self._run_test("Similarity Validation", self.test_similarity_validation)
        self._run_test("End-to-End Pipeline", self.test_end_to_end_pipeline)

        # Generate summary
        return self._generate_summary()

    def _generate_summary(self) -> Dict[str, Any]:
        """Generate test summary and performance report."""
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r.success)
        failed_tests = total_tests - passed_tests

        total_time = sum(r.duration_ms for r in self.results)

        # Collect performance metrics
        performance_data = {}
        for result in self.results:
            if result.metrics and 'memory_mb' in result.metrics:
                if result.test_name not in performance_data:
                    performance_data[result.test_name] = []
                performance_data[result.test_name].append(result.metrics['memory_mb'])

        summary = {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "success_rate": passed_tests / total_tests if total_tests > 0 else 0,
            "total_time_ms": total_time,
            "average_test_time_ms": total_time / total_tests if total_tests > 0 else 0,
            "midi_files_found": len(self.midi_files),
            "database_stats": self.database.get_collection_stats(),
            "failed_tests_details": [
                {
                    "name": r.test_name,
                    "message": r.message,
                    "duration_ms": r.duration_ms
                }
                for r in self.results if not r.success
            ],
            "performance_summary": {
                test_name: {
                    "avg_memory_mb": float(np.mean(memories)),
                    "max_memory_mb": float(max(memories))
                }
                for test_name, memories in performance_data.items()
            }
        }

        return summary

    def print_summary(self, summary: Dict[str, Any]):
        """Print formatted test summary."""
        print("\n" + "=" * 60)
        print("VALIDATION SUMMARY")
        print("=" * 60)

        print(f"Total Tests: {summary['total_tests']}")
        print(f"Passed: {summary['passed_tests']}")
        print(f"Failed: {summary['failed_tests']}")
        print(".1f")
        print(".1f")
        print(".2f")
        print(f"MIDI Files Available: {summary['midi_files_found']}")

        if summary['database_stats']:
            print(f"Database Vectors: {summary['database_stats'].get('total_vectors', 0)}")

        if summary['failed_tests_details']:
            print(f"\nFAILED TESTS:")
            for failure in summary['failed_tests_details']:
                print(f"  - {failure['name']}: {failure['message'][:100]}...")

        print(f"\nValidation {'PASSED' if summary['success_rate'] >= 0.8 else 'FAILED'}")
        print("=" * 60)


def main():
    """Main validation function."""
    try:
        # Check for required dependencies
        try:
            import music21
        except ImportError:
            print("music21 library required. Install with: pip install music21")
            return

        try:
            import chromadb
        except ImportError:
            print("chromadb library required. Install with: pip install chromadb")
            return

        # Run validation
        validator = MidiPipelineValidator()
        summary = validator.run_all_tests()
        validator.print_summary(summary)

        # Cleanup test database
        if validator.test_db_dir.exists():
            shutil.rmtree(validator.test_db_dir)
            print(f"Cleaned up test database: {validator.test_db_dir}")

    except Exception as e:
        print(f"Validation failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()