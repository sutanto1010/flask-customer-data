import os

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database import Base, SessionLocal, engine
from models.customer import Customer
from services.ingestion import fetch_all_customers, load_customers_to_postgres


app = FastAPI(
    title="Pipeline Service API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


@app.on_event("startup")
def _startup() -> None:
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/api/ingest")
def ingest():
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise HTTPException(status_code=500, detail="DATABASE_URL is not set")

    base_url = os.environ.get("MOCK_SERVER_URL", "http://mock-server:5000")
    customers = fetch_all_customers(base_url, page_size=100)
    load_customers_to_postgres(customers, database_url=database_url)

    return {"status": "success", "records_processed": len(customers)}


@app.get("/api/customers")
def list_customers(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=200),
    db: Session = Depends(get_db),
):
    offset = (page - 1) * limit
    total = db.execute(select(func.count(Customer.customer_id))).scalar_one()
    rows = (
        db.query(Customer)
        .order_by(Customer.customer_id.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return {"data": [c.to_dict() for c in rows], "total": total, "page": page, "limit": limit}


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer.to_dict()
