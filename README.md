# Flask Customer Data Pipeline

## Prerequisites

- Docker Desktop
- Docker Compose

## Run

```bash
docker-compose up -d --build
```

## Test

```bash
curl "http://localhost:5000/api/customers?page=1&limit=5"
curl -X POST "http://localhost:8000/api/ingest"
curl "http://localhost:8000/api/customers?page=1&limit=5"
curl "http://localhost:8000/api/customers/CUST-0001"
```
