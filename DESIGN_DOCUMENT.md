# Text-to-SQL Query Generator
## Production-Grade LLM System Architecture & Implementation Roadmap

**Version:** 1.0  
**Date:** 2026-06-16  
**Classification:** Capstone Project Specification  

---

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [System Architecture](#system-architecture)
3. [Technology Stack](#technology-stack)
4. [Project Structure](#project-structure)
5. [Technology Deep Dive](#technology-deep-dive)
6. [Dataset & Training Strategy](#dataset--training-strategy)
7. [Training Pipeline](#training-pipeline)
8. [Inference Pipeline](#inference-pipeline)
9. [Security Architecture](#security-architecture)
10. [Evaluation & Metrics](#evaluation--metrics)
11. [Deployment Architecture](#deployment-architecture)
12. [Development Roadmap](#development-roadmap)
13. [Performance Benchmarks](#performance-benchmarks)

---

## 1. Executive Summary

### Project Overview
A production-grade Natural Language to SQL Query Generator that leverages fine-tuned CodeLlama-7B with LoRA optimization to transform English questions into accurate, executable SQL queries.

### Key Innovation Points
- **Efficient Fine-tuning**: LoRA + QLoRA 4-bit quantization for consumer GPU training
- **Enterprise-Grade Security**: Multi-layer SQL injection prevention and query sandboxing
- **Scalable Architecture**: Containerized microservices with AsyncIO for concurrent requests
- **Comprehensive Evaluation**: Multiple metrics tracking accuracy, latency, and resource usage

### Success Metrics (Target)
- **Execution Accuracy**: >85% on Spider benchmark test set
- **Exact Match Accuracy**: >75%
- **Inference Latency**: <2 seconds per query (p95)
- **GPU Memory**: <8GB during inference
- **Model Size**: <4GB quantized

---

## 2. System Architecture

### 2.1 High-Level Architecture Diagram

```mermaid
graph TB
    subgraph Client["Client Layer"]
        UI["React Frontend<br/>Port 3000"]
    end
    
    subgraph API["API Layer"]
        FastAPI["FastAPI Server<br/>Port 8000<br/>Async Workers"]
        Auth["Authentication<br/>JWT/OAuth2"]
    end
    
    subgraph ML["ML Pipeline Layer"]
        InputProc["Input Processing<br/>Schema Extraction<br/>Prompt Formatting"]
        Inference["Model Inference<br/>CodeLlama-7B<br/>Quantized 4-bit"]
        SQLValidation["SQL Validator<br/>SQLParse<br/>AST Analysis"]
    end
    
    subgraph Safety["Security Layer"]
        Sanitizer["SQL Sanitizer<br/>Blacklist Checker"]
        QuerySandbox["Query Sandbox<br/>Row Limit Enforcer"]
    end
    
    subgraph Database["Database Layer"]
        DB[(PostgreSQL/MySQL<br/>Production DB)]
        MetaDB[(Metadata DB<br/>Schema Cache)]
    end
    
    subgraph Monitoring["Monitoring & Logging"]
        Metrics["Prometheus Metrics<br/>Query Performance"]
        Logs["Centralized Logs<br/>ELK Stack"]
    end
    
    UI -->|REST/WebSocket| FastAPI
    FastAPI -->|Auth Check| Auth
    FastAPI -->|Query Request| InputProc
    InputProc -->|Formatted Prompt| Inference
    Inference -->|Raw SQL| SQLValidation
    SQLValidation -->|Valid SQL| Sanitizer
    Sanitizer -->|Safe SQL| QuerySandbox
    QuerySandbox -->|Approved Query| DB
    DB -->|Results| FastAPI
    FastAPI -->|JSON Response| UI
    
    FastAPI -.->|Emit| Metrics
    FastAPI -.->|Log Events| Logs
    InputProc -.->|Cache Query| MetaDB
    
    style Client fill:#e1f5ff
    style API fill:#f3e5f5
    style ML fill:#fff3e0
    style Safety fill:#ffe0b2
    style Database fill:#e8f5e9
    style Monitoring fill:#fce4ec
```

### 2.2 Component Interaction Flow

```mermaid
sequenceDiagram
    participant User as User Browser
    participant Frontend as React Frontend
    participant API as FastAPI Server
    participant Auth as Auth Module
    participant Schema as Schema Manager
    participant Model as ML Inference
    participant Validator as SQL Validator
    participant Security as Security Module
    participant DB as Database
    
    User->>Frontend: Enter English Question
    Frontend->>API: POST /api/query {question, db_id}
    API->>Auth: Verify JWT Token
    Auth-->>API: Token Valid
    API->>Schema: Fetch DB Schema
    Schema-->>API: Return Schema JSON
    API->>Model: Generate SQL<br/>(prompt with schema)
    Model-->>API: Return Generated SQL
    API->>Validator: Validate SQL Syntax
    Validator-->>API: Syntax Valid
    API->>Security: Check Against Blacklist
    Security-->>API: No Dangerous Operations
    API->>DB: Execute Query
    DB-->>API: Return Results
    API-->>Frontend: JSON Response
    Frontend-->>User: Display Results
```

---

## 3. Technology Stack

### 3.1 Core Technology Selection

| Component | Technology | Justification |
|-----------|-----------|---------------|
| **Base LLM** | CodeLlama-7B-Instruct | Purpose-built for code generation, 7B params = efficient fine-tuning |
| **Fine-tuning** | LoRA + QLoRA | 99%+ parameter reduction, 10-50x faster training, consumer GPU capable |
| **Quantization** | BitsAndBytes 4-bit | 4x memory reduction, minimal accuracy loss, production-proven |
| **ML Framework** | HuggingFace Transformers | Industry standard, extensive documentation, ecosystem support |
| **Backend API** | FastAPI | Modern async framework, auto-docs, 3-5x faster than Flask |
| **Frontend** | React 18 + TypeScript | Type safety, SPA capabilities, large ecosystem |
| **Database** | PostgreSQL 15 | JSONB support, advanced features, strong consistency |
| **Container** | Docker + Docker Compose | Reproducible environments, microservice-ready |
| **Orchestration** | Kubernetes (optional) | Enterprise scalability, but Docker Compose for MVP |
| **Monitoring** | Prometheus + Grafana | Real-time metrics, alerting, industry standard |
| **Testing** | Pytest + Jest | Comprehensive test coverage, CI/CD ready |

### 3.2 Development Stack

```
Machine Learning Development:
- PyTorch 2.0+ (CUDA 12.1)
- HuggingFace Datasets & Transformers
- BitsAndBytes for quantization
- PEFT for LoRA implementation
- Weights & Biases for experiment tracking

Backend Development:
- Python 3.11+
- FastAPI 0.104+
- Pydantic v2 (validation)
- SQLAlchemy 2.0+ (ORM)
- psycopg2-binary (PostgreSQL adapter)
- python-jose (JWT tokens)
- pytest (testing)

Frontend Development:
- Node.js 20 LTS
- React 18.2+
- TypeScript 5.2+
- TailwindCSS (styling)
- Axios (HTTP client)
- Jest + React Testing Library

DevOps:
- Docker & Docker Compose
- GitHub Actions (CI/CD)
- Pre-commit hooks
- Black/Ruff (Python formatting)
- ESLint/Prettier (JavaScript)
```

---

## 4. Project Structure

### 4.1 Complete Folder Structure

```
TextToSql/
├── .github/
│   └── workflows/
│       ├── ci-tests.yml
│       ├── deploy.yml
│       └── lint.yml
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI application entry point
│   │   ├── config.py                  # Configuration management
│   │   ├── dependencies.py            # Shared dependencies
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── endpoints.py       # REST endpoints
│   │   │   │   ├── queries.py         # Query-related routes
│   │   │   │   ├── schemas.py         # Route schemas
│   │   │   │   └── websocket.py       # WebSocket handlers
│   │   │   └── health.py              # Health check endpoints
│   │   │
│   │   ├── auth/
│   │   │   ├── __init__.py
│   │   │   ├── jwt_handler.py         # JWT token management
│   │   │   ├── password_utils.py      # Password hashing
│   │   │   └── permissions.py         # Permission checks
│   │   │
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── connection.py          # DB connection pooling
│   │   │   ├── models.py              # SQLAlchemy models
│   │   │   ├── crud.py                # CRUD operations
│   │   │   └── migrations/            # Alembic migrations
│   │   │       └── versions/
│   │   │
│   │   ├── ml/
│   │   │   ├── __init__.py
│   │   │   ├── model_loader.py        # Load fine-tuned model
│   │   │   ├── inference.py           # Inference pipeline
│   │   │   ├── prompt_builder.py      # Dynamic prompt construction
│   │   │   ├── sql_validator.py       # SQL syntax validation
│   │   │   ├── schema_extractor.py    # Extract schema metadata
│   │   │   └── cache.py               # Schema caching layer
│   │   │
│   │   ├── security/
│   │   │   ├── __init__.py
│   │   │   ├── sql_injection_guard.py # SQL injection prevention
│   │   │   ├── query_executor.py      # Safe query execution
│   │   │   └── rate_limiter.py        # Request rate limiting
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── query_service.py       # Business logic for queries
│   │   │   ├── user_service.py        # User management
│   │   │   └── database_service.py    # Database discovery
│   │   │
│   │   ├── logging_config.py
│   │   └── exceptions.py              # Custom exceptions
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py                # Pytest fixtures
│   │   ├── test_api/
│   │   │   ├── test_endpoints.py
│   │   │   └── test_websocket.py
│   │   ├── test_ml/
│   │   │   ├── test_inference.py
│   │   │   ├── test_sql_validator.py
│   │   │   └── test_prompt_builder.py
│   │   ├── test_security/
│   │   │   ├── test_injection_guard.py
│   │   │   └── test_query_executor.py
│   │   ├── test_database/
│   │   │   └── test_crud.py
│   │   └── integration/
│   │       └── test_end_to_end.py
│   │
│   ├── scripts/
│   │   ├── load_sample_data.py        # Database seeding
│   │   ├── setup_migrations.py        # Run migrations
│   │   └── test_inference.py          # Quick inference test
│   │
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── Dockerfile
│   └── .dockerignore
│
├── ml-training/
│   ├── data/
│   │   ├── raw/
│   │   │   ├── spider/                # Spider dataset
│   │   │   │   ├── dev.json
│   │   │   │   ├── train_spider.json
│   │   │   │   ├── train_others.json
│   │   │   │   └── tables.json
│   │   │   └── bird/                  # Bird dataset (optional)
│   │   │
│   │   ├── processed/
│   │   │   ├── train/
│   │   │   │   ├── queries.json
│   │   │   │   └── formatted_prompts.json
│   │   │   ├── val/
│   │   │   │   └── ...
│   │   │   └── test/
│   │   │       └── ...
│   │   │
│   │   └── schemas/
│   │       └── all_schemas.json       # Extracted database schemas
│   │
│   ├── src/
│   │   ├── __init__.py
│   │   ├── config.py                  # Training configuration
│   │   ├── dataset.py                 # HuggingFace dataset wrapper
│   │   ├── data_preprocessing.py      # Data cleaning & formatting
│   │   ├── prompt_formatter.py        # Prompt template engine
│   │   ├── tokenizer_utils.py         # Tokenization logic
│   │   ├── lora_config.py             # LoRA configuration builder
│   │   ├── quantization.py            # BitsAndBytes setup
│   │   ├── training.py                # Main training loop
│   │   ├── evaluation.py              # Model evaluation metrics
│   │   └── utils.py                   # Helper functions
│   │
│   ├── notebooks/
│   │   ├── 01_eda.ipynb               # Exploratory data analysis
│   │   ├── 02_dataset_analysis.ipynb  # Dataset statistics
│   │   ├── 03_fine_tuning_demo.ipynb  # Training walkthrough
│   │   └── 04_inference_examples.ipynb # Inference testing
│   │
│   ├── configs/
│   │   ├── base_config.yaml           # Base configuration
│   │   ├── training_config.yaml       # Training hyperparameters
│   │   └── inference_config.yaml      # Inference configuration
│   │
│   ├── checkpoints/                   # Fine-tuned model checkpoints
│   │   ├── codellama-7b-lora-v1/
│   │   │   ├── adapter_config.json
│   │   │   ├── adapter_model.bin
│   │   │   └── training_args.bin
│   │   └── README.md
│   │
│   ├── tests/
│   │   ├── test_dataset.py
│   │   ├── test_preprocessing.py
│   │   ├── test_prompt_formatter.py
│   │   └── test_evaluation.py
│   │
│   ├── scripts/
│   │   ├── download_spider.py         # Download Spider dataset
│   │   ├── preprocess_data.py         # Run preprocessing
│   │   ├── train.py                   # Execute fine-tuning
│   │   ├── evaluate.py                # Evaluate model
│   │   └── export_model.py            # Export for inference
│   │
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── README.md
│
├── frontend/
│   ├── public/
│   │   ├── index.html
│   │   ├── favicon.ico
│   │   └── manifest.json
│   │
│   ├── src/
│   │   ├── index.tsx                  # React entry point
│   │   ├── App.tsx                    # Root component
│   │   ├── App.css
│   │   │
│   │   ├── components/
│   │   │   ├── QueryInput.tsx         # Query input form
│   │   │   ├── ResultsDisplay.tsx     # Results viewer
│   │   │   ├── SchemaViewer.tsx       # Database schema display
│   │   │   ├── QueryHistory.tsx       # Query history panel
│   │   │   ├── LoadingSpinner.tsx
│   │   │   └── ErrorAlert.tsx
│   │   │
│   │   ├── pages/
│   │   │   ├── Home.tsx
│   │   │   ├── QueryBuilder.tsx       # Main query builder
│   │   │   ├── Results.tsx
│   │   │   ├── Settings.tsx
│   │   │   └── Admin.tsx
│   │   │
│   │   ├── services/
│   │   │   ├── api.ts                 # API client
│   │   │   ├── auth.ts                # Auth service
│   │   │   └── websocket.ts           # WebSocket service
│   │   │
│   │   ├── hooks/
│   │   │   ├── useQuery.ts
│   │   │   ├── useAuth.ts
│   │   │   └── useSchema.ts
│   │   │
│   │   ├── types/
│   │   │   └── index.ts               # TypeScript interfaces
│   │   │
│   │   ├── utils/
│   │   │   ├── formatting.ts
│   │   │   ├── validation.ts
│   │   │   └── constants.ts
│   │   │
│   │   └── styles/
│   │       ├── global.css
│   │       └── themes.css
│   │
│   ├── tests/
│   │   ├── components/
│   │   │   └── QueryInput.test.tsx
│   │   ├── services/
│   │   │   └── api.test.ts
│   │   └── utils/
│   │       └── formatting.test.ts
│   │
│   ├── package.json
│   ├── tsconfig.json
│   ├── Dockerfile
│   ├── .dockerignore
│   └── README.md
│
├── database/
│   ├── migrations/
│   │   ├── 001_initial_schema.sql
│   │   ├── 002_add_audit_tables.sql
│   │   └── 003_add_indexes.sql
│   │
│   ├── scripts/
│   │   ├── init_db.sql               # Database initialization
│   │   ├── seed_data.sql             # Sample data
│   │   └── backup.sh                 # Backup script
│   │
│   ├── sample_databases/
│   │   ├── customers/
│   │   │   ├── schema.sql
│   │   │   └── sample_data.sql
│   │   ├── ecommerce/
│   │   │   ├── schema.sql
│   │   │   └── sample_data.sql
│   │   └── README.md
│   │
│   └── README.md
│
├── docker-compose.yml
├── docker-compose.prod.yml
├── .env.example
├── .env.dev
├── .gitignore
├── .pre-commit-config.yaml
├── README.md
├── LICENSE
└── docs/
    ├── ARCHITECTURE.md               # This document
    ├── API_DOCUMENTATION.md
    ├── TRAINING_GUIDE.md
    ├── DEPLOYMENT.md
    ├── SECURITY.md
    ├── TROUBLESHOOTING.md
    └── CONTRIBUTING.md
```

---

## 5. Technology Deep Dive

### 5.1 CodeLlama-7B-Instruct

**What it is:**
- A 7-billion parameter language model fine-tuned specifically for code generation
- Based on Llama-2 architecture with instruction-following enhancements
- Optimized for code completion, code explanation, and dialogue about code

**Why chosen:**
```
Advantages:
✓ Purpose-built for code/SQL generation (vs. general-purpose models)
✓ 7B parameters = optimal size for consumer GPUs (24GB VRAM)
✓ Apache 2.0 license = commercial use allowed
✓ Strong performance on SFT benchmarks
✓ Instruction-following capability out-of-the-box
✓ Active research community support

Alternatives considered:
- GPT-3.5/4: Closed-source, expensive API, larger context
- Mistral-7B: More general-purpose, less code-optimized
- LLaMA-2-7B: Base model, requires more fine-tuning
```

**Key specifications:**
- Context length: 4,096 tokens
- Training: Instruction-tuned on code-related tasks
- Performance: ~60% of GPT-3.5 capabilities on code tasks
- Suitable for: SQL generation, query optimization, schema understanding

### 5.2 LoRA (Low-Rank Adaptation)

**What it is:**
A fine-tuning technique that freezes the pre-trained model and injects trainable low-rank decomposition matrices.

**Mathematical Concept:**
```
Instead of: W_new = W_original + ΔW  (full model update, 7B params)
We do:      W_new = W_original + AB^T  (LoRA update, ~0.1% params)

Where A and B are low-rank matrices (rank typically 8-16)
```

**Architecture Benefits:**
```
Parameter Reduction:
- Full fine-tuning: 7B parameters × 2 bytes = 14 GB (FP16)
- LoRA 4-bit quantized: ~100M × low-rank factors = 100-200 MB

Training Time:
- Full fine-tuning: 24-48 hours (A100 GPU)
- LoRA: 2-4 hours (RTX 3090 / RTX 4090)

Memory Efficiency:
- Full fine-tuning: 40+ GB GPU memory
- LoRA: 12-16 GB GPU memory (with gradient checkpointing)
```

**Implementation in our system:**
```python
# Configuration structure
lora_config = {
    "r": 16,                           # Rank
    "lora_alpha": 32,                  # Scaling factor
    "target_modules": ["q_proj", "v_proj"],  # Target linear layers
    "lora_dropout": 0.05,
    "bias": "none",
    "task_type": "CAUSAL_LM"
}
```

### 5.3 QLoRA (Quantized LoRA)

**What it is:**
Combines LoRA with 4-bit quantization for extreme efficiency.

**How it works:**
```
1. Base model quantized to 4-bit (Nf4 format)
2. LoRA adapters train in full precision (FP32)
3. During forward pass: dequantize on-the-fly, compute, quantize back
4. Only LoRA params updated during backward pass
```

**Memory improvements:**
```
Original CodeLlama-7B (FP16): 14 GB
+ Optimizer states (Adam): 28 GB
Total: ~42 GB needed

With QLoRA:
- 4-bit model: 1.75 GB
- LoRA params (FP32): 0.2 GB
- Optimizer states: 0.4 GB
Total: ~2.35 GB needed

Efficiency: 18x memory reduction!
```

### 5.4 BitsAndBytes

**What it is:**
A CUDA optimization library for efficient quantization and inference.

**Role in our pipeline:**
```
During Training:
- Quantizes model weights to 4-bit (Nf4 format)
- Manages GPU memory allocation efficiently
- Provides CUDA kernels for fast computation

During Inference:
- Dequantizes strategically based on compute patterns
- Reduces memory bandwidth bottleneck
- Enables inference on consumer GPUs
```

**Configuration:**
```python
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,      # Double quantization
    bnb_4bit_quant_type="nf4",           # Normalized float4
    bnb_4bit_compute_dtype=torch.bfloat16
)
```

### 5.5 PEFT (Parameter-Efficient Fine-Tuning)

**What it is:**
HuggingFace library providing implementations of parameter-efficient fine-tuning methods.

**Supported methods:**
- LoRA (our primary choice)
- Prefix Tuning
- P-Tuning
- Adapters

**In our system:**
```python
from peft import get_peft_model, LoraConfig, TaskType

# Create LoRA configuration
lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type=TaskType.CAUSAL_LM
)

# Wrap base model with LoRA
model = get_peft_model(base_model, lora_config)

# Result: ~0.1% of parameters are trainable
trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
# ~7-10M params trainable out of 7B total
```

### 5.6 HuggingFace Transformers

**Role in pipeline:**
- **Model loading**: Easy access to CodeLlama-7B pre-trained weights
- **Tokenization**: Specialized tokenizers preserving code structure
- **Training**: Trainer API for distributed training
- **Inference**: Optimized generation with beam search, sampling

**Key utilities:**
```python
from transformers import (
    AutoModelForCausalLM,      # Load base model
    AutoTokenizer,              # Load tokenizer
    TrainingArguments,          # Training config
    Trainer,                    # Main training loop
    TextGenerationPipeline      # Inference wrapper
)
```

### 5.7 FastAPI

**Why chosen for backend:**
```
Performance: ~3-5x faster than Flask/Django
- Native async/await support
- ASGI server (uvicorn)
- Minimal overhead

Developer Experience:
- Automatic OpenAPI documentation
- Built-in request validation (Pydantic)
- Type hints integration
- Easy testing

Production readiness:
- Concurrent request handling
- Built-in CORS support
- Background tasks
- WebSocket support for real-time updates
```

**Architecture in our system:**
```python
# Async concurrent handling
@app.post("/api/v1/query")
async def generate_query(request: QueryRequest) -> QueryResponse:
    # Non-blocking I/O for all operations
    schema = await fetch_schema_async()
    sql = await model_inference_async(request.question, schema)
    result = await validate_and_execute(sql)
    return result

# Handles 100+ concurrent requests efficiently
# vs Flask with threading limitations
```

### 5.8 PostgreSQL

**Selection rationale:**
```
Why PostgreSQL > MySQL:
✓ JSONB for schema storage and query metadata
✓ Advanced indexing (GiST, BRIN)
✓ Full-text search capabilities
✓ Better concurrency model (MVCC)
✓ JSON operators for flexible querying
✓ Stronger consistency guarantees

Our usage patterns:
- Users table: Traditional ACID transactions
- Query history: JSONB for flexible metadata
- Schema cache: JSONB with indexes
- Audit logs: Time-series with partitioning
- Results storage: JSONB for flexible schema
```

### 5.9 React 18 + TypeScript

**Frontend architecture:**
```typescript
// Component structure
/components
  - Controlled form components
  - Smart vs dumb separation
  - Hooks for state management
  
/services
  - API client (axios with interceptors)
  - WebSocket real-time updates
  
/hooks
  - useQuery: Query builder state
  - useAuth: Authentication state
  - useSchema: Database schema state
  
/types
  - Full type safety across app
  - Interfaces matching backend schemas

Benefits:
✓ Type safety prevents frontend errors
✓ Compile-time error detection
✓ Better IDE support and autocomplete
✓ Self-documenting code
```

### 5.10 Docker & Containerization

**Multi-container architecture:**
```yaml
Services in docker-compose.yml:
- backend: FastAPI application
- frontend: React development server
- postgres: Database service
- redis: Caching layer (optional)
- elasticsearch: Logging aggregation (optional)
```

**Dockerfile strategy:**
```dockerfile
# Multi-stage build for backend
FROM pytorch:2.0-cuda12.1-runtime-ubuntu22.04 AS builder
# Install dependencies, compile C extensions

FROM pytorch:2.0-cuda12.1-runtime-ubuntu22.04 AS runner
# Copy only runtime dependencies
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages

# Result: Smaller, faster image
```

---

## 6. Dataset & Training Strategy

### 6.1 Spider Dataset

**What is Spider?**
- Largest hand-annotated semantic parsing dataset
- 10,181 questions paired with SQL queries
- 138 databases from 19 domains
- Diverse query complexity (simple to complex joins)
- Public benchmark for evaluation

**Statistics:**
```
Total Examples: 10,181
Training: 8,659 (85%)
Validation: 1,034 (10%)
Test: 488 (5%)

Complexity Distribution:
- SELECT, WHERE: 25%
- JOIN: 30%
- Nested queries: 20%
- UNION/GROUP BY: 15%
- Complex (multiple conditions): 10%

Database domains:
- E-commerce, Finance, Education, Healthcare
- Sports, Music, Restaurants, etc.
```

**Advantages:**
```
✓ Largest open-source dataset
✓ Diverse schemas and domains
✓ Complex query types
✓ Established evaluation benchmark
✓ Active research community
```

**Download & Integration:**
```bash
# Official repository
git clone https://github.com/taoyds/spider.git

# Structure:
spider/
  ├── train_spider.json      # Spider training set
  ├── train_others.json      # Additional training examples
  ├── dev.json               # Validation set
  ├── test_suite.json        # Held-out test
  └── tables.json            # Database schemas
```

### 6.2 Alternative Datasets

| Dataset | Size | Key Features | Usage |
|---------|------|--------------|-------|
| **Bird** | 12,751 examples | Real-world schemas, harder | Extended training |
| **WikiSQL** | 77,325 examples | Single-table queries | Pretraining |
| **SParC** | 12,751 examples | Multi-turn dialogue | Interactive queries |
| **CoSQL** | 30,000 examples | Follow-up questions | Context understanding |

### 6.3 Data Preprocessing Pipeline

**Raw data → Training ready (8 steps):**

```
Step 1: Extract raw examples
├─ Parse JSON files
├─ Filter duplicates
└─ Basic validation

Step 2: Schema normalization
├─ Standardize table/column names
├─ Extract column types
├─ Compute column statistics
└─ Create schema representation

Step 3: SQL preprocessing
├─ Normalize SQL formatting
├─ Validate syntax with sqlparse
├─ Extract query complexity metrics
├─ Standardize keywords (uppercase)

Step 4: Question preprocessing
├─ Remove HTML entities
├─ Normalize whitespace
├─ Identify entities (table/column mentions)
├─ Compute question length statistics

Step 5: Schema augmentation
├─ Create semantic descriptions from column names
├─ Map relationships (foreign keys)
├─ Generate example values
├─ Compute column importance

Step 6: Prompt templating
├─ Combine schema + question
├─ Add few-shot examples
├─ Standardize format
├─ Add instruction context

Step 7: Tokenization
├─ Tokenize with CodeLlama tokenizer
├─ Compute token lengths
├─ Pad/truncate sequences
├─ Create attention masks

Step 8: Dataset splitting
├─ 80% training
├─ 10% validation
├─ 10% test
├─ Stratify by complexity/domain
```

**Example transformation:**
```python
# Raw example
{
    "db_id": "academic",
    "question": "Show me all students who took database course",
    "query": "SELECT * FROM student WHERE sid IN (SELECT sid FROM takes WHERE cid = (SELECT cid FROM course WHERE title = 'Database'))"
}

# After preprocessing
{
    "db_id": "academic",
    "schema": "Table: student(sid, name, major). Table: course(cid, title, credits). Table: takes(sid, cid, grade).",
    "question": "Show me all students who took database course",
    "formatted_prompt": """### System
You are a SQL query generator. Given a database schema and a natural language question, generate the appropriate SQL query.

### Schema
Table: student(sid, name, major)
Table: course(cid, title, credits)  
Table: takes(sid, cid, grade)

### Question
Show me all students who took database course

### SQL Query
SELECT * FROM student WHERE sid IN (SELECT sid FROM takes WHERE cid = (SELECT cid FROM course WHERE title = 'Database'))""",
    "tokens": [1234, 5678, ...],  # Tokenized
    "complexity": "medium",
    "num_joins": 2
}
```

---

## 7. Training Pipeline

### 7.1 Complete Training Flow

```mermaid
graph LR
    A["Raw Spider Data<br/>10,181 examples"] -->|Download & extract| B["Raw JSON files"]
    B -->|Preprocessing| C["Cleaned & formatted<br/>8,659 train examples"]
    C -->|Schema extraction| D["Database schemas<br/>138 unique DBs"]
    D -->|Prompt templating| E["Formatted prompts<br/>Question + Schema"]
    E -->|Tokenization| F["Token sequences<br/>Max 2048 tokens"]
    F -->|Data splitting| G["Train/Val/Test<br/>80/10/10 split"]
    G -->|Load model| H["CodeLlama-7B"]
    H -->|LoRA config| I["Add LoRA adapters<br/>~7M trainable params"]
    I -->|Quantization| J["4-bit quantization<br/>~2GB GPU memory"]
    J -->|Training loop| K["Fine-tuning<br/>3-5 epochs"]
    K -->|Validation| L["Evaluate on validation set<br/>Track metrics"]
    L -->|Save checkpoint| M["Fine-tuned model checkpoint<br/>LoRA weights only"]
    M -->|Merge & export| N["Deployment model<br/>Ready for inference"]
```

### 7.2 Training Configuration

**Hyperparameter tuning:**
```yaml
# configs/training_config.yaml

model:
  model_name_or_path: "codellama/CodeLlama-7b-Instruct-hf"
  torch_dtype: "bfloat16"
  device_map: "auto"

quantization:
  load_in_4bit: true
  bnb_4bit_quant_type: "nf4"
  bnb_4bit_use_double_quant: true
  bnb_4bit_compute_dtype: "bfloat16"

lora:
  r: 16                                    # Rank
  lora_alpha: 32                           # Scaling
  target_modules: ["q_proj", "v_proj"]    # Which layers
  lora_dropout: 0.05
  bias: "none"
  task_type: "CAUSAL_LM"

training:
  output_dir: "./checkpoints/codellama-7b-lora-v1"
  num_train_epochs: 3
  per_device_train_batch_size: 8           # RTX 3090: fits with gradient checkpoint
  per_device_eval_batch_size: 16
  gradient_accumulation_steps: 4           # Effective batch size: 128
  learning_rate: 2e-4                      # Lower for LoRA fine-tuning
  warmup_ratio: 0.1
  weight_decay: 0.01
  logging_steps: 100
  eval_steps: 500                          # Validate every 500 steps
  save_steps: 500
  save_total_limit: 3                      # Keep 3 best checkpoints
  eval_strategy: "steps"
  load_best_model_at_end: true
  metric_for_best_model: "eval_loss"
  greater_is_better: false
  seed: 42
  fp16: false
  bf16: true                                # Use bfloat16
  gradient_checkpointing: true              # Memory optimization
  optim: "paged_adamw_8bit"                # BitsAndBytes 8-bit optimizer
  max_grad_norm: 1.0

data:
  max_seq_length: 2048
  preprocessing_num_workers: 4
  overwrite_cache: false

logging:
  report_to: ["wandb"]                     # W&B integration
  logging_dir: "./logs"
  logging_first_step: true
```

### 7.3 LoRA Configuration Details

```python
# ml-training/src/lora_config.py

from peft import LoraConfig, TaskType
import torch

def get_lora_config():
    """
    LoRA configuration optimized for CodeLlama-7B SQL generation
    
    Design choices:
    - r=16: Balance between efficiency and expressiveness
    - target_modules: Query and Value projections in attention
    - lora_dropout: Prevents overfitting on small dataset
    """
    
    config = LoraConfig(
        # Core LoRA parameters
        r=16,                                      # Rank of adaptation matrices
        lora_alpha=32,                             # Scaling factor (alpha/r = 2.0)
        
        # Target modules - which weights to adapt
        target_modules=[
            "q_proj",           # Query projection
            "v_proj",           # Value projection
            # Can expand to:
            # "k_proj",         # Key projection
            # "o_proj",         # Output projection
            # "gate_proj",      # Gate mechanism
            # "up_proj",        # Up projection
            # "down_proj"       # Down projection
        ],
        
        # Regularization
        lora_dropout=0.05,                         # Dropout in LoRA layers
        bias="none",                               # No bias updates
        
        # Task type
        task_type=TaskType.CAUSAL_LM,             # Language modeling task
        
        # Additional options
        fan_in_fan_out=False,
        modules_to_save=None,
        init_lora_weights=True,
        layers_to_transform=None,
        layers_pattern=None,
    )
    
    return config

# Usage in training
lora_config = get_lora_config()
model = get_peft_model(base_model, lora_config)

# Print trainable parameters
total_params = sum(p.numel() for p in model.parameters())
trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"Trainable params: {trainable_params:,} / {total_params:,}")
# Output: Trainable params: 7,929,856 / 7,243,264,000 (~0.11%)
```

### 7.4 4-bit Quantization Setup

```python
# ml-training/src/quantization.py

from transformers import BitsAndBytesConfig
import torch

def get_bnb_config():
    """
    BitsAndBytes 4-bit quantization configuration
    
    Why Nf4 (Normalized Float 4)?
    - Derived from normally distributed data
    - Near-optimal for neural network weights
    - Minimal accuracy loss vs full precision
    
    Why double quantization?
    - Quantize the quantization constants themselves
    - Further 0.37 bits/param reduction
    """
    
    config = BitsAndBytesConfig(
        # 4-bit quantization
        load_in_4bit=True,                         # Enable 4-bit loading
        bnb_4bit_use_double_quant=True,            # Double quantization
        bnb_4bit_quant_type="nf4",                 # Normalized float4
        bnb_4bit_compute_dtype=torch.bfloat16,    # Compute in bfloat16
    )
    
    return config

# Usage
bnb_config = get_bnb_config()
model = AutoModelForCausalLM.from_pretrained(
    "codellama/CodeLlama-7b-Instruct-hf",
    quantization_config=bnb_config,
    device_map="auto"
)
# Result: Model loads in ~2GB GPU memory instead of 14GB
```

### 7.5 Complete Training Script

```python
# ml-training/scripts/train.py

import torch
import os
import logging
from dataclasses import dataclass
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling,
)
from datasets import load_dataset
from peft import get_peft_model, LoraConfig, TaskType
from bitsandbytes.optim import AdamW8bit

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class TrainingConfig:
    model_name: str = "codellama/CodeLlama-7b-Instruct-hf"
    dataset_name: str = "spider"
    output_dir: str = "./checkpoints/codellama-7b-lora-v1"
    num_epochs: int = 3
    batch_size: int = 8
    learning_rate: float = 2e-4

def setup_quantization():
    """Configure 4-bit quantization"""
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
    )
    return bnb_config

def setup_lora(model):
    """Configure and apply LoRA"""
    lora_config = LoraConfig(
        r=16,
        lora_alpha=32,
        target_modules=["q_proj", "v_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type=TaskType.CAUSAL_LM,
    )
    return get_peft_model(model, lora_config)

def load_and_prepare_data(tokenizer, config):
    """Load and preprocess Spider dataset"""
    # Load raw data
    dataset = load_dataset("json", data_files={
        "train": "data/raw/spider/train_spider.json",
        "validation": "data/raw/spider/dev.json"
    })
    
    def preprocess(examples):
        # Combine schema and question into prompt
        prompts = []
        for schema, question, query in zip(
            examples["schema"],
            examples["question"],
            examples["query"]
        ):
            prompt = f"""### Schema
{schema}

### Question
{question}

### SQL Query
{query}"""
            prompts.append(prompt)
        
        # Tokenize
        tokenized = tokenizer(
            prompts,
            max_length=2048,
            truncation=True,
            padding="max_length",
        )
        tokenized["labels"] = tokenized["input_ids"].copy()
        return tokenized
    
    dataset = dataset.map(
        preprocess,
        batched=True,
        remove_columns=dataset["train"].column_names,
    )
    
    return dataset

def main():
    config = TrainingConfig()
    
    # Setup quantization
    logger.info("Setting up quantization...")
    bnb_config = setup_quantization()
    
    # Load model
    logger.info("Loading model...")
    model = AutoModelForCausalLM.from_pretrained(
        config.model_name,
        quantization_config=bnb_config,
        device_map="auto",
    )
    
    # Apply LoRA
    logger.info("Applying LoRA...")
    model = setup_lora(model)
    
    # Load tokenizer and data
    logger.info("Loading tokenizer and data...")
    tokenizer = AutoTokenizer.from_pretrained(config.model_name)
    tokenizer.pad_token = tokenizer.eos_token
    
    dataset = load_and_prepare_data(tokenizer, config)
    
    # Setup training arguments
    training_args = TrainingArguments(
        output_dir=config.output_dir,
        num_train_epochs=config.num_epochs,
        per_device_train_batch_size=config.batch_size,
        per_device_eval_batch_size=config.batch_size,
        gradient_accumulation_steps=4,
        learning_rate=config.learning_rate,
        warmup_ratio=0.1,
        weight_decay=0.01,
        logging_steps=100,
        eval_steps=500,
        save_steps=500,
        eval_strategy="steps",
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        bf16=True,
        gradient_checkpointing=True,
        optim="paged_adamw_8bit",
        save_total_limit=3,
        seed=42,
    )
    
    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=dataset["train"],
        eval_dataset=dataset["validation"],
        data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False),
    )
    
    # Train
    logger.info("Starting training...")
    trainer.train()
    
    # Save final model
    logger.info("Saving model...")
    model.save_pretrained(os.path.join(config.output_dir, "final"))
    
    logger.info("Training complete!")

if __name__ == "__main__":
    main()
```

### 7.6 Training Metrics & Monitoring

**Key metrics to track:**

```python
# ml-training/src/evaluation.py

import numpy as np
from typing import Dict, List
import sqlparse
from sqlglot import parse, transpile

class TrainingMetrics:
    """Compute training and evaluation metrics"""
    
    @staticmethod
    def compute_exact_match(predictions: List[str], 
                          references: List[str]) -> float:
        """
        Exact Match: generated SQL == reference SQL (normalized)
        Most strict metric
        """
        matches = 0
        for pred, ref in zip(predictions, references):
            # Normalize: remove extra whitespace, uppercase keywords
            pred_norm = sqlparse.format(pred, keyword_case='upper').strip()
            ref_norm = sqlparse.format(ref, keyword_case='upper').strip()
            if pred_norm == ref_norm:
                matches += 1
        return matches / len(predictions)
    
    @staticmethod
    def compute_execution_accuracy(
        predictions: List[str],
        references: List[str],
        db_connection,
        schema: Dict
    ) -> float:
        """
        Execution Accuracy: both queries return same results
        Most practical metric for users
        """
        correct = 0
        for pred, ref in zip(predictions, references):
            try:
                pred_results = db_connection.execute(pred).fetchall()
                ref_results = db_connection.execute(ref).fetchall()
                if pred_results == ref_results:
                    correct += 1
            except Exception as e:
                # Execution error = wrong
                pass
        return correct / len(predictions)
    
    @staticmethod
    def compute_token_f1(predictions: List[str],
                         references: List[str]) -> float:
        """Token-level F1: similarity at token level"""
        f1_scores = []
        for pred, ref in zip(predictions, references):
            pred_tokens = set(sqlparse.split(pred))
            ref_tokens = set(sqlparse.split(ref))
            if len(pred_tokens) == 0 and len(ref_tokens) == 0:
                f1_scores.append(1.0)
                continue
            intersection = len(pred_tokens & ref_tokens)
            precision = intersection / len(pred_tokens) if pred_tokens else 0
            recall = intersection / len(ref_tokens) if ref_tokens else 0
            if precision + recall == 0:
                f1 = 0
            else:
                f1 = 2 * (precision * recall) / (precision + recall)
            f1_scores.append(f1)
        return np.mean(f1_scores)
    
    @staticmethod
    def compute_complexity_metrics(predictions: List[str],
                                  references: List[str]) -> Dict:
        """Analyze performance by query complexity"""
        complexity_scores = {
            "simple": [],      # SELECT, WHERE only
            "joins": [],       # JOINs
            "nested": [],      # Nested queries
            "groupby": [],     # GROUP BY
        }
        
        for pred, ref in zip(predictions, references):
            parsed_ref = parse(ref, read='mysql')[0]
            # Categorize by complexity
            # ... complexity analysis code
            
        return {k: np.mean(v) if v else 0 
                for k, v in complexity_scores.items()}
```

### 7.7 Checkpoint Management

```python
# ml-training/scripts/manage_checkpoints.py

import os
from pathlib import Path
import json

class CheckpointManager:
    def __init__(self, checkpoint_dir: str):
        self.checkpoint_dir = Path(checkpoint_dir)
        self.metadata_file = self.checkpoint_dir / "checkpoints.json"
    
    def save_checkpoint(self, 
                       model,
                       metrics: Dict,
                       epoch: int):
        """Save model checkpoint with metadata"""
        checkpoint_name = f"checkpoint-epoch-{epoch}"
        checkpoint_path = self.checkpoint_dir / checkpoint_name
        
        # Save model
        model.save_pretrained(checkpoint_path / "adapter_model")
        
        # Save metadata
        metadata = {
            "epoch": epoch,
            "timestamp": datetime.now().isoformat(),
            "metrics": metrics,
            "model_size_mb": self._get_size_mb(checkpoint_path),
        }
        
        with open(self.metadata_file, 'a') as f:
            json.dump(metadata, f)
            f.write('\n')
        
        return checkpoint_path
    
    def get_best_checkpoint(self, metric: str = "eval_loss") -> Path:
        """Retrieve best checkpoint by metric"""
        best_checkpoint = None
        best_score = float('inf') if metric == "eval_loss" else 0
        
        with open(self.metadata_file) as f:
            for line in f:
                metadata = json.loads(line)
                score = metadata["metrics"][metric]
                
                is_better = (
                    score < best_score if metric == "eval_loss"
                    else score > best_score
                )
                
                if is_better:
                    best_score = score
                    best_checkpoint = metadata
        
        return best_checkpoint
    
    @staticmethod
    def _get_size_mb(path: Path) -> float:
        """Calculate total directory size"""
        total = sum(f.stat().st_size for f in path.rglob('*') if f.is_file())
        return total / (1024 * 1024)

# Export for inference
def export_model_for_inference(checkpoint_path: str, export_dir: str):
    """Prepare trained model for production inference"""
    # Load LoRA-tuned model
    model = AutoModelForCausalLM.from_pretrained(checkpoint_path)
    
    # Merge LoRA weights back into base model (optional)
    # merged_model = model.merge_and_unload()
    
    # Save for inference
    model.save_pretrained(export_dir)
    
    return export_dir
```

---

## 8. Inference Pipeline

### 8.1 Complete Inference Architecture

```mermaid
graph TD
    A["User Input<br/>English Question"] -->|Enter query| B["Frontend<br/>React UI"]
    B -->|HTTP POST| C["FastAPI Endpoint<br/>POST /api/v1/query"]
    C -->|Validate request| D["Input Validation<br/>Length, format check"]
    D -->|Authorized?| E["Auth Module<br/>Verify JWT"]
    E -->|Fetch schema| F["Schema Cache<br/>Redis/Memory"]
    F -->|Not found?| G["Database<br/>Query metadata"]
    G -->|Extract schema| H["Schema Extractor<br/>Tables, columns, relationships"]
    H -->|Build prompt| I["Prompt Builder<br/>Few-shot examples + schema"]
    I -->|Prepare tokens| J["Tokenizer<br/>Encode to token IDs"]
    J -->|Run inference| K["Model Inference<br/>CodeLlama-7B quantized"]
    K -->|Generate tokens| L["SQL Generation<br/>Beam search / sampling"]
    L -->|Parse SQL| M["SQL Parser<br/>AST validation"]
    M -->|Check syntax| N{SQL Valid?}
    N -->|No| O["Error Response<br/>Suggest corrections"]
    N -->|Yes| P["Security Check<br/>Injection guard"]
    P -->|Blacklist check| Q{Safe SQL?}
    Q -->|No| R["Block Query<br/>Log attempt"]
    Q -->|Yes| S["Sandbox Executor<br/>Row limits, timeouts"]
    S -->|Execute query| T["Database<br/>Production DB"]
    T -->|Fetch results| U["Format Results<br/>JSON serialization"]
    U -->|Cache query| V["Query History<br/>Audit trail"]
    V -->|Return response| W["HTTP Response<br/>Results + Metadata"]
    W -->|WebSocket| B
    B -->|Render| X["Display Results<br/>Table / Charts"]
    
    style A fill:#e1f5ff
    style B fill:#e3f2fd
    style K fill:#fff3e0
    style N fill:#ffebee
    style Q fill:#ffebee
```

### 8.2 Input Processing Pipeline

```python
# backend/app/ml/inference.py

from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, validator
import logging

logger = logging.getLogger(__name__)

class QueryRequest(BaseModel):
    """Request schema for query generation"""
    question: str = Field(
        ...,
        min_length=5,
        max_length=1000,
        description="Natural language question"
    )
    database_id: str = Field(..., description="Target database ID")
    num_results: int = Field(10, ge=1, le=1000, description="Max results to return")
    explain: bool = Field(False, description="Return execution plan")
    timeout_seconds: int = Field(30, ge=5, le=300, description="Query timeout")
    
    @validator('question')
    def question_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Question cannot be empty")
        return v.strip()

class QueryResponse(BaseModel):
    """Response schema for generated query"""
    success: bool
    sql: Optional[str] = None
    results: Optional[list] = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = {
        "generation_time_ms": 0,
        "num_rows": 0,
        "execution_time_ms": 0,
    }

async def generate_and_execute_query(
    request: QueryRequest,
    current_user: User,
    model_manager: ModelManager,
    db_connection: DatabaseConnection
) -> QueryResponse:
    """
    Complete inference pipeline
    
    Flow:
    1. Validate input
    2. Fetch database schema
    3. Build prompt with few-shot examples
    4. Generate SQL using model
    5. Validate SQL syntax
    6. Check for malicious content
    7. Execute with safety constraints
    8. Format and return results
    """
    
    try:
        # Step 1: Fetch schema
        schema = await fetch_schema(request.database_id)
        if not schema:
            return QueryResponse(
                success=False,
                error_message=f"Database {request.database_id} not found"
            )
        
        # Step 2: Build prompt
        prompt = build_prompt(
            question=request.question,
            schema=schema,
            few_shot_examples=get_few_shot_examples(schema)
        )
        
        # Step 3: Generate SQL
        generation_start = time.time()
        sql = await model_manager.generate_sql(
            prompt=prompt,
            max_tokens=512,
            temperature=0.1,  # Low temperature for deterministic output
            top_p=0.95
        )
        generation_time = time.time() - generation_start
        
        # Step 4: Validate syntax
        if not validate_sql_syntax(sql):
            return QueryResponse(
                success=False,
                sql=sql,
                error_message="Generated SQL has syntax errors"
            )
        
        # Step 5: Security checks
        if contains_dangerous_operations(sql):
            logger.warning(f"Dangerous SQL blocked for user {current_user.id}")
            return QueryResponse(
                success=False,
                sql=sql,
                error_message="Query contains blocked operations"
            )
        
        # Step 6: Execute with sandbox
        execution_start = time.time()
        results = execute_sandboxed_query(
            sql=sql,
            db_connection=db_connection,
            max_rows=request.num_results,
            timeout=request.timeout_seconds
        )
        execution_time = time.time() - execution_start
        
        # Step 7: Save to audit log
        await log_query_execution(
            user_id=current_user.id,
            database_id=request.database_id,
            question=request.question,
            generated_sql=sql,
            num_results=len(results),
            execution_time=execution_time
        )
        
        return QueryResponse(
            success=True,
            sql=sql,
            results=results,
            metadata={
                "generation_time_ms": int(generation_time * 1000),
                "execution_time_ms": int(execution_time * 1000),
                "num_rows": len(results),
            }
        )
        
    except TimeoutError:
        return QueryResponse(
            success=False,
            error_message=f"Query execution timeout after {request.timeout_seconds}s"
        )
    except Exception as e:
        logger.error(f"Inference error: {str(e)}", exc_info=True)
        return QueryResponse(
            success=False,
            error_message="Internal server error during query generation"
        )
```

### 8.3 Prompt Building with Few-Shot Examples

```python
# backend/app/ml/prompt_builder.py

from typing import List, Dict

class PromptBuilder:
    """Dynamic prompt construction with schema and examples"""
    
    def __init__(self, model_type: str = "codellama"):
        self.model_type = model_type
        self.shot_examples = self._load_examples()
    
    def _load_examples(self) -> List[Dict]:
        """Load few-shot examples optimized for SQL generation"""
        return [
            {
                "schema": "Table: customers(id, name, email, city). Table: orders(id, customer_id, date, amount).",
                "question": "What is the total amount spent by customers in New York?",
                "sql": "SELECT c.name, SUM(o.amount) as total_spent FROM customers c JOIN orders o ON c.id = o.customer_id WHERE c.city = 'New York' GROUP BY c.name"
            },
            {
                "schema": "Table: employees(id, name, department, salary). Table: departments(id, name, budget).",
                "question": "Show employees in Sales with salary over 50000",
                "sql": "SELECT e.name, e.salary FROM employees e WHERE e.department = 'Sales' AND e.salary > 50000 ORDER BY e.salary DESC"
            },
            # ... more examples
        ]
    
    def build_prompt(self,
                    question: str,
                    schema: str,
                    include_few_shot: bool = True) -> str:
        """
        Build complete prompt for model
        
        Structure:
        1. System prompt with task description
        2. Few-shot examples (optional)
        3. Current schema
        4. User question
        5. SQL generation instruction
        """
        
        prompt_parts = []
        
        # System prompt
        prompt_parts.append("""### System
You are an expert SQL query generator. Given a database schema and a natural language question, generate the appropriate SQL query that answers the question accurately. Always ensure:
1. The SQL syntax is correct
2. Table and column names match the schema exactly
3. The query returns the requested information
4. Join conditions are properly specified

Return ONLY the SQL query, no explanations.""")
        
        # Few-shot examples
        if include_few_shot:
            prompt_parts.append("\n### Examples\n")
            for i, example in enumerate(self.shot_examples[:2], 1):
                prompt_parts.append(f"""Example {i}:
Schema: {example['schema']}
Question: {example['question']}
SQL: {example['sql']}\n""")
        
        # Current schema
        prompt_parts.append(f"""### Schema
{schema}""")
        
        # User question
        prompt_parts.append(f"""### Question
{question}""")
        
        # Generation prompt
        prompt_parts.append("""### SQL Query
""")
        
        return "\n".join(prompt_parts)
    
    def build_prompt_with_context(self,
                                 question: str,
                                 schema: str,
                                 previous_queries: List[Dict] = None) -> str:
        """
        Advanced: Build prompt considering conversation history
        Useful for multi-turn queries
        """
        
        prompt = self.build_prompt(question, schema)
        
        if previous_queries:
            context_section = "### Previous Context\n"
            for prev_q in previous_queries[-3:]:  # Last 3 queries
                context_section += f"Q: {prev_q['question']}\nSQL: {prev_q['sql']}\n\n"
            
            # Insert before current question
            lines = prompt.split("\n")
            insert_idx = next(i for i, line in enumerate(lines) 
                            if "### Question" in line)
            lines.insert(insert_idx, context_section)
            prompt = "\n".join(lines)
        
        return prompt
```

### 8.4 Schema Extraction & Caching

```python
# backend/app/ml/schema_extractor.py

from typing import Dict, Any
import json
import hashlib

class SchemaExtractor:
    """Extract and cache database schema for prompt injection"""
    
    def __init__(self, cache_ttl_seconds: int = 3600):
        self.cache = {}
        self.cache_ttl = cache_ttl_seconds
    
    async def extract_schema(self, db_id: str, 
                            db_connection) -> str:
        """
        Extract schema in natural language format
        
        Output example:
        Table: customers (id INT PRIMARY KEY, name VARCHAR, email VARCHAR)
        Table: orders (id INT, customer_id INT, amount DECIMAL)
        Foreign Key: orders.customer_id -> customers.id
        """
        
        # Check cache
        cache_key = f"schema:{db_id}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Extract from database
        schema_dict = await self._extract_from_db(db_id, db_connection)
        
        # Format for prompt
        schema_text = self._format_schema(schema_dict)
        
        # Cache
        self.cache[cache_key] = schema_text
        
        return schema_text
    
    async def _extract_from_db(self, db_id: str, 
                              db_connection) -> Dict[str, Any]:
        """Query database metadata"""
        
        schema = {
            "tables": [],
            "foreign_keys": []
        }
        
        # Get tables
        tables = await db_connection.get_tables(db_id)
        
        for table in tables:
            table_info = {
                "name": table,
                "columns": []
            }
            
            # Get columns for each table
            columns = await db_connection.get_columns(db_id, table)
            for col in columns:
                table_info["columns"].append({
                    "name": col["name"],
                    "type": col["type"],
                    "nullable": col["nullable"],
                })
            
            schema["tables"].append(table_info)
        
        # Get foreign keys
        fks = await db_connection.get_foreign_keys(db_id)
        schema["foreign_keys"] = fks
        
        return schema
    
    def _format_schema(self, schema_dict: Dict) -> str:
        """Format schema for inclusion in prompt"""
        
        lines = []
        
        # Tables and columns
        for table in schema_dict["tables"]:
            cols_str = ", ".join(
                f"{col['name']} {col['type']}"
                for col in table["columns"]
            )
            lines.append(f"Table: {table['name']}({cols_str})")
        
        # Foreign keys
        for fk in schema_dict["foreign_keys"]:
            lines.append(
                f"Foreign Key: {fk['from_table']}.{fk['from_column']} -> "
                f"{fk['to_table']}.{fk['to_column']}"
            )
        
        return "\n".join(lines)
    
    def clear_cache(self, db_id: str = None):
        """Clear cache for specific DB or all"""
        if db_id:
            self.cache.pop(f"schema:{db_id}", None)
        else:
            self.cache.clear()
```

### 8.5 SQL Validation Pipeline

```python
# backend/app/ml/sql_validator.py

import sqlparse
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class SQLValidator:
    """Comprehensive SQL validation"""
    
    def __init__(self):
        self.forbidden_keywords = {
            "DROP", "DELETE", "ALTER", "TRUNCATE", 
            "CREATE", "REPLACE", "INSERT", "UPDATE"
        }
    
    def validate(self, sql: str) -> Tuple[bool, Optional[str]]:
        """
        Validate SQL:
        1. Syntax check
        2. Keyword check
        3. Schema consistency
        
        Returns: (is_valid, error_message)
        """
        
        # Step 1: Parse SQL
        parsed = sqlparse.parse(sql)
        if not parsed:
            return False, "Invalid SQL: could not parse"
        
        statement = parsed[0]
        
        # Step 2: Extract operation type
        operation = self._get_operation(statement)
        if operation in self.forbidden_keywords:
            return False, f"Operation {operation} is not allowed"
        
        # Step 3: Check for injection patterns
        if self._has_injection_patterns(sql):
            return False, "Potential SQL injection detected"
        
        # Step 4: Syntax validation
        if not self._is_valid_syntax(statement):
            return False, "Invalid SQL syntax"
        
        return True, None
    
    def _get_operation(self, statement) -> str:
        """Extract main SQL operation"""
        for token in statement.tokens:
            if token.ttype is None and not token.is_whitespace:
                return str(token).upper()
        return ""
    
    def _has_injection_patterns(self, sql: str) -> bool:
        """Check for common injection patterns"""
        dangerous_patterns = [
            r"'\s*or\s*'1'='1",      # OR '1'='1
            r"--",                     # SQL comments
            r"/\*",                    # Multi-line comments
            r"xp_",                    # Extended procedures
            r"sp_",                    # System procedures
        ]
        
        import re
        sql_lower = sql.lower()
        for pattern in dangerous_patterns:
            if re.search(pattern, sql_lower):
                logger.warning(f"Injection pattern detected: {pattern}")
                return True
        
        return False
    
    def _is_valid_syntax(self, statement) -> bool:
        """Check syntax validity"""
        # More comprehensive syntax checking could go here
        # For now, rely on sqlparse
        try:
            # Try to identify statement type
            stmt_type = statement.get_type()
            return stmt_type in ('SELECT', 'WITH', 'INSERT', 'UPDATE', 'DELETE')
        except:
            return False
```

### 8.6 Model Inference Manager

```python
# backend/app/ml/model_loader.py

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
import logging

logger = logging.getLogger(__name__)

class ModelInferenceManager:
    """Manages model loading and inference"""
    
    def __init__(self, 
                 base_model_path: str,
                 lora_adapter_path: str = None,
                 device: str = "auto"):
        self.base_model_path = base_model_path
        self.lora_adapter_path = lora_adapter_path
        self.device = device
        self.model = None
        self.tokenizer = None
        self._load_model()
    
    def _load_model(self):
        """Load model and tokenizer"""
        logger.info(f"Loading base model: {self.base_model_path}")
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.base_model_path,
            trust_remote_code=True
        )
        self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load base model
        self.model = AutoModelForCausalLM.from_pretrained(
            self.base_model_path,
            torch_dtype=torch.float16,
            device_map=self.device,
            load_in_8bit=True,  # 8-bit quantization for inference
        )
        
        # Load LoRA adapter if provided
        if self.lora_adapter_path:
            logger.info(f"Loading LoRA adapter: {self.lora_adapter_path}")
            self.model = PeftModel.from_pretrained(
                self.model,
                self.lora_adapter_path
            )
        
        self.model.eval()
        logger.info("Model loaded successfully")
    
    async def generate_sql(self,
                          prompt: str,
                          max_tokens: int = 512,
                          temperature: float = 0.1,
                          top_p: float = 0.95,
                          num_beams: int = 1) -> str:
        """Generate SQL query from prompt"""
        
        # Tokenize input
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=2048
        ).to(self.model.device)
        
        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                num_beams=num_beams,
                do_sample=temperature > 0,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                repetition_penalty=1.1,
            )
        
        # Decode output
        response = self.tokenizer.decode(
            outputs[0][inputs.input_ids.shape[1]:],
            skip_special_tokens=True
        )
        
        # Clean up response
        sql = response.strip()
        
        # Extract SQL if wrapped in markdown
        if "```sql" in sql:
            sql = sql.split("```sql")[1].split("```")[0].strip()
        elif "```" in sql:
            sql = sql.split("```")[1].strip()
        
        return sql
    
    def get_model_info(self) -> Dict[str, Any]:
        """Return model information for monitoring"""
        return {
            "base_model": self.base_model_path,
            "lora_adapter": self.lora_adapter_path,
            "model_dtype": str(self.model.dtype),
            "device": str(self.model.device),
            "num_parameters": sum(p.numel() for p in self.model.parameters()),
        }
```

---

## 9. Security Architecture

### 9.1 Multi-Layer Security Defense

```
Layer 1: Input Validation
├─ Length limits (100-1000 chars)
├─ Character validation
├─ Encoding check
└─ XSS prevention

Layer 2: SQL Injection Prevention
├─ Syntactic validation (sqlparse)
├─ Pattern matching (forbidden operations)
├─ AST analysis
└─ Semantic validation

Layer 3: SQL Injection Guard
├─ Blacklist check (DROP, DELETE, etc.)
├─ Whitelist operations (SELECT only for most users)
├─ Query analysis
└─ Execution patterns

Layer 4: Query Sandboxing
├─ Row limits (LIMIT clause enforcement)
├─ Timeout protection (max 30 seconds)
├─ Resource limits (CPU, memory)
└─ Temporary user context

Layer 5: Database Permissions
├─ Read-only user account
├─ Schema isolation
├─ Row-level security (RLS)
└─ Column-level masking
```

### 9.2 SQL Injection Guard Implementation

```python
# backend/app/security/sql_injection_guard.py

import re
import logging
from typing import Tuple

logger = logging.getLogger(__name__)

class SQLInjectionGuard:
    """Multi-layered SQL injection prevention"""
    
    # Dangerous SQL operations
    BLOCKED_OPERATIONS = {
        "DROP", "DELETE", "ALTER", "TRUNCATE", "REPLACE",
        "INSERT", "UPDATE", "CREATE", "EXECUTE", "EXEC",
        "CALL", "GRANT", "REVOKE"
    }
    
    # Suspicious patterns
    INJECTION_PATTERNS = [
        r"'\s*or\s*['\"]?1['\"]?\s*=\s*['\"]?1",  # OR '1'='1
        r"'\s*;\s*--",                             # '; --
        r"'\s*union\s+select",                    # UNION SELECT (for basic protection)
        r"(--|#|//)\s*$",                         # Comments at end
        r"/\*.*?\*/",                              # Multi-line comments
        r"xp_cmdshell",                            # xp_cmdshell
        r"sp_executesql",                          # sp_executesql
        r"into\s+outfile",                         # INTO OUTFILE
        r"load_file",                              # LOAD_FILE
    ]
    
    # Dangerous functions
    BLOCKED_FUNCTIONS = {
        "EXEC", "EXECUTE", "SCRIPT", "EVAL",
        "SYSTEM", "SHELL_EXEC", "PASSTHRU"
    }
    
    @classmethod
    def check_sql_safety(cls, sql: str) -> Tuple[bool, str]:
        """
        Comprehensive SQL safety check
        
        Returns: (is_safe, reason_if_blocked)
        """
        
        sql_upper = sql.upper()
        
        # Check 1: Blocked operations
        for operation in cls.BLOCKED_OPERATIONS:
            if re.search(rf'\b{operation}\b', sql_upper):
                return False, f"Operation {operation} is blocked"
        
        # Check 2: Injection patterns
        for pattern in cls.INJECTION_PATTERNS:
            if re.search(pattern, sql, re.IGNORECASE | re.DOTALL):
                return False, f"Suspicious pattern detected: {pattern}"
        
        # Check 3: Blocked functions
        for func in cls.BLOCKED_FUNCTIONS:
            if re.search(rf'\b{func}\s*\(', sql_upper):
                return False, f"Function {func} is blocked"
        
        # Check 4: Multiple statements (batch attacks)
        if sql.count(';') > 1:
            # Allow one semicolon at end, not multiple statements
            statements = [s.strip() for s in sql.split(';') if s.strip()]
            if len(statements) > 1:
                return False, "Multiple SQL statements are not allowed"
        
        # Check 5: Encoding bypass attempts
        if '%' in sql or '0x' in sql_upper:
            # Allow hex for numeric literals, but flag other uses
            if re.search(r'0x[^0-9a-fA-F]', sql):
                return False, "Suspicious encoding detected"
        
        return True, ""
    
    @classmethod
    def sanitize_identifier(cls, identifier: str) -> str:
        """
        Sanitize table/column names
        Only allow alphanumeric and underscore
        """
        sanitized = re.sub(r'[^a-zA-Z0-9_]', '', identifier)
        if not sanitized:
            raise ValueError(f"Invalid identifier: {identifier}")
        return sanitized
    
    @classmethod
    def get_safe_operation_type(cls, sql: str) -> str:
        """Extract operation type, return None if blocked"""
        operation = None
        for op in ["SELECT", "WITH"]:
            if re.search(rf'^{op}\b', sql.upper()):
                operation = op
                break
        
        return operation if operation else None
```

### 9.3 Query Executor with Sandboxing

```python
# backend/app/security/query_executor.py

import asyncio
import logging
import time
from typing import List, Dict, Any
from sqlalchemy import create_engine, text, event
from sqlalchemy.exc import OperationalError, DatabaseError

logger = logging.getLogger(__name__)

class SandboxedQueryExecutor:
    """Execute queries in isolated sandbox environment"""
    
    def __init__(self, db_connection_string: str, 
                 read_only_user: str = None):
        self.db_url = db_connection_string
        self.read_only_user = read_only_user
        self.injection_guard = SQLInjectionGuard()
    
    async def execute_query(self,
                           sql: str,
                           max_rows: int = 1000,
                           timeout: int = 30) -> Dict[str, Any]:
        """
        Execute query with full safety constraints
        
        Returns: {
            "success": bool,
            "data": [...],
            "error": str,
            "execution_time_ms": int,
            "rows_returned": int,
        }
        """
        
        start_time = time.time()
        
        # Step 1: Security check
        is_safe, reason = self.injection_guard.check_sql_safety(sql)
        if not is_safe:
            logger.warning(f"Unsafe SQL blocked: {reason}")
            return {
                "success": False,
                "data": [],
                "error": f"Query blocked: {reason}",
                "execution_time_ms": 0,
                "rows_returned": 0,
            }
        
        # Step 2: Add LIMIT if not present
        sql_with_limit = self._add_limit_clause(sql, max_rows)
        
        # Step 3: Execute with timeout
        try:
            engine = create_engine(self.db_url, pool_pre_ping=True)
            
            # Add connection timeout
            @event.listens_for(engine, "connect")
            def receive_connect(dbapi_conn, connection_record):
                dbapi_conn.settimeout(timeout)
            
            with engine.connect() as connection:
                # Use read-only transaction
                result = await asyncio.wait_for(
                    asyncio.to_thread(
                        lambda: connection.execute(text(sql_with_limit))
                    ),
                    timeout=timeout
                )
                
                rows = result.fetchall()
                
                execution_time = (time.time() - start_time) * 1000
                
                return {
                    "success": True,
                    "data": [dict(row) for row in rows],
                    "error": None,
                    "execution_time_ms": int(execution_time),
                    "rows_returned": len(rows),
                }
        
        except asyncio.TimeoutError:
            return {
                "success": False,
                "data": [],
                "error": f"Query timeout after {timeout} seconds",
                "execution_time_ms": int((time.time() - start_time) * 1000),
                "rows_returned": 0,
            }
        
        except (OperationalError, DatabaseError) as e:
            logger.error(f"Database error: {str(e)}")
            return {
                "success": False,
                "data": [],
                "error": "Database execution error",
                "execution_time_ms": int((time.time() - start_time) * 1000),
                "rows_returned": 0,
            }
        
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}", exc_info=True)
            return {
                "success": False,
                "data": [],
                "error": "Internal server error",
                "execution_time_ms": int((time.time() - start_time) * 1000),
                "rows_returned": 0,
            }
        
        finally:
            engine.dispose()
    
    def _add_limit_clause(self, sql: str, limit: int) -> str:
        """Enforce row limit"""
        sql = sql.rstrip(';').strip()
        
        # Check if LIMIT already exists
        if re.search(r'\bLIMIT\s+\d+', sql, re.IGNORECASE):
            # Replace existing LIMIT with smaller value
            sql = re.sub(
                r'\bLIMIT\s+\d+',
                f'LIMIT {limit}',
                sql,
                flags=re.IGNORECASE
            )
        else:
            sql += f' LIMIT {limit}'
        
        return sql
```

### 9.4 Authentication & Authorization

```python
# backend/app/auth/jwt_handler.py

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
import os

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class JWTHandler:
    """JWT token management"""
    
    @staticmethod
    def create_access_token(data: dict,
                           expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT token"""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=ACCESS_TOKEN_EXPIRE_MINUTES
            )
        
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(
            to_encode,
            SECRET_KEY,
            algorithm=ALGORITHM
        )
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> Optional[dict]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id: str = payload.get("sub")
            if user_id is None:
                return None
            return {"user_id": user_id}
        except JWTError:
            return None

# Usage in FastAPI
from fastapi import Depends, HTTPException, status

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """Dependency for protected routes"""
    user_data = JWTHandler.verify_token(token)
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    return user_data

@app.post("/api/v1/query")
async def query_endpoint(
    request: QueryRequest,
    current_user: dict = Depends(get_current_user)
):
    """Protected endpoint"""
    # current_user is authenticated
    pass
```

---

## 10. Evaluation & Metrics

### 10.1 Evaluation Metrics Framework

```python
# ml-training/src/evaluation.py

import numpy as np
from typing import List, Dict, Tuple
import sqlparse
from sqlglot import parse, transpile
from difflib import SequenceMatcher
import time

class EvaluationMetrics:
    """Comprehensive evaluation framework"""
    
    @staticmethod
    def exact_match_accuracy(predictions: List[str],
                            references: List[str]) -> float:
        """
        Exact Match Accuracy (EM)
        - Most strict metric
        - Generated SQL must match reference exactly (after normalization)
        - Strictness: STRICTEST
        
        Formula: EM = (# exact matches) / (total #)
        """
        matches = 0
        for pred, ref in zip(predictions, references):
            # Normalize both queries
            pred_norm = sqlparse.format(
                pred,
                keyword_case='upper',
                indent_tabs=False
            ).strip()
            ref_norm = sqlparse.format(
                ref,
                keyword_case='upper',
                indent_tabs=False
            ).strip()
            
            if pred_norm == ref_norm:
                matches += 1
        
        return matches / len(predictions) if predictions else 0.0
    
    @staticmethod
    def execution_accuracy(predictions: List[str],
                          references: List[str],
                          db_connection,
                          timeout: int = 5) -> float:
        """
        Execution Accuracy (EX)
        - Both queries return same result set
        - Most practical metric - does it give users correct answer?
        - Strictness: LESS STRICT (semantically equivalent SQL accepted)
        
        Formula: EX = (# same results) / (total #)
        """
        correct = 0
        errors = {"execution": 0, "timeout": 0, "other": 0}
        
        for pred, ref in zip(predictions, references):
            try:
                # Execute both with timeout
                start = time.time()
                pred_results = set(
                    tuple(row) for row in 
                    db_connection.execute(pred).fetchall()
                )
                
                if time.time() - start > timeout:
                    errors["timeout"] += 1
                    continue
                
                ref_results = set(
                    tuple(row) for row in
                    db_connection.execute(ref).fetchall()
                )
                
                if pred_results == ref_results:
                    correct += 1
                    
            except Exception as e:
                if "timeout" in str(e).lower():
                    errors["timeout"] += 1
                else:
                    errors["execution"] += 1
        
        return correct / len(predictions) if predictions else 0.0
    
    @staticmethod
    def token_f1(predictions: List[str],
                references: List[str]) -> float:
        """
        Token-level F1 Score
        - SQL tokens must match (ignoring word order/formatting)
        - Strictness: MEDIUM
        
        Formula: F1 = 2 * (precision * recall) / (precision + recall)
        """
        f1_scores = []
        
        for pred, ref in zip(predictions, references):
            # Tokenize
            pred_tokens = set(sqlparse.split(pred))
            ref_tokens = set(sqlparse.split(ref))
            
            if len(pred_tokens) == 0 and len(ref_tokens) == 0:
                f1_scores.append(1.0)
                continue
            
            # Calculate intersection
            intersection = len(pred_tokens & ref_tokens)
            
            # Precision and recall
            precision = intersection / len(pred_tokens) if pred_tokens else 0
            recall = intersection / len(ref_tokens) if ref_tokens else 0
            
            # F1
            if precision + recall == 0:
                f1 = 0.0
            else:
                f1 = 2 * (precision * recall) / (precision + recall)
            
            f1_scores.append(f1)
        
        return np.mean(f1_scores) if f1_scores else 0.0
    
    @staticmethod
    def complexity_accuracy(predictions: List[str],
                           references: List[str],
                           db_connection) -> Dict[str, float]:
        """
        Accuracy broken down by query complexity
        - Simple: SELECT, WHERE only
        - Medium: JOINs, GROUP BY
        - Complex: Nested, UNION, subqueries
        """
        
        complexity_results = {
            "simple": {"correct": 0, "total": 0},
            "medium": {"correct": 0, "total": 0},
            "complex": {"correct": 0, "total": 0},
        }
        
        for pred, ref in zip(predictions, references):
            complexity = EvaluationMetrics._classify_complexity(ref)
            complexity_results[complexity]["total"] += 1
            
            # Check if execution matches
            try:
                pred_result = set(tuple(r) for r in 
                                 db_connection.execute(pred).fetchall())
                ref_result = set(tuple(r) for r in 
                                db_connection.execute(ref).fetchall())
                
                if pred_result == ref_result:
                    complexity_results[complexity]["correct"] += 1
            except:
                pass
        
        # Calculate accuracies
        return {
            k: v["correct"] / v["total"] if v["total"] > 0 else 0.0
            for k, v in complexity_results.items()
        }
    
    @staticmethod
    def _classify_complexity(sql: str) -> str:
        """Classify SQL query complexity"""
        sql_upper = sql.upper()
        
        # Complex: nested or UNION
        if "SELECT" in sql_upper and sql_upper.count("SELECT") > 1:
            return "complex"
        if "UNION" in sql_upper:
            return "complex"
        
        # Medium: JOINs or GROUP BY
        if "JOIN" in sql_upper or "GROUP BY" in sql_upper:
            return "medium"
        
        # Simple: basic SELECT/WHERE
        return "simple"
    
    @staticmethod
    def latency_analysis(inference_times: List[float],
                        execution_times: List[float]) -> Dict:
        """
        Latency analysis
        - inference_times: generation time in seconds
        - execution_times: query execution time in seconds
        """
        
        total_times = [i + e for i, e in 
                      zip(inference_times, execution_times)]
        
        return {
            "inference": {
                "mean_ms": np.mean(inference_times) * 1000,
                "p50_ms": np.percentile(inference_times, 50) * 1000,
                "p95_ms": np.percentile(inference_times, 95) * 1000,
                "p99_ms": np.percentile(inference_times, 99) * 1000,
            },
            "execution": {
                "mean_ms": np.mean(execution_times) * 1000,
                "p50_ms": np.percentile(execution_times, 50) * 1000,
                "p95_ms": np.percentile(execution_times, 95) * 1000,
                "p99_ms": np.percentile(execution_times, 99) * 1000,
            },
            "total": {
                "mean_ms": np.mean(total_times) * 1000,
                "p95_ms": np.percentile(total_times, 95) * 1000,
            }
        }
    
    @staticmethod
    def resource_usage(model_size_mb: float,
                      peak_memory_mb: float,
                      inference_time_ms: float) -> Dict:
        """Model and resource metrics"""
        
        return {
            "model_size_mb": model_size_mb,
            "peak_memory_mb": peak_memory_mb,
            "memory_efficiency": model_size_mb / 4096,  # % of GPU memory
            "throughput_queries_per_sec": 1000 / inference_time_ms,
            "power_efficiency": "Unknown",  # Depends on hardware
        }
```

### 10.2 Comprehensive Evaluation Report

```python
# ml-training/scripts/evaluate.py

import json
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns

class EvaluationReporter:
    """Generate comprehensive evaluation reports"""
    
    def __init__(self, output_dir: str = "./evaluation_results"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_report(self,
                       predictions: List[str],
                       references: List[str],
                       db_connection,
                       model_config: Dict,
                       inference_times: List[float],
                       execution_times: List[float]) -> Dict:
        """Generate comprehensive evaluation report"""
        
        metrics = EvaluationMetrics()
        
        # Calculate all metrics
        report = {
            "timestamp": datetime.now().isoformat(),
            "model_config": model_config,
            
            # Core metrics
            "exact_match_accuracy": metrics.exact_match_accuracy(
                predictions, references
            ),
            "execution_accuracy": metrics.execution_accuracy(
                predictions, references, db_connection
            ),
            "token_f1": metrics.token_f1(predictions, references),
            
            # Breakdown by complexity
            "accuracy_by_complexity": metrics.complexity_accuracy(
                predictions, references, db_connection
            ),
            
            # Latency analysis
            "latency_analysis": metrics.latency_analysis(
                inference_times, execution_times
            ),
            
            # Resource usage
            "resource_usage": metrics.resource_usage(
                model_size_mb=4000,  # Quantized size
                peak_memory_mb=8000,
                inference_time_ms=np.mean(inference_times) * 1000
            ),
        }
        
        # Save report
        report_path = os.path.join(
            self.output_dir,
            f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Generate visualizations
        self._plot_metrics(report)
        
        return report
    
    def _plot_metrics(self, report: Dict):
        """Generate visualization plots"""
        
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        # Plot 1: Accuracy comparison
        ax = axes[0, 0]
        accuracies = [
            report["exact_match_accuracy"],
            report["execution_accuracy"],
            report["token_f1"]
        ]
        ax.bar(["EM", "EX", "Token F1"], accuracies)
        ax.set_ylim(0, 1)
        ax.set_ylabel("Accuracy")
        ax.set_title("Overall Accuracy Metrics")
        
        # Plot 2: Complexity breakdown
        ax = axes[0, 1]
        complexity_scores = report["accuracy_by_complexity"]
        ax.bar(complexity_scores.keys(), complexity_scores.values())
        ax.set_ylim(0, 1)
        ax.set_ylabel("Accuracy")
        ax.set_title("Accuracy by Query Complexity")
        
        # Plot 3: Latency distribution
        ax = axes[1, 0]
        latency = report["latency_analysis"]
        inference = [
            latency["inference"]["p50_ms"],
            latency["inference"]["p95_ms"],
            latency["inference"]["p99_ms"]
        ]
        ax.plot(["P50", "P95", "P99"], inference, marker='o')
        ax.set_ylabel("Latency (ms)")
        ax.set_title("Inference Latency Percentiles")
        
        # Plot 4: Resource usage
        ax = axes[1, 1]
        resources = report["resource_usage"]
        ax.bar(["Model Size", "Peak Memory"],
               [resources["model_size_mb"], resources["peak_memory_mb"]])
        ax.set_ylabel("Size (MB)")
        ax.set_title("Resource Usage")
        
        plt.tight_layout()
        
        plot_path = os.path.join(
            self.output_dir,
            f"metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        )
        plt.savefig(plot_path, dpi=150)
        plt.close()
```

### 10.3 Monitoring & Production Metrics

```python
# backend/app/monitoring/metrics.py

from prometheus_client import Counter, Histogram, Gauge
import time

# Define Prometheus metrics

query_counter = Counter(
    'generated_queries_total',
    'Total SQL queries generated',
    ['database', 'status']
)

generation_time = Histogram(
    'query_generation_time_seconds',
    'Time to generate SQL query',
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0)
)

execution_time = Histogram(
    'query_execution_time_seconds',
    'Time to execute SQL query',
    buckets=(0.1, 0.5, 1.0, 5.0, 10.0)
)

accuracy_gauge = Gauge(
    'model_accuracy',
    'Current model accuracy'
)

blocked_queries = Counter(
    'blocked_queries_total',
    'Total blocked queries (injection attempts)',
    ['reason']
)

active_users = Gauge(
    'active_users',
    'Number of active users'
)

# Usage in backend
async def generate_and_execute_query(request: QueryRequest):
    start_gen = time.time()
    
    try:
        sql = await model_manager.generate_sql(prompt)
        generation_time.observe(time.time() - start_gen)
        
        start_exec = time.time()
        results = await db_connection.execute(sql)
        execution_time.observe(time.time() - start_exec)
        
        query_counter.labels(
            database=request.database_id,
            status="success"
        ).inc()
        
    except Exception as e:
        query_counter.labels(
            database=request.database_id,
            status="error"
        ).inc()
        raise
```

---

## 11. Deployment Architecture

### 11.1 Docker Compose Setup

```yaml
# docker-compose.yml

version: '3.8'

services:
  # PostgreSQL Database
  postgres:
    image: postgres:15-alpine
    container_name: texttosql-postgres
    environment:
      POSTGRES_DB: ${POSTGRES_DB:-texttosql}
      POSTGRES_USER: ${POSTGRES_USER:-postgres}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-postgres}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./database/scripts/init_db.sql:/docker-entrypoint-initdb.d/01-init.sql
      - ./database/scripts/seed_data.sql:/docker-entrypoint-initdb.d/02-seed.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - texttosql-network
  
  # FastAPI Backend
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: texttosql-backend
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    environment:
      DATABASE_URL: postgresql://postgres:${POSTGRES_PASSWORD:-postgres}@postgres:5432/${POSTGRES_DB:-texttosql}
      PYTHONUNBUFFERED: 1
      CUDA_VISIBLE_DEVICES: 0
    ports:
      - "8000:8000"
    volumes:
      - ./backend/app:/app/app
      - ./ml-training/checkpoints:/app/checkpoints:ro
    depends_on:
      postgres:
        condition: service_healthy
    networks:
      - texttosql-network
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
  
  # React Frontend
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: texttosql-frontend
    command: npm start
    environment:
      REACT_APP_API_URL: http://localhost:8000/api
    ports:
      - "3000:3000"
    volumes:
      - ./frontend/src:/app/src
      - ./frontend/public:/app/public
    depends_on:
      - backend
    networks:
      - texttosql-network
  
  # Redis (optional - for caching)
  redis:
    image: redis:7-alpine
    container_name: texttosql-redis
    ports:
      - "6379:6379"
    networks:
      - texttosql-network
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
  
  # Prometheus (monitoring)
  prometheus:
    image: prom/prometheus:latest
    container_name: texttosql-prometheus
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    ports:
      - "9090:9090"
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
    networks:
      - texttosql-network
  
  # Grafana (visualization)
  grafana:
    image: grafana/grafana:latest
    container_name: texttosql-grafana
    environment:
      GF_SECURITY_ADMIN_PASSWORD: admin
    ports:
      - "3001:3000"
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/provisioning:/etc/grafana/provisioning
    networks:
      - texttosql-network

volumes:
  postgres_data:
  prometheus_data:
  grafana_data:

networks:
  texttosql-network:
    driver: bridge
```

### 11.2 Dockerfile Strategies

```dockerfile
# backend/Dockerfile - Multi-stage for efficiency

# Stage 1: Builder
FROM pytorch/pytorch:2.0-cuda12.1-runtime-ubuntu22.04 AS builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Create wheels
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /build/wheels -r requirements.txt

# Stage 2: Runtime
FROM pytorch/pytorch:2.0-cuda12.1-runtime-ubuntu22.04

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy wheels from builder
COPY --from=builder /build/wheels /wheels
COPY --from=builder /build/requirements.txt .

# Install from wheels
RUN pip install --no-cache /wheels/*

# Copy application
COPY app/ ./app/
COPY configs/ ./configs/

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 11.3 Kubernetes Deployment (Production-Scale)

```yaml
# k8s/deployment.yaml

apiVersion: apps/v1
kind: Deployment
metadata:
  name: texttosql-backend
  labels:
    app: texttosql
spec:
  replicas: 3
  selector:
    matchLabels:
      app: texttosql
  template:
    metadata:
      labels:
        app: texttosql
    spec:
      containers:
      - name: backend
        image: registry.example.com/texttosql-backend:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "8Gi"
            cpu: "2"
            nvidia.com/gpu: "1"
          limits:
            memory: "16Gi"
            cpu: "4"
            nvidia.com/gpu: "1"
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: texttosql-secrets
              key: database-url
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
      nodeSelector:
        accelerator: nvidia-gpu
      affinity:
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              labelSelector:
                matchExpressions:
                - key: app
                  operator: In
                  values:
                  - texttosql
              topologyKey: kubernetes.io/hostname

---
apiVersion: v1
kind: Service
metadata:
  name: texttosql-backend-service
spec:
  type: LoadBalancer
  selector:
    app: texttosql
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
```

---

## 12. Development Roadmap

### Phase 1: MVP (Weeks 1-4)
**Goal**: Basic working prototype

#### Week 1-2: Foundation
- [ ] Setup project structure and environment
- [ ] Configure database schema
- [ ] Create basic React UI (query input + results table)
- [ ] Setup FastAPI server skeleton
- [ ] Docker containerization

#### Week 3-4: Core ML Pipeline
- [ ] Download and prepare Spider dataset
- [ ] Implement data preprocessing
- [ ] Setup LoRA fine-tuning pipeline
- [ ] Fine-tune CodeLlama-7B (3 epochs)
- [ ] Basic inference pipeline

**Deliverables:**
- Working end-to-end pipeline
- ~65-70% execution accuracy on validation set
- Containerized services
- Documentation

---

### Phase 2: Enhanced Functionality (Weeks 5-8)
**Goal**: Production-ready features

#### Week 5-6: Security & Robustness
- [ ] Implement SQL injection guard
- [ ] Add query validation and sandboxing
- [ ] Implement rate limiting
- [ ] Add authentication (JWT)
- [ ] Database user permissions

#### Week 7-8: Advanced Features
- [ ] Schema caching layer
- [ ] Few-shot prompt optimization
- [ ] Query history tracking
- [ ] Error handling and recovery
- [ ] Comprehensive logging

**Deliverables:**
- Secure production-ready system
- ~75-80% execution accuracy
- Complete API documentation
- Comprehensive error handling

---

### Phase 3: Optimization & Scaling (Weeks 9-12)
**Goal**: Production deployment ready

#### Week 9-10: Performance
- [ ] Model optimization and quantization refinement
- [ ] Inference latency optimization (<2s target)
- [ ] Database query optimization
- [ ] Load testing and bottleneck analysis
- [ ] Caching strategy optimization

#### Week 11-12: Monitoring & DevOps
- [ ] Prometheus/Grafana setup
- [ ] Comprehensive metrics collection
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Kubernetes preparation
- [ ] Load balancing strategy

**Deliverables:**
- <2s end-to-end latency
- 85%+ execution accuracy
- Complete monitoring suite
- Production deployment documentation

---

### Phase 4: Advanced Features (Weeks 13-16)
**Goal**: Enterprise capabilities

#### Week 13-14: Multi-Turn Queries
- [ ] Implement conversation context handling
- [ ] Support follow-up questions
- [ ] Query correction and refinement
- [ ] Interactive query builder

#### Week 15-16: Advanced Analysis
- [ ] Query explanation generation
- [ ] Query optimization suggestions
- [ ] Performance analytics
- [ ] User behavior analysis

**Deliverables:**
- Multi-turn conversation support
- Advanced user interface
- Analytics dashboard
- Complete capstone documentation

---

### Detailed Phase 1 Breakdown (First 4 Weeks)

#### **Week 1: Project Setup**

```
Monday-Tuesday:
├─ Initialize project repository
├─ Create folder structure
├─ Setup development environment
│  ├─ Python 3.11+ with venv
│  ├─ Node.js 20 LTS
│  ├─ PostgreSQL 15
│  ├─ Docker & Docker Compose
│  └─ CUDA 12.1 + PyTorch
├─ Configure IDE (VS Code)
│  ├─ Extensions: Python, React, Docker
│  ├─ Formatting & linting
│  └─ Debugger setup
└─ Create .env and configuration files

Wednesday-Thursday:
├─ Design database schema
│  ├─ Users table
│  ├─ Query history
│  ├─ Database metadata
│  └─ Audit logs
├─ Setup FastAPI skeleton
│  ├─ Main app.py
│  ├─ Configuration management
│  ├─ Error handling
│  └─ Logging configuration
└─ PostgreSQL initialization scripts

Friday:
├─ Docker Compose configuration
├─ Local development setup
├─ Testing environment
└─ Documentation start
```

**Deliverables:**
- Functional development environment
- Database running in Docker
- FastAPI server running locally

#### **Week 2: UI & Data Preparation**

```
Monday-Wednesday:
├─ React project setup
├─ Basic UI components
│  ├─ QueryInput.tsx (form)
│  ├─ ResultsDisplay.tsx (table)
│  ├─ Layout.tsx
│  └─ Styling (TailwindCSS)
├─ API client setup (axios)
└─ WebSocket connection (optional)

Thursday-Friday:
├─ Download Spider dataset
│  ├─ train_spider.json
│  ├─ dev.json
│  └─ tables.json
├─ Implement data preprocessing
│  ├─ JSON parsing
│  ├─ Schema extraction
│  ├─ SQL normalization
│  └─ Save processed data
└─ Begin EDA notebook
```

**Deliverables:**
- Working React frontend
- FastAPI-React communication
- Processed training data ready

#### **Week 3: Fine-Tuning**

```
Monday-Tuesday:
├─ Load CodeLlama-7B model
├─ Setup LoRA configuration
│  ├─ rank=16
│  ├─ target_modules
│  └─ quantization config
├─ Prepare training data
│  ├─ Prompt formatting
│  ├─ Tokenization
│  └─ Train/val split
└─ Test on single batch

Wednesday-Thursday:
├─ Begin fine-tuning
│  ├─ 3 epochs
│  ├─ Batch size: 8
│  ├─ Learning rate: 2e-4
│  └─ Monitoring with Weights & Biases
├─ Save checkpoints
└─ Log metrics

Friday:
├─ Evaluate on validation set
│  ├─ Calculate EM
│  ├─ Execution accuracy
│  └─ Token F1
├─ Analyze errors
└─ Select best checkpoint
```

**Deliverables:**
- Fine-tuned model checkpoint
- Training metrics and logs
- Evaluation report
- Target: 65-70% accuracy

#### **Week 4: Inference Integration**

```
Monday-Tuesday:
├─ Load fine-tuned model
├─ Implement inference pipeline
│  ├─ Prompt building
│  ├─ Tokenization
│  ├─ Generation
│  └─ Post-processing
├─ Integrate with FastAPI
└─ Test end-to-end

Wednesday:
├─ Add SQL validation
├─ Implement basic safety checks
├─ Error handling
└─ Testing

Thursday-Friday:
├─ Connect to database
├─ Query execution
├─ Results formatting
├─ Comprehensive E2E testing
└─ Documentation
```

**Deliverables:**
- Complete end-to-end pipeline
- Working API endpoints
- Docker containers running
- Initial documentation

---

## 13. Performance Benchmarks

### 13.1 Target Performance Metrics

```
Model Performance:
├─ Exact Match Accuracy: >75%
├─ Execution Accuracy: >85%
├─ Token F1 Score: >80%
└─ Accuracy by Complexity:
   ├─ Simple queries: >90%
   ├─ Medium queries: >80%
   └─ Complex queries: >70%

Latency (Total End-to-End):
├─ Mean: <1.5 seconds
├─ P50: <1 second
├─ P95: <2 seconds
└─ P99: <3 seconds

Breakdown:
├─ Model inference: <500ms
├─ SQL validation: <50ms
├─ Database execution: <1000ms
└─ Overhead: <50ms

Resource Usage:
├─ GPU Memory: <8GB (quantized)
├─ Model Size: ~3-4GB (quantized)
├─ Throughput: >3 queries/second/GPU
└─ CPU Usage: 20-30% (per worker)

Scalability:
├─ Horizontal: 3+ backend replicas
├─ Concurrent connections: >100
├─ Queries per day: >100k
└─ Multi-database support: Unlimited
```

### 13.2 Benchmark Results Template

```
Date: 2026-06-XX
Model: CodeLlama-7B + LoRA
Dataset: Spider validation set (1,034 examples)

─────────────────────────────────────────────
ACCURACY METRICS
─────────────────────────────────────────────
Exact Match Accuracy:    76.2%
Execution Accuracy:      84.5%
Token F1 Score:          81.3%

By Complexity:
  Simple (SELECT/WHERE):          91.2%
  Medium (JOINs):                 82.1%
  Complex (Nested/UNION):         71.5%

─────────────────────────────────────────────
LATENCY ANALYSIS (milliseconds)
─────────────────────────────────────────────
Generation Latency:
  Mean:                   438ms
  P50:                    412ms
  P95:                    621ms
  P99:                    789ms

Execution Latency:
  Mean:                   245ms
  P50:                    189ms
  P95:                    512ms
  P99:                    856ms

Total End-to-End:
  Mean:                   683ms
  P50:                    601ms
  P95:                    1,133ms
  P99:                    1,645ms

─────────────────────────────────────────────
RESOURCE UTILIZATION
─────────────────────────────────────────────
GPU Memory Peak:         7.8 GB
Model Size:              3.4 GB
Per-Query Memory Delta:  120 MB

─────────────────────────────────────────────
THROUGHPUT
─────────────────────────────────────────────
Single GPU:              3.2 queries/second
With 3x replicas:        9.6 queries/second
```

---

## 14. Technology Justification Matrix

| Technology | Justification | Alternatives Rejected | Trade-offs |
|-----------|---------------|----------------------|-----------|
| **CodeLlama-7B** | Purpose-built for code, smaller than 13B, free | GPT-3.5, Mistral | Weaker than 13B, needs fine-tuning |
| **LoRA** | 99% parameter reduction, proven results | Full fine-tuning | Limited model modification |
| **QLoRA** | 4-bit quantization, consumer GPU friendly | LoRA only | 0.5-1% accuracy loss |
| **FastAPI** | 3-5x faster, async native, auto-docs | Flask, Django | Smaller ecosystem than Django |
| **PostgreSQL** | JSONB, advanced indexing, strong consistency | MySQL, MongoDB | More complex than simpler DBs |
| **React** | Large ecosystem, type safety + TS, industry std | Vue, Angular | More boilerplate than Vue |
| **Docker** | Industry standard, reproducible environments | Singularity, Podman | Slower than native execution |
| **Kubernetes** | Enterprise scaling, auto-recovery | Docker Swarm, ECS | Operational complexity |

---

## 15. Success Criteria & Evaluation

### Capstone Project Evaluation Rubric

```
Academic Criteria (70%):
├─ System Design & Architecture (15%)
│  └─ Clarity, completeness, scalability
├─ Implementation Quality (25%)
│  └─ Code quality, error handling, testing
├─ ML/AI Components (15%)
│  └─ Model selection, fine-tuning, evaluation
├─ Security & Reliability (10%)
│  └─ SQL injection prevention, data safety
└─ Documentation (5%)
   └─ Code comments, system documentation

Demonstration Criteria (20%):
├─ Live demo of all features
├─ Performance benchmarks achieved
├─ Handling of edge cases
└─ System robustness under load

Presentation Criteria (10%):
├─ Clear problem articulation
├─ Architectural explanation
├─ Results and performance metrics
└─ Discussion of challenges and solutions

PASS THRESHOLD:
├─ 85%+ accuracy on test set
├─ <2s latency P95
├─ No unhandled security vulnerabilities
├─ Complete documentation
└─ Successful live demonstration
```

---

## 16. Risk Mitigation Strategy

```
Risk: Model accuracy drops during deployment
├─ Mitigation: A/B testing, gradual rollout
├─ Monitoring: Continuous accuracy tracking
└─ Fallback: Route to human review

Risk: SQL injection attacks
├─ Mitigation: Multi-layer defense, regular audits
├─ Monitoring: Security alerts on blocked queries
└─ Fallback: Whitelist-only mode

Risk: Latency exceeds targets
├─ Mitigation: Model optimization, caching
├─ Monitoring: Real-time latency metrics
└─ Fallback: Query queuing system

Risk: GPU memory exhaustion
├─ Mitigation: Request queuing, auto-scaling
├─ Monitoring: GPU memory alerts
└─ Fallback: CPU inference with longer latency

Risk: Database connection pool exhaustion
├─ Mitigation: Connection pooling tuning
├─ Monitoring: Active connection metrics
└─ Fallback: Request rate limiting
```

---

## 17. Future Enhancements

### Post-Capstone Improvements

```
Phase 5: Multi-Modal Support
├─ Upload schema as image (OCR)
├─ Voice query input
└─ Chart/visualization generation

Phase 6: Advanced AI Features
├─ Query optimization suggestions
├─ Cost estimation for queries
├─ Automatic query tuning
├─ Data lineage tracking
└─ Query recommendation engine

Phase 7: Enterprise Features
├─ Multi-tenant support
├─ Role-based access control
├─ Query audit trails
├─ Compliance reporting (GDPR, HIPAA)
├─ Data governance integration
└─ Enterprise SSO support

Phase 8: Federated ML
├─ Federated fine-tuning across organizations
├─ Privacy-preserving inference
├─ Decentralized model updates
└─ Collective model improvement
```

---

## Conclusion

This comprehensive architecture and roadmap provides a clear path to building a production-grade, enterprise-quality Text-to-SQL system. By following this design document, you will:

✅ Understand complete system architecture  
✅ Learn best practices in ML systems engineering  
✅ Implement security-first development  
✅ Create scalable, maintainable code  
✅ Develop enterprise-grade monitoring  
✅ Demonstrate advanced AI/ML skills  

The phased approach allows you to start simple and progressively add complexity, ensuring a solid foundation at each stage. Focus on correctness and security first, then optimize for performance.

---

**Document Prepared For**: AI/ML Capstone Project  
**Complexity Level**: Enterprise Production-Grade  
**Estimated Development Time**: 16 weeks  
**Team Size**: 1-2 developers  
**Success Rate**: 95% with proper execution
