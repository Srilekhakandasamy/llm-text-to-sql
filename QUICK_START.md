# Quick Start Guide - Text-to-SQL Query Generator

## 5-Minute Project Overview

### What You're Building
A production-grade system that converts English questions into SQL queries using fine-tuned LLMs.

**Example:**
```
Input:  "Show me the top 10 customers by total spending last month"
Output: SELECT c.customer_id, c.name, SUM(o.total) as spending
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.order_date >= '2026-05-01'
        GROUP BY c.customer_id, c.name
        ORDER BY spending DESC
        LIMIT 10
```

### Key Technologies
- **Model**: CodeLlama-7B fine-tuned with LoRA
- **Backend**: FastAPI (async Python)
- **Frontend**: React + TypeScript
- **Database**: PostgreSQL
- **Deployment**: Docker + Kubernetes

### Why This Matters
This project demonstrates:
- 🤖 Advanced LLM fine-tuning (LoRA + QLoRA)
- 🔒 Enterprise security patterns
- ⚡ Production-grade system design
- 📊 ML evaluation & monitoring
- 🚀 Scalable architecture

---

## Project Setup (30 minutes)

### 1. Clone & Initialize
```bash
cd e:\TextToSql

# Create project structure (see DESIGN_DOCUMENT.md section 4)
mkdir -p backend frontend ml-training database docker
```

### 2. Environment Setup
```bash
# Create .env file
cat > .env << EOF
# Database
POSTGRES_DB=texttosql
POSTGRES_USER=postgres
POSTGRES_PASSWORD=dev_password

# API
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://postgres:dev_password@localhost:5432/texttosql

# Model paths
MODEL_PATH=./ml-training/checkpoints/codellama-7b-lora-v1
EOF
```

### 3. Start Development Environment
```bash
# Using Docker Compose (easiest)
docker-compose up -d

# Wait for services to start
docker-compose ps

# Check logs
docker-compose logs -f backend
```

### 4. Verify Setup
```bash
# Backend health check
curl http://localhost:8000/health

# Frontend should be at
open http://localhost:3000

# Database connection
psql postgresql://postgres:dev_password@localhost:5432/texttosql
```

---

## Development Workflow

### Backend Development (Python)
```bash
# Terminal 1: Start FastAPI with auto-reload
cd backend
python -m uvicorn app.main:app --reload

# Terminal 2: Run tests
pytest tests/ -v

# Terminal 3: Check code quality
black app/ tests/
ruff check app/
```

### ML Training
```bash
# Download Spider dataset
cd ml-training
python scripts/download_spider.py

# Preprocess data
python scripts/preprocess_data.py

# Start fine-tuning (takes ~2-4 hours on RTX 3090)
python scripts/train.py

# Evaluate model
python scripts/evaluate.py
```

### Frontend Development
```bash
cd frontend
npm start

# Runs on localhost:3000 with hot reload
# Open in browser: http://localhost:3000
```

---

## Phase 1: MVP (Weeks 1-4)

### Week 1 Checklist
- [ ] Project structure created
- [ ] Docker environment running
- [ ] PostgreSQL initialized with schema
- [ ] FastAPI server responds to /health
- [ ] React frontend loads

### Week 2 Checklist
- [ ] Database schema finalized
- [ ] React UI: QueryInput component
- [ ] React UI: ResultsDisplay component
- [ ] API endpoint: POST /api/v1/query skeleton
- [ ] Spider dataset downloaded and parsed

### Week 3 Checklist
- [ ] Data preprocessing pipeline complete
- [ ] LoRA configuration finalized
- [ ] Fine-tuning started (monitoring with W&B)
- [ ] Training checkpoints saving
- [ ] Training evaluation metrics tracking

### Week 4 Checklist
- [ ] Model inference pipeline integrated
- [ ] End-to-end flow working
- [ ] SQL validation implemented
- [ ] Basic error handling
- [ ] All services containerized and working

---

## File Structure Quick Reference

```
Key Files for Each Component:

Backend (FastAPI):
├─ app/main.py              ← Main entry point
├─ app/api/v1/endpoints.py  ← REST endpoints
├─ app/ml/inference.py      ← Model inference
└─ app/security/            ← Security modules

ML Training:
├─ src/training.py          ← Fine-tuning loop
├─ src/evaluation.py        ← Metrics calculation
├─ scripts/train.py         ← Training script
└─ configs/training_config.yaml

Frontend (React):
├─ src/App.tsx              ← Root component
├─ src/pages/QueryBuilder.tsx ← Main interface
├─ src/services/api.ts      ← API client
└─ src/components/          ← UI components

Database:
├─ migrations/              ← Schema migrations
└─ scripts/init_db.sql      ← Initial setup
```

---

## Common Commands

### Docker
```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f service_name

# Rebuild images
docker-compose up -d --build

# Access container shell
docker exec -it texttosql-backend bash
```

### Database
```bash
# Connect to database
psql postgresql://postgres:dev_password@localhost:5432/texttosql

# Run migrations
alembic upgrade head

# View schema
\dt (in psql)
```

### Testing
```bash
# Backend tests
cd backend && pytest tests/

# Frontend tests
cd frontend && npm test

# Integration tests
cd backend && pytest tests/integration/
```

### Training
```bash
# Resume training from checkpoint
python scripts/train.py --resume-from checkpoint-epoch-2

# Evaluate best model
python scripts/evaluate.py --checkpoint-dir checkpoints/codellama-7b-lora-v1
```

---

## Performance Targets

| Metric | Target | Current |
|--------|--------|---------|
| Exact Match Accuracy | >75% | TBD |
| Execution Accuracy | >85% | TBD |
| Inference Latency P95 | <2s | TBD |
| GPU Memory | <8GB | TBD |
| Throughput | >3 q/s | TBD |

---

## Debugging Tips

### Model not generating SQL
```python
# backend/scripts/test_inference.py
from app.ml.model_loader import ModelInferenceManager

manager = ModelInferenceManager(
    base_model_path="codellama/CodeLlama-7b-Instruct-hf",
    lora_adapter_path="./ml-training/checkpoints/codellama-7b-lora-v1"
)

response = manager.generate_sql(
    prompt="SELECT * FROM users",
    max_tokens=512
)
print(response)
```

### Database connection failing
```bash
# Check if PostgreSQL is running
docker-compose logs postgres

# Test connection
psql postgresql://postgres:dev_password@localhost:5432/texttosql -c "SELECT 1"
```

### Out of GPU memory
```python
# Reduce batch size in training_config.yaml
per_device_train_batch_size: 4  # Instead of 8

# Enable gradient checkpointing (already enabled)
gradient_checkpointing: true
```

### Tests failing
```bash
# Run with verbose output
pytest -vv --tb=short

# Run specific test
pytest tests/test_inference.py::test_sql_generation -v

# Run with print statements
pytest -s
```

---

## Next Steps After Setup

1. **Start Backend**: `docker-compose up backend`
2. **Start Frontend**: In separate terminal, `cd frontend && npm start`
3. **Train Model**: `cd ml-training && python scripts/train.py`
4. **Integrate**: Update inference endpoint with trained model path
5. **Test**: Use frontend to submit queries
6. **Iterate**: Monitor metrics and refine

---

## Resources

- 📖 Full Design Document: `DESIGN_DOCUMENT.md`
- 🎓 Training Guide: `docs/TRAINING_GUIDE.md`
- 🔒 Security Guide: `docs/SECURITY.md`
- 🚀 Deployment Guide: `docs/DEPLOYMENT.md`
- 📊 API Documentation: Auto-generated at `http://localhost:8000/docs`

---

## Getting Help

**API Issues**: Check `http://localhost:8000/docs` for interactive API docs

**Model Training**: Monitor with `tensorboard --logdir ./ml-training/logs`

**Database Issues**: Check PostgreSQL logs: `docker-compose logs postgres`

**Frontend Issues**: Check browser console: `F12` → Console tab

---

Good luck! 🚀
