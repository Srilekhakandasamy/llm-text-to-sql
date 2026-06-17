# Architecture Reference Card

A quick visual reference for the Text-to-SQL system architecture.

## System Components Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     TEXT-TO-SQL SYSTEM                          │
│                    (16-Week Roadmap)                            │
└─────────────────────────────────────────────────────────────────┘

Layer 1: USER INTERFACE
├─ React 18 Frontend (Port 3000)
│  ├─ QueryInput.tsx
│  ├─ ResultsDisplay.tsx
│  ├─ SchemaViewer.tsx
│  └─ Real-time WebSocket updates
│
Layer 2: API GATEWAY
├─ FastAPI Server (Port 8000)
│  ├─ Authentication (JWT)
│  ├─ Request Validation
│  ├─ Rate Limiting
│  └─ CORS Handling
│
Layer 3: ML INFERENCE
├─ Model Manager
│  ├─ CodeLlama-7B Base
│  ├─ LoRA Adapters
│  └─ 4-bit Quantization
│
├─ Processing Pipeline
│  ├─ Schema Extraction
│  ├─ Prompt Building
│  ├─ SQL Generation
│  ├─ SQL Validation
│  └─ Syntax Checking
│
Layer 4: SECURITY
├─ SQL Injection Guard
│  ├─ Pattern Matching
│  ├─ Blacklist Enforcement
│  └─ Query Sandboxing
│
├─ Query Executor
│  ├─ Row Limits
│  ├─ Timeout Protection
│  └─ Result Limits
│
Layer 5: DATA
├─ PostgreSQL Database (Port 5432)
│  ├─ Users (ACID)
│  ├─ Query History (JSONB)
│  ├─ Schemas (JSONB)
│  ├─ Audit Logs
│  └─ Results Cache
│
Layer 6: MONITORING
├─ Prometheus (Port 9090)
│  └─ Metrics Collection
│
├─ Grafana (Port 3001)
│  └─ Visualization
│
└─ ELK Stack (Optional)
   └─ Log Aggregation
```

---

## Data Flow Diagram

```
User Query
    │
    ▼ (REST/WebSocket)
┌──────────────────┐
│  React Frontend  │
│   (Port 3000)    │
└────────┬─────────┘
         │
    POST /api/v1/query
         │
    ┌────▼─────────────────────┐
    │                          │
    │   FastAPI Backend        │
    │   (Port 8000)            │
    │                          │
    │  ┌──────────────────┐   │
    │  │ Validate Request │   │
    │  └────────┬─────────┘   │
    │           │             │
    │  ┌────────▼──────────┐  │
    │  │  Auth Check (JWT) │  │
    │  └────────┬──────────┘  │
    │           │             │
    │  ┌────────▼──────────────────┐
    │  │  Extract DB Schema        │
    │  │  (Cache if available)     │
    │  └────────┬──────────────────┘
    │           │
    │  ┌────────▼────────────────┐
    │  │  Build Prompt           │
    │  │  (Schema + Question)    │
    │  └────────┬────────────────┘
    │           │
    │  ┌────────▼────────────────────┐
    │  │  ML Inference              │
    │  │  CodeLlama-7B + LoRA       │
    │  │  Tokenize → Generate SQL   │
    │  └────────┬────────────────────┘
    │           │
    │  ┌────────▼──────────────────┐
    │  │  Validate SQL Syntax      │
    │  │  (sqlparse)               │
    │  └────────┬──────────────────┘
    │           │
    │  ┌────────▼────────────────────┐
    │  │  Security Check            │
    │  │  (Injection Guard)         │
    │  └────────┬────────────────────┘
    │           │
    │  ┌────────▼──────────────────────┐
    │  │  Execute Query (Sandboxed)   │
    │  │  • Row Limit: LIMIT N        │
    │  │  • Timeout: 30s max          │
    │  │  • Result limit: 1000 rows   │
    │  └────────┬──────────────────────┘
    │           │
    │  ┌────────▼──────────────────┐
    │  │  Format Results           │
    │  │  (JSON serialization)     │
    │  └────────┬──────────────────┘
    │           │
    │  ┌────────▼──────────────────┐
    │  │  Log Query                │
    │  │  (Audit Trail)            │
    │  └────────┬──────────────────┘
    │           │
    └───────────┼──────────────────┘
                │
         Response JSON
    ┌────────────────────────────┐
    │ {                          │
    │   success: true,           │
    │   sql: "SELECT ...",       │
    │   results: [...],          │
    │   metadata: {              │
    │     execution_time: 245ms, │
    │     num_rows: 10           │
    │   }                        │
    │ }                          │
    └────────────┬───────────────┘
                │
              ▼
         ┌──────────────────┐
         │  React Frontend  │
         │  Display Results │
         │  in Table        │
         └──────────────────┘
```

---

## Machine Learning Pipeline

### Training Phase (Weeks 3-4)

```
Spider Dataset (10,181 examples)
         │
         ▼
    ┌────────────────────────┐
    │ Data Preprocessing     │
    │ • Normalize SQL        │
    │ • Extract schemas      │
    │ • Clean questions      │
    └────────┬───────────────┘
             │
         Processing
             │
    ┌────────▼───────────────────┐
    │ Prompt Formatting          │
    │ • Add system message       │
    │ • Add few-shot examples    │
    │ • Add schema               │
    │ • Add question             │
    │ Result: Formatted prompts  │
    └────────┬───────────────────┘
             │
    ┌────────▼────────────────┐
    │ Tokenization            │
    │ • CodeLlama tokenizer   │
    │ • Max 2048 tokens       │
    │ • Padding & masking     │
    └────────┬─────────────────┘
             │
    ┌────────▼──────────────────────┐
    │ Load CodeLlama-7B             │
    │ • HuggingFace pretrained      │
    │ • 4-bit quantization          │
    │ • Device mapping (GPU)        │
    └────────┬──────────────────────┘
             │
    ┌────────▼──────────────────┐
    │ Apply LoRA Adapters       │
    │ • Rank: 16                │
    │ • Target: q_proj, v_proj  │
    │ • Trainable params: 7.9M  │
    │ • (0.11% of total)        │
    └────────┬──────────────────┘
             │
    ┌────────▼──────────────────────────┐
    │ Configure Training                │
    │ • Learning rate: 2e-4             │
    │ • Batch size: 8 (eff: 128)       │
    │ • Epochs: 3                       │
    │ • Optimizer: paged_adamw_8bit    │
    │ • Warmup: 10%                     │
    └────────┬──────────────────────────┘
             │
    ┌────────▼───────────────────────────────┐
    │ TRAINING LOOP (2-4 hours on RTX 3090) │
    │                                       │
    │ for epoch in 3:                       │
    │   for batch in training_data:        │
    │     • Forward pass                   │
    │     • Compute loss                   │
    │     • Backward pass (LoRA only)      │
    │     • Update LoRA weights            │
    │     • Log metrics                    │
    │                                       │
    │   Validate on val_set:               │
    │   • Calculate metrics (EM, EX, F1)   │
    │   • Save best checkpoint             │
    │                                       │
    │ Result: Checkpoints saved            │
    └────────┬───────────────────────────────┘
             │
    ┌────────▼────────────────────────┐
    │ Evaluate Best Checkpoint        │
    │ • Load best checkpoint          │
    │ • Evaluate on test set          │
    │ • Generate report               │
    │ • Results:                      │
    │   ├─ EM: ~76%                   │
    │   ├─ EX: ~84%                   │
    │   ├─ F1: ~81%                   │
    │   └─ Complex accuracy: ~71%     │
    └────────┬────────────────────────┘
             │
    ┌────────▼────────────────────┐
    │ Export for Inference        │
    │ • Merge LoRA to base (opt)  │
    │ • Save checkpoint           │
    │ • Size: ~20MB (LoRA only)   │
    │ • Ready for deployment      │
    └─────────────────────────────┘
```

### Inference Phase (Real-time)

```
User Question: "Top 10 customers by spending"
         │
         ▼
    ┌──────────────────────────┐
    │ 1. Extract DB Schema     │
    │    (from cache or DB)    │
    └────────┬─────────────────┘
             │
    ┌────────▼──────────────────────┐
    │ 2. Build Prompt               │
    │    {schema} + {question}      │
    └────────┬──────────────────────┘
             │
    ┌────────▼─────────────────────────┐
    │ 3. Tokenize Prompt              │
    │    Max 2048 tokens              │
    │    Special tokens handled       │
    └────────┬─────────────────────────┘
             │
    ┌────────▼───────────────────────────────┐
    │ 4. Forward Pass (Inference)           │
    │    • Load quantized model (1.75GB)    │
    │    • Add LoRA adapters (20MB)         │
    │    • Compute attention                │
    │    • Generate tokens one-by-one       │
    │    • Temperature: 0.1 (deterministic) │
    │    • Max tokens: 512                  │
    │    Runtime: ~400ms                    │
    └────────┬───────────────────────────────┘
             │
    ┌────────▼──────────────────────────┐
    │ 5. Post-process SQL               │
    │    • Remove markdown formatting   │
    │    • Extract between ``` markers  │
    │    • Strip whitespace             │
    └────────┬──────────────────────────┘
             │
    ┌────────▼──────────────────────┐
    │ Generated SQL:                │
    │ SELECT c_name, SUM(o_amount) │
    │ FROM customers c             │
    │ JOIN orders o ON c.id=o.c_id │
    │ GROUP BY c.id, c_name        │
    │ ORDER BY SUM(o_amount) DESC  │
    │ LIMIT 10                     │
    └────────┬──────────────────────┘
             │
         (See "Data Flow Diagram"
          for security & execution)
```

---

## Performance Targets

```
┌─────────────────────────────────────────────┐
│           LATENCY BREAKDOWN (ms)            │
├─────────────────────────────────────────────┤
│                                             │
│ Model Inference           ~400ms            │
│  ├─ Tokenization          ~20ms             │
│  ├─ Forward pass          ~350ms            │
│  └─ Token generation      ~30ms             │
│                                             │
│ Database Query            ~245ms            │
│  ├─ Validation            ~20ms             │
│  ├─ Security check        ~5ms              │
│  └─ Execution             ~220ms            │
│                                             │
│ Overhead                  ~40ms             │
│  ├─ Request parsing       ~5ms              │
│  ├─ Response building     ~25ms             │
│  └─ Network/serialization ~10ms             │
│                                             │
├─────────────────────────────────────────────┤
│ TOTAL (Mean)              ~685ms            │
│ TARGET P95                <2000ms            │
│ TARGET P99                <3000ms            │
│                                             │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│        RESOURCE USAGE (RTX 3090 24GB)       │
├─────────────────────────────────────────────┤
│                                             │
│ Model Weights (4-bit)     ~1.75GB           │
│ LoRA Adapters            ~20MB              │
│ Batch buffer             ~4GB               │
│ OS/Framework             ~1GB               │
│                                             │
│ TOTAL GPU Memory         ~7GB               │
│ Available headroom       ~17GB (scaling)    │
│                                             │
│ Throughput               ~3 queries/second  │
│                                             │
│ Per-query memory delta   ~120MB             │
│ Can handle               ~20 concurrent     │
│                                             │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│        ACCURACY TARGETS (Spider Eval)       │
├─────────────────────────────────────────────┤
│                                             │
│ Exact Match (EM)          >75%              │
│ Execution Accuracy (EX)   >85%              │
│ Token F1 Score            >80%              │
│                                             │
│ BY COMPLEXITY:                              │
│  Simple (SELECT/WHERE)    >90%              │
│  Medium (JOINs)           >80%              │
│  Complex (Nested)         >70%              │
│                                             │
└─────────────────────────────────────────────┘
```

---

## Scaling Architecture

### Single GPU (Development/MVP)

```
┌──────────────┐
│  1 Backend   │ (3 req/sec)
│  (GPU)       │
└──────────────┘
      │
      ▼
   DB Pool (5 connections)
```

### Multi-GPU (Staging)

```
         ┌─────────────────┐
         │  Load Balancer  │
         └────────┬────────┘
                  │
     ┌────────────┼────────────┐
     │            │            │
     ▼            ▼            ▼
┌────────┐   ┌────────┐   ┌────────┐
│Backend │   │Backend │   │Backend │
│(GPU 0) │   │(GPU 1) │   │(GPU 2) │
└────────┘   └────────┘   └────────┘
     │            │            │
     └────────────┼────────────┘
                  │
              DB Pool (15-20 connections)
              (PostgreSQL 15)
```

### Cloud (Production - Kubernetes)

```
    ┌────────────────┐
    │  API Gateway   │
    │ (ALB/Ingress)  │
    └────────┬───────┘
             │
     ┌───────┴────────┐
     │                │
┌────▼─────┐   ┌─────▼────┐
│ Backend   │   │ Backend  │ (Auto-scaling)
│ Pod (GPU) │...│ Pod(GPU) │
└────┬─────┘   └─────┬────┘
     │               │
     └───────┬───────┘
             │
    ┌────────▼────────┐
    │ PostgreSQL      │
    │ (RDS with       │
    │  Read Replicas) │
    └─────────────────┘
```

---

## Testing Pyramid

```
                      ▲
                      │     E2E Tests
                      │    (10 tests)
                    ┌─┴─┐   Test query
                    │   │   from UI through
                    │   │   backend to DB
                    │   │
              ┌─────┴───┴─────┐
              │               │   Integration Tests
              │               │   (50 tests)
              │   ┌───────┐   │   Test component
            ┌─┴───┤       ├───┴─┐ interactions
            │     │       │     │
            │     └───────┘     │
        ┌───┴─────────────────┬─┴───┐
        │                     │     │   Unit Tests
        │                     │     │   (300 tests)
        │    ┌──────────────┐ │     │   Test individual
        │    │              │ │     │   functions
    ┌───┴────┤              ├─┴─────┴───┐
    │        │              │           │
    │        └──────────────┘           │
└───┴────────────────────────────────────┘

Priority for Capstone:
✅ Unit Tests (Backend + Frontend)
✅ Integration Tests (API endpoints)
✅ E2E Tests (Full workflow)

Coverage Target: >80%
```

---

## Security Layers

```
┌──────────────────────────────────────────────┐
│  LAYER 1: INPUT VALIDATION                   │
│  • Length limits (100-1000 chars)            │
│  • Character validation                      │
│  • Encoding check                            │
│  └─ Goal: Reject malformed input early      │
│                                              │
│  LAYER 2: SQL PARSING                        │
│  • sqlparse syntax check                     │
│  • Extract operation type                    │
│  • Validate statement structure              │
│  └─ Goal: Ensure syntactically valid SQL    │
│                                              │
│  LAYER 3: INJECTION PREVENTION               │
│  • Blocked keywords (DROP, DELETE, etc.)    │
│  • Pattern matching (--comment, OR '1'='1)  │
│  • Comment detection                         │
│  • Encoding bypass detection                 │
│  └─ Goal: Block common injection patterns   │
│                                              │
│  LAYER 4: QUERY SANDBOXING                   │
│  • Row limit enforcement (LIMIT N)           │
│  • Timeout protection (30s max)              │
│  • Resource limits                           │
│  • Result size limits (1000 rows)            │
│  └─ Goal: Prevent resource exhaustion       │
│                                              │
│  LAYER 5: DATABASE PERMISSIONS               │
│  • Read-only user account                    │
│  • Row-level security (RLS)                  │
│  • Column-level masking                      │
│  • Audit logging                             │
│  └─ Goal: Enforce database-level security   │
│                                              │
└──────────────────────────────────────────────┘
```

---

## Monitoring & Observability

```
┌─────────────────────────────────────────┐
│  APPLICATION METRICS (Prometheus)       │
├─────────────────────────────────────────┤
│  • Query latency (histogram)            │
│  • Query accuracy (gauge)               │
│  • SQL injection attempts (counter)     │
│  • Model inference time (histogram)     │
│  • Database query time (histogram)      │
│  • Active connections (gauge)           │
│  • Error rate (counter)                 │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  LOGGING (ELK Stack / Loki)             │
├─────────────────────────────────────────┤
│  • Request/response logs                │
│  • Model inference logs                 │
│  • Database query logs                  │
│  • Error/exception logs                 │
│  • Security event logs                  │
│  • Audit trail                          │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  DASHBOARDS (Grafana)                   │
├─────────────────────────────────────────┤
│  • Latency percentiles (P50, P95, P99)  │
│  • Accuracy trends                      │
│  • Error rate                           │
│  • Resource usage (CPU, GPU, Memory)    │
│  • Throughput (QPS)                     │
│  • Active users                         │
└─────────────────────────────────────────┘
```

---

## Deployment Checklist

```
PRE-DEPLOYMENT:
□ All tests passing
□ Code reviewed
□ Security scan completed
□ Performance benchmarks met
□ Documentation updated

DEPLOYMENT STEPS:
□ Build Docker images
□ Push to registry
□ Create/update Kubernetes manifests
□ Deploy to staging
□ Run smoke tests
□ Deploy to production
□ Monitor metrics

POST-DEPLOYMENT:
□ Verify all services running
□ Check health endpoints
□ Monitor error rates
□ Verify accuracy metrics
□ Confirm latency acceptable
□ Test critical workflows

ROLLBACK PLAN:
□ Keep previous image tags
□ Monitor for anomalies (30 min)
□ Automatic rollback if error rate >5%
```

---

## Key Files Reference

| Component | Main Files | Purpose |
|-----------|-----------|---------|
| **Backend** | app/main.py | FastAPI entry point |
| | app/api/v1/endpoints.py | REST endpoints |
| | app/ml/inference.py | Model inference |
| | app/security/sql_injection_guard.py | Security |
| **ML** | ml-training/scripts/train.py | Fine-tuning |
| | ml-training/src/evaluation.py | Metrics |
| | ml-training/checkpoints/ | Model checkpoints |
| **Frontend** | src/App.tsx | Root component |
| | src/pages/QueryBuilder.tsx | Main UI |
| | src/services/api.ts | API client |
| **Database** | database/migrations/ | Schema changes |
| | database/scripts/ | Initialization |
| **Config** | .env.example | Configuration template |
| | docker-compose.yml | Development stack |

---

## Resources

- **Main Design Document**: DESIGN_DOCUMENT.md (comprehensive, 50KB+)
- **Quick Start**: QUICK_START.md (get running in 30 min)
- **Implementation Plan**: IMPLEMENTATION_CHECKLIST.md (16-week roadmap)
- **Technology Decisions**: TECHNOLOGY_DECISIONS.md (justifications)
- **This Reference**: ARCHITECTURE_REFERENCE.md (quick visual guide)

---

**Version**: 1.0  
**Last Updated**: 2026-06-16  
**Project**: Text-to-SQL Query Generator (Capstone)
