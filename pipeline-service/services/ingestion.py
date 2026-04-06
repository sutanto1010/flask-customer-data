from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any

import requests


def _parse_date(value: Any) -> date | None:
    if value is None:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if not isinstance(value, str):
        return None
    return date.fromisoformat(value)


def _parse_created_at(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    if not isinstance(value, str):
        return None
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    return datetime.fromisoformat(value)


def _parse_decimal(value: Any) -> Decimal | None:
    if value is None:
        return None
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def fetch_all_customers(
    base_url: str, *, page_size: int = 100, timeout_s: int = 15
) -> list[dict]:
    customers: list[dict] = []
    page = 1

    while True:
        resp = requests.get(
            f"{base_url}/api/customers",
            params={"page": page, "limit": page_size},
            timeout=timeout_s,
        )
        resp.raise_for_status()
        payload = resp.json()

        data = payload.get("data", [])
        total = int(payload.get("total", 0))

        for item in data:
            if not isinstance(item, dict):
                continue
            normalized = dict(item)
            normalized["date_of_birth"] = _parse_date(normalized.get("date_of_birth"))
            normalized["account_balance"] = _parse_decimal(
                normalized.get("account_balance")
            )
            normalized["created_at"] = _parse_created_at(normalized.get("created_at"))
            customers.append(normalized)

        if not data:
            break
        if len(customers) >= total:
            break

        page += 1

    return customers


def load_customers_to_postgres(customers: list[dict], *, database_url: str) -> None:
    import dlt

    @dlt.resource(
        name="customers", primary_key="customer_id", write_disposition="merge"
    )
    def customers_resource():
        yield customers

    pipeline = dlt.pipeline(
        pipeline_name="customer_pipeline",
        destination=dlt.destinations.postgres(database_url),
        dataset_name="public",
        progress="log",
    )

    pipeline.run(customers_resource())
