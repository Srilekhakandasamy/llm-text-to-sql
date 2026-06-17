# API Documentation

This service exposes a REST API for Text-to-SQL generation.

Base path: `/api/v1`

## Endpoints

### Health
- `GET /api/v1/health`
- Returns service health status.

### Create query
- `POST /api/v1/queries`
- Request body: `QueryRequest`
- Response: `QueryResponse`

### Get query by id
- `GET /api/v1/queries/{query_id}`
- Response: `QueryResponse`

### List databases
- `GET /api/v1/databases`
- Response: list of active databases.

