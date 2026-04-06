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

## Unit Tests

From the repository root:

```bash
python -m pip install -r mock-server/requirements.txt
python -m pip install -r pipeline-service/requirements.txt

python -m unittest discover -s mock-server/tests -p "test_*.py"
python -m unittest discover -s pipeline-service/tests -p "test_*.py"
```
