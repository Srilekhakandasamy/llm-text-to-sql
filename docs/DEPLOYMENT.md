# Deployment

## Local (Docker Compose)

```bash
docker-compose up -d --build
```

Health:
- Backend: `http://localhost:8000/health`
- Frontend: `http://localhost:3000`

## Environment Variables
Copy `.env.example` to `.env`.

