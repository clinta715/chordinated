"""
Test script for Qdrant vector store implementation.

Tests the basic functionality of the Qdrant client wrapper and vector database.
"""

import numpy as np
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_qdrant_client_wrapper():
    """Test the QdrantClientWrapper functionality."""
    try:
        from .qdrant_client import QdrantClientWrapper, QdrantConfig

        logger.info("Testing QdrantClientWrapper...")

        # Create configuration
        config = QdrantConfig(
            url="http://127.0.0.1:6333",
            collection_name="test_collection",
            vector_size=1024,
            batch_size=10
        )

        # Create client wrapper
        client = QdrantClientWrapper(config)
        logger.info("✓ QdrantClientWrapper created successfully")

        # Test collection creation
        success = client.create_collection()
        if success:
            logger.info("✓ Collection created successfully")
        else:
            logger.warning("Collection creation returned False (may already exist)")

        # Test getting collections
        collections = client.get_collections()
        logger.info(f"✓ Available collections: {collections}")

        # Test collection info
        info = client.get_collection_info("test_collection")
        if info:
            logger.info(f"✓ Collection info: {info.points_count} vectors")
        else:
            logger.warning("Could not get collection info")

        # Clean up
        client.close()
        logger.info("✓ QdrantClientWrapper test completed successfully")

        return True

    except Exception as e:
        logger.error(f"✗ QdrantClientWrapper test failed: {e}")
        return False


def test_qdrant_vector_database():
    """Test the QdrantVectorDatabase functionality."""
    try:
        from .qdrant_client import QdrantVectorDatabase, QdrantConfig

        logger.info("Testing QdrantVectorDatabase...")

        # Create configuration
        config = QdrantConfig(
            url="http://127.0.0.1:6333",
            collection_name="test_database",
            vector_size=1024,
            batch_size=10
        )

        # Create vector database
        db = QdrantVectorDatabase(config, "test_database")
        logger.info("✓ QdrantVectorDatabase created successfully")

        # Test collection stats
        stats = db.get_collection_stats()
        logger.info(f"✓ Collection stats: {stats}")

        # Create some test vectors
        test_vectors = []
        for i in range(5):
            # Create a random 1024D vector
            vector = np.random.normal(0, 1, 1024)
            # Normalize
            vector = vector / np.linalg.norm(vector)

            test_vectors.append({
                'id': f'test_vector_{i}',
                'vector': vector,
                'metadata': {
                    'test_id': i,
                    'description': f'Test vector {i}',
                    'category': 'test'
                }
            })

        # Test batch storage
        from .base import VectorData
        vector_data_objects = []
        for vec in test_vectors:
            vector_data_objects.append(VectorData(
                id=vec['id'],
                vector=vec['vector'],
                metadata=vec['metadata']
            ))

        stored_count = db.store_vectors_batch(vector_data_objects)
        logger.info(f"✓ Stored {stored_count} vectors in batch")

        # Test similarity search
        query_vector = np.random.normal(0, 1, 1024)
        query_vector = query_vector / np.linalg.norm(query_vector)

        results = db.similarity_search(query_vector, n_results=3)
        logger.info(f"✓ Found {len(results)} similar vectors")

        for i, result in enumerate(results):
            logger.info(f"  Result {i+1}: ID={result.id}, Score={result.score:.4f}")

        # Test collection stats after insertion
        stats = db.get_collection_stats()
        logger.info(f"✓ Updated collection stats: {stats}")

        # Clean up - reset collection
        db.reset_collection()
        logger.info("✓ Collection reset successfully")

        # Close database
        db.close()
        logger.info("✓ QdrantVectorDatabase test completed successfully")

        return True

    except Exception as e:
        logger.error(f"✗ QdrantVectorDatabase test failed: {e}")
        return False


def test_vector_store_factory():
    """Test the VectorStoreFactory functionality."""
    try:
        from .factory import VectorStoreFactory

        logger.info("Testing VectorStoreFactory...")

        # Test supported providers
        providers = VectorStoreFactory.get_supported_providers()
        logger.info(f"✓ Supported providers: {list(providers.keys())}")

        # Test Qdrant provider availability
        is_available = VectorStoreFactory.is_provider_available('qdrant')
        logger.info(f"✓ Qdrant provider available: {is_available}")

        # Test creating default config
        config = VectorStoreFactory.create_default_config('qdrant')
        logger.info(f"✓ Default config created for Qdrant")

        # Test configuration validation
        errors = VectorStoreFactory.validate_config('qdrant', config['database_config'])
        if errors:
            logger.warning(f"Configuration validation errors: {errors}")
        else:
            logger.info("✓ Configuration validation passed")

        logger.info("✓ VectorStoreFactory test completed successfully")
        return True

    except Exception as e:
        logger.error(f"✗ VectorStoreFactory test failed: {e}")
        return False


def test_database_abstraction_layer():
    """Test the database abstraction layer."""
    try:
        from .base import VectorDatabaseInterface, VectorData, SearchResult

        logger.info("Testing Database Abstraction Layer...")

        # Test VectorData creation
        vector = np.random.normal(0, 1, 1024)
        vector_data = VectorData(
            id="test_id",
            vector=vector,
            metadata={"test": "value"}
        )
        logger.info("✓ VectorData created successfully")

        # Test SearchResult creation
        search_result = SearchResult(
            id="test_id",
            score=0.95,
            metadata={"test": "value"}
        )
        logger.info("✓ SearchResult created successfully")

        # Test VectorDatabaseInterface (abstract methods)
        # This mainly tests that the interface is properly defined
        logger.info("✓ VectorDatabaseInterface imported successfully")

        logger.info("✓ Database Abstraction Layer test completed successfully")
        return True

    except Exception as e:
        logger.error(f"✗ Database Abstraction Layer test failed: {e}")
        return False


def main():
    """Run all tests."""
    logger.info("Starting Qdrant vector store tests...")

    tests = [
        ("Database Abstraction Layer", test_database_abstraction_layer),
        ("Vector Store Factory", test_vector_store_factory),
        ("Qdrant Client Wrapper", test_qdrant_client_wrapper),
        ("Qdrant Vector Database", test_qdrant_vector_database),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        logger.info(f"\n--- Running {test_name} Test ---")
        try:
            if test_func():
                passed += 1
                logger.info(f"✓ {test_name} test PASSED")
            else:
                logger.error(f"✗ {test_name} test FAILED")
        except Exception as e:
            logger.error(f"✗ {test_name} test ERROR: {e}")

    logger.info("\n=== Test Results ===")
    logger.info(f"=== Test Results ====")
    logger.info(f"Passed: {passed}/{total}")
    logger.info(f"Passed: {passed}/{total}")

    if passed == total:
        logger.info("🎉 All tests passed!")
        return True
    else:
        logger.warning("⚠️  Some tests failed")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)