# ChordMaster Test Suite

Comprehensive test suite for the integrated Qwen embedding and Qdrant database system.

## Overview

This test suite provides comprehensive testing for the ChordMaster project, focusing on:

- **Qwen Embedding Integration**: Testing QwenEmbeddingVectorizer with OpenAI-compatible API
- **Qdrant Database Integration**: Testing QdrantClientWrapper and database operations
- **MIDI Vector Database**: Testing the updated MidiVectorDatabase with multiple providers
- **End-to-End Integration**: Testing complete workflows from MIDI to embeddings to storage
- **Factory and Configuration**: Testing factory patterns and configuration management

## Test Structure

```
tests/
├── __init__.py                    # Test utilities and fixtures
├── README.md                      # This file
├── configs/                       # Test configuration files
│   ├── test_qwen_config.json      # Qwen vectorizer + Qdrant config
│   ├── test_chromadb_config.json  # Composite vectorizer + ChromaDB config
│   └── test_hybrid_config.json    # Qwen vectorizer + Qdrant hybrid config
├── test_qwen_integration.py       # Qwen embedding tests
├── test_qdrant_integration.py     # Qdrant database tests
├── test_midi_vector_database_integration.py  # MIDI database integration tests
├── test_end_to_end_integration.py # End-to-end workflow tests
└── test_factory_config.py         # Factory and configuration tests
```

## Test Categories

### 1. Qwen Embedding Tests (`test_qwen_integration.py`)

Tests QwenEmbeddingVectorizer functionality including:

- **Configuration Management**: Default and custom configuration validation
- **Text Vectorization**: Single text embedding with normalization
- **Batch Processing**: Async batch vectorization with error handling
- **Error Handling**: API failures, timeouts, retries, and recovery
- **Similarity Search**: Cosine similarity calculations
- **MIDI and Chord Processing**: Integration with MIDI preprocessing pipeline

**Key Features Tested:**
- OpenAI-compatible API integration
- Embedding normalization and dimension validation
- Retry logic with exponential backoff
- Async batch processing capabilities
- Error scenarios and edge cases

### 2. Qdrant Database Tests (`test_qdrant_integration.py`)

Tests QdrantClientWrapper and QdrantVectorDatabase functionality:

- **Connection Management**: Client initialization and connection pooling
- **Collection Operations**: Create, delete, and manage collections
- **Vector Operations**: Store, retrieve, update, and delete vectors
- **Batch Operations**: Efficient batch processing with error handling
- **Similarity Search**: Optimized similarity search with filtering
- **Migration**: Data migration from ChromaDB to Qdrant

**Key Features Tested:**
- HNSW index optimization for 1024D vectors
- Connection retry logic and error recovery
- Batch processing with partial failure handling
- Metadata storage and retrieval
- Collection statistics and optimization

### 3. MIDI Vector Database Integration Tests (`test_midi_vector_database_integration.py`)

Tests the updated MidiVectorDatabase with provider abstraction:

- **Provider Integration**: Qdrant and ChromaDB provider support
- **Hybrid Embeddings**: Combined Qwen and traditional embeddings
- **Provider Switching**: Seamless switching between database backends
- **Backward Compatibility**: Legacy ChromaDB implementation support
- **Enhanced Metadata**: Rich metadata system for embeddings

**Key Features Tested:**
- Multi-provider support with unified interface
- Hybrid embedding storage (1024D + 54D vectors)
- Provider-specific optimizations
- Migration capabilities between providers
- Enhanced error handling and recovery

### 4. End-to-End Integration Tests (`test_end_to_end_integration.py`)

Tests complete workflows from MIDI processing to storage and retrieval:

- **Complete Workflows**: MIDI → Qwen embeddings → Qdrant storage → retrieval
- **Configuration-Driven Processing**: Factory-based component creation
- **Batch Processing**: Large-scale data processing workflows
- **Error Recovery**: Comprehensive error handling and recovery
- **Performance Testing**: Scalability and performance validation

**Key Features Tested:**
- End-to-end data flow validation
- Configuration-driven provider selection
- Batch processing workflows
- Error scenarios and recovery mechanisms
- Performance and scalability testing

### 5. Factory and Configuration Tests (`test_factory_config.py`)

Tests factory patterns and configuration management:

- **Vectorizer Factory**: Creation and registration of vectorizer types
- **Vector Store Factory**: Creation and registration of database providers
- **Configuration Validation**: Schema validation and error handling
- **File-Based Configuration**: JSON configuration file support
- **Provider Registration**: Dynamic registration of new providers

**Key Features Tested:**
- Factory pattern implementation
- Configuration schema validation
- Dynamic provider registration
- File-based configuration loading
- Error handling in factory methods

## Test Utilities and Fixtures

### Common Test Fixtures

The `tests/__init__.py` file provides:

- **TestDataGenerator**: Generate test data for comprehensive testing
- **Mock Objects**: Mock Qdrant client, ChromaDB client, and vectorizers
- **Test Fixtures**: Reusable test fixtures for common scenarios
- **Utility Functions**: Helper functions for test validation and assertions

### Key Utility Classes

- `TestDataGenerator`: Generate test chord sequences, vectors, and metadata
- `MockQdrantClient`: Mock Qdrant client for testing without external dependencies
- `MockChromaClient`: Mock ChromaDB client for testing legacy functionality

## Running Tests

### Prerequisites

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-mock

# Install ChordMaster in development mode
pip install -e .
```

### Running All Tests

```bash
# Run all tests
pytest tests/

# Run with verbose output
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=chordmaster --cov-report=html
```

### Running Specific Test Categories

```bash
# Run only Qwen embedding tests
pytest tests/test_qwen_integration.py -v

# Run only Qdrant database tests
pytest tests/test_qdrant_integration.py -v

# Run only integration tests
pytest tests/test_midi_vector_database_integration.py tests/test_end_to_end_integration.py -v

# Run only factory tests
pytest tests/test_factory_config.py -v
```

### Running Tests with Configuration Files

```bash
# Test with specific configuration
pytest tests/test_factory_config.py::TestConfigurationFileHandling::test_create_from_config_file -v

# Test configuration validation
pytest tests/test_factory_config.py::TestConfigurationValidation -v
```

## Test Configuration Files

The `tests/configs/` directory contains example configuration files:

- **test_qwen_config.json**: Qwen vectorizer with Qdrant database
- **test_chromadb_config.json**: Composite vectorizer with ChromaDB
- **test_hybrid_config.json**: Hybrid embeddings configuration

These files demonstrate different configuration scenarios and can be used as templates for custom configurations.

## Mock and Test Data

### Mock External Dependencies

All tests use extensive mocking to avoid dependencies on external services:

- **Qdrant Server**: Mocked with `MockQdrantClient`
- **ChromaDB Server**: Mocked with `MockChromaClient`
- **OpenAI API**: Mocked API responses for embedding generation
- **File System**: Uses temporary directories for safe testing

### Test Data Generation

- **Chord Sequences**: Generated programmatically for consistent testing
- **Vectors**: Normalized random vectors for predictable similarity calculations
- **Metadata**: Rich metadata with various data types for comprehensive testing

## Writing New Tests

### Adding Test Cases

1. **Follow Naming Conventions**:
   - Test files: `test_<component>_integration.py`
   - Test classes: `Test<Component>Name`
   - Test methods: `test_<functionality>_scenario`

2. **Use Fixtures**:
   ```python
   @pytest.fixture
   def my_fixture(self):
       # Setup test data
       return TestDataGenerator.generate_test_vector(1024)
   ```

3. **Mock External Dependencies**:
   ```python
   with patch('module.ClassName', MockClass):
       # Test code here
   ```

4. **Assert Results Properly**:
   ```python
   def test_my_function(self, my_fixture):
       result = my_function(my_fixture)
       assert isinstance(result, ExpectedType)
       assert result.shape == (expected_dim,)
   ```

### Test Categories to Consider

- **Unit Tests**: Test individual functions and methods
- **Integration Tests**: Test component interactions
- **End-to-End Tests**: Test complete workflows
- **Error Tests**: Test error handling and edge cases
- **Performance Tests**: Test scalability and performance

## Continuous Integration

The test suite is designed to run in CI environments:

- **No External Dependencies**: All external services are mocked
- **Temporary Directories**: Uses temporary directories for safe testing
- **Deterministic Results**: Uses fixed random seeds for consistent results
- **Fast Execution**: Optimized for quick test runs

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure ChordMaster is installed in development mode
2. **Mock Issues**: Check that all external dependencies are properly mocked
3. **Path Issues**: Use absolute paths or proper relative paths in tests
4. **Async Issues**: Use `pytest-asyncio` for async test support

### Debug Mode

Run tests with debug output:

```bash
# Debug single test
pytest tests/test_qwen_integration.py::TestQwenEmbeddingVectorizer::test_vectorize_text_success -v -s

# Debug with print statements
pytest tests/test_qwen_integration.py -v -s --tb=short
```

## Contributing

When contributing new tests:

1. Add tests for new functionality
2. Update existing tests for modified functionality
3. Ensure all tests pass before submitting
4. Follow the existing test structure and naming conventions
5. Add appropriate documentation and comments

## Coverage Goals

The test suite aims for comprehensive coverage:

- **Line Coverage**: >90% for core components
- **Branch Coverage**: >85% for critical paths
- **Function Coverage**: 100% for public APIs
- **Error Path Coverage**: All major error scenarios

Run coverage analysis:

```bash
pytest tests/ --cov=chordmaster --cov-report=html --cov-report=term-missing
```

This will generate an HTML coverage report in `htmlcov/` showing detailed coverage statistics.