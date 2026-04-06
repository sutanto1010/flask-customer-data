import json
import os

from flask import Flask, abort, jsonify, request


def _load_customers() -> list[dict]:
    data_path = os.path.join(os.path.dirname(__file__), "data", "customers.json")
    with open(data_path, "r", encoding="utf-8") as f:
        customers = json.load(f)
    if not isinstance(customers, list):
        raise ValueError("customers.json must contain a JSON array")
    return customers


CUSTOMERS = _load_customers()

app = Flask(__name__)


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/customers")
def list_customers():
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
    except ValueError:
        abort(400)

    if page < 1 or limit < 1:
        abort(400)

    total = len(CUSTOMERS)
    start = (page - 1) * limit
    end = start + limit
    data = CUSTOMERS[start:end]

    return jsonify({"data": data, "total": total, "page": page, "limit": limit})


@app.get("/api/customers/<customer_id>")
def get_customer(customer_id: str):
    customer = next(
        (c for c in CUSTOMERS if str(c.get("customer_id")) == str(customer_id)), None
    )
    if customer is None:
        abort(404)
    return jsonify(customer)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
