# ChordMaster Qwen + Qdrant Integration Architecture

## Overview

This document outlines the architectural design for integrating Qwen/Qwen3-Embedding-0.6B (1024D) and Qdrant vector database into the existing ChordMaster system. The design maintains backward compatibility while providing enhanced capabilities through richer embeddings and improved vector database performance.

## Current System Analysis

### Existing Architecture
- **Vectorizers**: Modular system producing ~54D composite vectors
  - ChordVectorizer (32D): Chord sequence embeddings
  - ChromaVectorizer (12D): Pitch class distributions
  - TemporalVectorizer (10D): Duration, tempo, rhythm features
- **Database**: ChromaDB with persistent storage and cosine similarity
- **Normalization**: L2 normalization for consistent similarity search
- **Metadata**: Rich parameter tracking (key, mode, complexity, randomness)

### Design Requirements
1. QwenEmbeddingVectorizer for OpenAI-compatible API integration
2. Qdrant integration alongside/replacing ChromaDB
3. Hybrid embedding approach (Qwen + existing features)
4. API abstraction layer for database switching
5. Backward compatibility with existing MIDI workflow
6. Performance optimization for 1024D vs 54D vectors

## Component Architecture

### 1. QwenEmbeddingVectorizer

#### Interface Design
```python
class QwenEmbeddingVectorizer:
    """Interfaces with Qwen embedding model via OpenAI-compatible API."""
    
    def __init__(self, config: EmbeddingConfig):
        self.config = config
        self.client = OpenAIClient(
            base_url="http://127.0.0.1:11434/v1",
            api_key="not-needed"  # Local API
        )
    
    def vectorize_midi_file(self, midi_file: str) -> np.ndarray:
        """Generate 1024D embedding from MIDI file."""
    
    def vectorize_chord_sequence(self, chords: List[Chord]) -> np.ndarray:
        """Generate embedding from chord progression."""
    
    def vectorize_text(self, text: str) -> np.ndarray:
        """Generate embedding from text description."""
```

#### Configuration Schema
```python
@dataclass
class QwenConfig:
    api_base_url: str = "http://127.0.0.1:11434/v1"
    model_name: str = "Qwen/Qwen3-Embedding-0.6B"
    dimensions: int = 1024
    batch_size: int = 10
    max_retries: int = 3
    timeout: float = 30.0
    normalize_embeddings: bool = True
```

### 2. Hybrid Vectorizer Architecture

#### Composite Vector Design
```python
class HybridVectorizer:
    """Combines Qwen embeddings with existing specialized features."""
    
    def __init__(self, qwen_config: QwenConfig, existing_config: VectorizationConfig):
        self.qwen_vectorizer = QwenEmbeddingVectorizer(qwen_config)
        self.existing_vectorizer = CompositeVectorizer(existing_config)
        self.fusion_strategy = FusionStrategy()
    
    def vectorize_midi_file(self, midi_file: str, fusion_mode: str = "concat") -> np.ndarray:
        """
        Generate hybrid embedding using multiple strategies:
        - 'concat': Qwen (1024D) + existing (54D) = 1078D
        - 'weighted': Weighted combination with attention
        - 'qwen_only': Pure Qwen embeddings (1024D)
        - 'existing_only': Pure existing features (54D)
        """
```

#### Fusion Strategies
```python
class FusionStrategy:
    def concatenate(self, qwen_vec: np.ndarray, existing_vec: np.ndarray) -> np.ndarray:
        """Simple concatenation with optional scaling."""
    
    def weighted_fusion(self, qwen_vec: np.ndarray, existing_vec: np.ndarray,
                       qwen_weight: float = 0.7) -> np.ndarray:
        """Weighted combination with normalization."""
    
    def attention_fusion(self, qwen_vec: np.ndarray, existing_vec: np.ndarray) -> np.ndarray:
        """Attention-based fusion with learned weights."""
```

### 3. Database Abstraction Layer

#### Unified Database Interface
```python
class VectorDatabaseInterface:
    """Abstract interface for vector database operations."""
    
    @abstractmethod
    def store_vector(self, vector_id: str, vector: np.ndarray, metadata: Dict) -> bool:
        pass
    
    @abstractmethod
    def similarity_search(self, query_vector: np.ndarray, n_results: int,
                         metadata_filter: Dict = None) -> List[SearchResult]:
        pass
    
    @abstractmethod
    def batch_store(self, vectors_data: List[VectorData]) -> int:
        pass
```

#### Qdrant Implementation
```python
class QdrantVectorDatabase(VectorDatabaseInterface):
    """Qdrant-specific implementation with optimization for 1024D vectors."""
    
    def __init__(self, config: QdrantConfig):
        self.config = config
        self.client = QdrantClient(url="http://127.0.0.1:6333")
        self.collection_name = "chordmaster_hybrid"
    
    def create_optimized_collection(self):
        """Create collection optimized for 1024D embeddings."""
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=1024, distance=Distance.COSINE),
            optimizers_config=OptimizersConfigDiff(
                default_segment_number=5,
                max_segment_size=100000
            ),
            hnsw_config=HnswConfigDiff(
                m=32,  # Connections per node
                ef_construct=400,  # Construction time optimization
                ef=128  # Search time optimization
            )
        )
```

#### ChromaDB Implementation
```python
class ChromaVectorDatabase(VectorDatabaseInterface):
    """Existing ChromaDB implementation with hybrid support."""
    
    def __init__(self, config: ChromaConfig):
        self.config = config
        self.client = chromadb.PersistentClient(path=self.config.persist_directory)
        self.collection = self.client.get_or_create_collection(
            name="chordmaster_hybrid",
            metadata={"hnsw:space": "cosine"}
        )
```

### 4. Configuration System

#### Enhanced Schema
```python
def create_enhanced_database_schema() -> ToolConfiguration:
    """Enhanced database schema supporting multiple providers."""
    parameters = {
        'database_provider': ConfigurationParameter(
            name='database_provider',
            type='string',
            description='Vector database provider',
            required=True,
            choices=['chromadb', 'qdrant', 'hybrid'],
            default='hybrid'
        ),
        'primary_collection': ConfigurationParameter(
            name='primary_collection',
            type='string',
            description='Primary collection for similarity search',
            required=False,
            default='chordmaster_hybrid'
        ),
        'embedding_provider': ConfigurationParameter(
            name='embedding_provider',
            type='string',
            description='Embedding model provider',
            required=True,
            choices=['qwen', 'existing', 'hybrid'],
            default='hybrid'
        ),
        # ... existing parameters
        'qdrant_config': ConfigurationParameter(
            name='qdrant_config',
            type='object',
            description='Qdrant-specific configuration',
            properties={
                'url': ConfigurationParameter('url', 'string', default='http://127.0.0.1:6333'),
                'collection_name': ConfigurationParameter('collection_name', 'string', default='chordmaster_hybrid'),
                'batch_size': ConfigurationParameter('batch_size', 'integer', default=100),
                'max_connections': ConfigurationParameter('max_connections', 'integer', default=32)
            }
        ),
        'qwen_config': ConfigurationParameter(
            name='qwen_config',
            type='object',
            description='Qwen embedding configuration',
            properties={
                'api_url': ConfigurationParameter('api_url', 'string', default='http://127.0.0.1:11434/v1'),
                'model_name': ConfigurationParameter('model_name', 'string', default='Qwen/Qwen3-Embedding-0.6B'),
                'batch_size': ConfigurationParameter('batch_size', 'integer', default=10),
                'timeout': ConfigurationParameter('timeout', 'number', default=30.0)
            }
        )
    }
    # ... rest of schema
```

## Data Flow Architecture

### Processing Pipeline

```mermaid
graph TB
    A[MIDI Input] --> B[Hybrid Vectorizer]
    B --> C[Qwen Embeddings<br/>1024D]
    B --> D[Existing Features<br/>Chord/Chroma/Temporal<br/>54D]
    C --> E[Vector Database]
    D --> E
    E --> F[ChromaDB<br/>54D Support]
    E --> G[Qdrant<br/>1024D Support]
```

### Search Flow

```mermaid
graph TB
    A[Query MIDI<br/>or Chords] --> B[Query Vectorization]
    B --> C[Multi-Vector<br/>Similarity Search]
    C --> D[Unified<br/>Ranking Algorithm]
    D --> E[Search Results]

    F[Qwen Embeddings<br/>1024D] --> C
    G[Existing Features<br/>54D] --> C
```

### Component Architecture

```mermaid
graph TD
    A[ChordMaster System] --> B[Hybrid Vectorizer]
    A --> C[Database Abstraction Layer]

    B --> D[QwenEmbeddingVectorizer]
    B --> E[CompositeVectorizer]
    B --> F[FusionStrategy]

    C --> G[QdrantVectorDatabase]
    C --> H[ChromaVectorDatabase]

    D --> I[Qwen API<br/>127.0.0.1:11434/v1]
    G --> J[Qdrant Server<br/>127.0.0.1:6333]
    H --> K[ChromaDB<br/>Persistent Storage]
```

### Configuration Hierarchy

```mermaid
graph TD
    A[Configuration Schema] --> B[Global Settings]
    A --> C[Tool Configurations]

    B --> D[Database Provider<br/>chromadb/qdrant/hybrid]
    B --> E[Embedding Provider<br/>qwen/existing/hybrid]
    B --> F[Performance Mode<br/>standard/high/memory]

    C --> G[Database Tool<br/>connection/batch/search]
    C --> H[Vectorizer Tool<br/>fusion/batching/caching]
    C --> I[Migration Tool<br/>strategy/validation/rollback]
```

### Processing Pipeline

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   MIDI Input    │───▶│   Hybrid         │───▶│   Vector        │
│                 │    │   Vectorizer     │    │   Database      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │                        │
                              ▼                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Qwen          │    │   Existing       │    │   ChromaDB      │
│   Embeddings    │    │   Features       │    │   (54D)         │
│   (1024D)       │    │   (Chord/Chroma/ │    └─────────────────┘
└─────────────────┘    │   Temporal)      │    ┌─────────────────┐
                       │   (54D)          │    │   Qdrant        │
                       └──────────────────┘    │   (1024D)       │
                                                └─────────────────┘
```

### Search Flow

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Query MIDI    │───▶│   Query          │───▶│   Search        │
│   or Chords     │    │   Vectorization  │    │   Results       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                              ▼
┌─────────────────┐    ┌──────────────────┐
│   Multi-Vector   │───▶│   Unified        │
│   Similarity     │    │   Ranking        │
│   Search         │    │   Algorithm      │
└─────────────────┘    └──────────────────┘
```

## Migration Strategy

### Phase 1: Parallel Operation
1. **Dual Database Setup**: Run ChromaDB and Qdrant simultaneously
2. **Gradual Migration**: Store new vectors in both databases
3. **A/B Testing**: Compare search quality between systems
4. **Performance Benchmarking**: Measure query performance

### Phase 2: Hybrid Operation
1. **Primary/Secondary**: Qdrant as primary, ChromaDB as fallback
2. **Feature Flags**: Configurable provider selection
3. **Incremental Migration**: Move existing data in batches
4. **Quality Assurance**: Validate similarity search results

### Phase 3: Complete Migration
1. **Cutover**: Switch to Qdrant as sole database
2. **Legacy Support**: Maintain ChromaDB compatibility layer
3. **Monitoring**: Track performance and search quality
4. **Rollback Plan**: Ability to revert if needed

### Migration Tools
```python
class DatabaseMigrationManager:
    """Manages migration from ChromaDB to Qdrant."""
    
    def __init__(self, chroma_db: ChromaVectorDatabase, qdrant_db: QdrantVectorDatabase):
        self.chroma_db = chroma_db
        self.qdrant_db = qdrant_db
        self.migration_config = MigrationConfig()
    
    async def migrate_collection_batch(self, batch_size: int = 1000) -> MigrationReport:
        """Migrate vectors in batches with progress tracking."""
    
    def validate_migration_quality(self, sample_size: int = 100) -> QualityReport:
        """Validate that search results are consistent between databases."""
```

## Performance Considerations

### Vector Dimensions Impact
- **54D (Current)**: Fast similarity search, lower memory usage
- **1024D (Qwen)**: Richer semantic representation, slower search
- **1078D (Hybrid)**: Best of both worlds, increased resource usage

### Optimization Strategies
1. **Index Optimization**:
   - HNSW indexing for Qdrant (M=32, ef_construct=400)
   - Quantization for memory efficiency
   - Multiple segment strategy for large datasets

2. **Caching Strategies**:
   - Embedding cache for frequently accessed MIDI files
   - Query result caching with TTL
   - Vector pre-normalization cache

3. **Batch Processing**:
   - Embedding batching for API efficiency
   - Database batch writes for throughput
   - Parallel processing for large datasets

### Performance Metrics
```python
@dataclass
class PerformanceMetrics:
    embedding_generation_time: float
    database_query_time: float
    memory_usage_mb: float
    similarity_search_accuracy: float
    query_throughput_per_second: float
```

## Configuration Examples

### Basic Hybrid Configuration
```json
{
  "global": {
    "database_provider": "hybrid",
    "embedding_provider": "hybrid",
    "default_collection": "chordmaster_hybrid"
  },
  "tools": {
    "database": {
      "qdrant_config": {
        "url": "http://127.0.0.1:6333",
        "collection_name": "chordmaster_hybrid",
        "batch_size": 100,
        "max_connections": 32
      },
      "chroma_config": {
        "persist_directory": "./vectors_db",
        "collection_name": "chordmaster_hybrid"
      }
    },
    "vectorizer": {
      "qwen_config": {
        "api_url": "http://127.0.0.1:11434/v1",
        "model_name": "Qwen/Qwen3-Embedding-0.6B",
        "batch_size": 10,
        "timeout": 30.0
      },
      "fusion_strategy": "weighted",
      "qwen_weight": 0.7
    }
  }
}
```

### High-Performance Configuration
```json
{
  "global": {
    "database_provider": "qdrant",
    "embedding_provider": "qwen",
    "performance_mode": "high"
  },
  "tools": {
    "database": {
      "qdrant_config": {
        "url": "http://127.0.0.1:6333",
        "batch_size": 500,
        "max_connections": 64,
        "enable_quantization": true,
        "segment_size": 50000
      }
    },
    "vectorizer": {
      "qwen_config": {
        "batch_size": 50,
        "timeout": 60.0,
        "enable_caching": true
      }
    }
  }
}
```

## Implementation Roadmap

### Phase 1: Foundation (Week 1-2)
- [ ] Implement QwenEmbeddingVectorizer
- [ ] Create database abstraction layer
- [ ] Build hybrid vectorizer framework
- [ ] Add configuration schema extensions

### Phase 2: Integration (Week 3-4)
- [ ] Implement QdrantVectorDatabase
- [ ] Create migration tools
- [ ] Build performance monitoring
- [ ] Add caching mechanisms

### Phase 3: Optimization (Week 5-6)
- [ ] Performance benchmarking suite
- [ ] Index optimization
- [ ] Memory optimization
- [ ] Batch processing improvements

### Phase 4: Testing & Migration (Week 7-8)
- [ ] Comprehensive testing suite
- [ ] Migration validation
- [ ] Performance regression testing
- [ ] Documentation and training

## Benefits & Trade-offs

### Benefits
- **Enhanced Similarity**: Qwen embeddings provide richer semantic understanding
- **Scalability**: Qdrant offers better performance for large-scale deployments
- **Flexibility**: Hybrid approach allows optimal configuration per use case
- **Future-Proofing**: Modern stack supports latest ML models and databases

### Trade-offs
- **Increased Complexity**: More components to configure and maintain
- **Resource Usage**: Higher memory and compute requirements
- **Migration Effort**: Requires careful planning and validation
- **API Dependency**: Relies on external embedding service availability

## Conclusion

This architecture provides a robust foundation for integrating Qwen embeddings and Qdrant database while maintaining backward compatibility. The hybrid approach allows for gradual migration and optimal performance tuning based on specific use cases. The modular design ensures that individual components can be improved or replaced without affecting the overall system.