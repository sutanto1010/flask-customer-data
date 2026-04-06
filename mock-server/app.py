import json
import os

from flask import Flask, abort, jsonify, request
from flask_swagger_ui import get_swaggerui_blueprint


def _load_customers() -> list[dict]:
    data_path = os.path.join(os.path.dirname(__file__), "data", "customers.json")
    with open(data_path, "r", encoding="utf-8") as f:
        customers = json.load(f)
    if not isinstance(customers, list):
        raise ValueError("customers.json must contain a JSON array")
    return customers


CUSTOMERS = _load_customers()

app = Flask(__name__)

OPENAPI_SPEC = {
    "openapi": "3.0.3",
    "info": {"title": "Mock Server API", "version": "1.0.0"},
    "paths": {
        "/api/health": {
            "get": {
                "summary": "Health check",
                "responses": {
                    "200": {
                        "description": "OK",
                        "content": {"application/json": {"schema": {"type": "object"}}},
                    }
                },
            }
        },
        "/api/customers": {
            "get": {
                "summary": "List customers",
                "parameters": [
                    {
                        "name": "page",
                        "in": "query",
                        "required": False,
                        "schema": {"type": "integer", "minimum": 1, "default": 1},
                    },
                    {
                        "name": "limit",
                        "in": "query",
                        "required": False,
                        "schema": {"type": "integer", "minimum": 1, "default": 10},
                    },
                ],
                "responses": {
                    "200": {
                        "description": "Customer page",
                        "content": {"application/json": {"schema": {"type": "object"}}},
                    },
                    "400": {"description": "Invalid query params"},
                },
            }
        },
        "/api/customers/{customer_id}": {
            "get": {
                "summary": "Get customer by id",
                "parameters": [
                    {
                        "name": "customer_id",
                        "in": "path",
                        "required": True,
                        "schema": {"type": "string"},
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Customer",
                        "content": {"application/json": {"schema": {"type": "object"}}},
                    },
                    "404": {"description": "Customer not found"},
                },
            }
        },
    },
}

SWAGGER_URL = "/docs"
API_URL = "/openapi.json"

swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL, API_URL, config={"app_name": "Mock Server API"}
)
app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)


@app.get("/openapi.json")
def openapi():
    return jsonify(OPENAPI_SPEC)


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
