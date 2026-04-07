# Flask Customer Data Pipeline

## Prerequisites

- Docker Desktop
- Docker Compose

## Run

```bash
docker-compose up -d --build
```

## API Docs

- Mock server Swagger UI: http://localhost:5000/docs
- Mock server OpenAPI JSON: http://localhost:5000/openapi.json
- Pipeline service Swagger UI: http://localhost:8000/docs
- Pipeline service OpenAPI JSON: http://localhost:8000/openapi.json

## Test

```bash
curl "http://localhost:5000/api/customers?page=1&limit=5"
curl -X POST "http://localhost:8000/api/ingest"
curl "http://localhost:8000/api/customers?page=1&limit=5"
curl "http://localhost:8000/api/customers/CUST-0001"
```

## Unit Tests

From the repository root:

```bash
python -m pip install -r mock-server/requirements.txt
python -m pip install -r pipeline-service/requirements.txt

python -m unittest discover -s mock-server/tests -p "test_*.py"
python -m unittest discover -s pipeline-service/tests -p "test_*.py"
```
