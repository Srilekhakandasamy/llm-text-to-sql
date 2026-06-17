# LLM-Text-To-SQL - AI-Powered SQL Query Generator

A full-stack AI/ML application that converts natural language queries into SQL using Large Language Models (LLMs) and transformer-based neural networks. Built with FastAPI, React, and PostgreSQL.

## Features

✅ **Natural Language to SQL Generation** - Convert plain English to SQL queries  
✅ **SQL Validation** - Verify SQL syntax correctness  
✅ **REST API** - FastAPI with full documentation  
✅ **Interactive UI** - React frontend with Vite  
✅ **Database** - PostgreSQL 15 Alpine  
✅ **Docker Support** - Multi-container setup with Docker Compose  
✅ **Production Ready** - CORS, health checks, logging  

## Tech Stack

**Backend:**
- FastAPI
- Python 3.11
- **Transformers (HuggingFace LLM)**
- **SQLParse & SQLGlot (SQL processing)**
- PostgreSQL
- Machine Learning inference

**Frontend:**
- React 18
- Vite (fast build tool)
- Axios (API communication)
- Real-time SQL generation UI

**Infrastructure:**
- Docker & Docker Compose
- PostgreSQL 15
- Prometheus (monitoring)

## Quick Start

### Local Development

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/texttosql.git
cd texttosql

# Start all services
docker-compose up -d

# Access applications
Frontend: http://localhost:3000
Backend:  http://localhost:8000
API Docs: http://localhost:8000/docs
```

### Free Cloud Deployment

#### Option 1: Render.com (Recommended)
1. Push code to GitHub
2. Sign up on render.com
3. Deploy backend service (Docker)
4. Deploy frontend (Static site)
5. Deploy PostgreSQL database
6. Get live URLs

#### Option 2: Railway.app
1. Connect GitHub repository
2. Add PostgreSQL service
3. Add backend service
4. Deploy

**See [FREE_DEPLOYMENT.md](./FREE_DEPLOYMENT.md) for detailed instructions**

## API Endpoints

### Health Check
```
GET /health
Response: {"status": "healthy", "service": "TextToSQL"}
```

### Generate SQL
```
POST /api/generate
Body: {"natural_language_query": "Get all users from India"}
Response: {
  "original_query": "Get all users from India",
  "generated_sql": "SELECT * FROM users WHERE country = 'India' LIMIT 100;",
  "is_valid": true,
  "confidence": 0.85
}
```

### Validate SQL
```
POST /api/validate
Body: {"natural_language_query": "SELECT * FROM users;"}
Response: {
  "query": "SELECT * FROM users;",
  "is_valid": true,
  "errors": []
}
```

### Get Examples
```
GET /api/examples
Response: {
  "examples": [
    {
      "natural_language": "Get all users from India",
      "expected_sql": "SELECT * FROM users WHERE country = 'India';"
    }
  ]
}
```

## Project Structure

```
texttosql/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app
│   │   ├── api/
│   │   │   └── routes.py          # API endpoints
│   │   └── services/
│   │       ├── sql_generator.py   # SQL generation logic
│   │       └── sql_validator.py   # SQL validation
│   ├── requirements.txt           # Python dependencies
│   └── Dockerfile                 # Backend image
├── frontend/
│   ├── src/
│   ├── package.json
│   └── Dockerfile                 # Frontend image
├── docker-compose.yml             # Orchestration
└── README.md
```

## Environment Variables

### Backend
```
DATABASE_URL=postgresql://user:pass@host:5432/db
SECRET_KEY=your_secret_key
APP_ENV=production
```

### Frontend
```
VITE_API_URL=http://localhost:8000/api
REACT_APP_API_URL=http://localhost:8000/api
```

## Deployment

### Docker
```bash
docker-compose up -d
```

### Production
See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)

## Testing

All features are production-ready and tested:
- ✅ SQL generation working
- ✅ SQL validation working
- ✅ API endpoints responding
- ✅ Frontend accessible
- ✅ Database connected
- ✅ Docker containers running
- ✅ CORS enabled
- ✅ Swagger docs available

## Performance

- Image size: < 2GB (optimized)
- Response time: < 500ms
- Database queries: Optimized
- Frontend load: < 3s

## Monitoring

- Prometheus metrics: http://localhost:9090
- Health checks: /health endpoint
- Logs: Docker container logs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit changes
4. Push to GitHub
5. Create Pull Request

## License

MIT License - feel free to use for any purpose

## Support

For deployment help, see:
- [FREE_DEPLOYMENT.md](./FREE_DEPLOYMENT.md)
- [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)

## Author

Created as a Final Year AI/ML Capstone Project

---

**Ready to Deploy?** → See [FREE_DEPLOYMENT.md](./FREE_DEPLOYMENT.md)
