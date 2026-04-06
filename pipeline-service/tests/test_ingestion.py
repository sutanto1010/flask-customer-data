import sys
import unittest
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


SERVICE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVICE_DIR))

from services.ingestion import (
    _parse_created_at,
    _parse_date,
    _parse_decimal,
    fetch_all_customers,
    load_customers_to_postgres,
)


class _FakeResponse:
    def __init__(self, payload: dict, status_code: int = 200):
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self) -> dict:
        return self._payload


class TestParsing(unittest.TestCase):
    def test_parse_date(self):
        self.assertEqual(_parse_date("2020-01-02"), date(2020, 1, 2))
        self.assertEqual(_parse_date(date(2020, 1, 2)), date(2020, 1, 2))
        self.assertIsNone(_parse_date(123))
        self.assertIsNone(_parse_date(None))

    def test_parse_created_at(self):
        self.assertEqual(
            _parse_created_at("2020-01-02T03:04:05Z"),
            datetime(2020, 1, 2, 3, 4, 5, tzinfo=timezone.utc),
        )
        self.assertIsNone(_parse_created_at(123))
        self.assertIsNone(_parse_created_at(None))

    def test_parse_decimal(self):
        self.assertEqual(_parse_decimal("12.34"), Decimal("12.34"))
        self.assertEqual(_parse_decimal(12.34), Decimal("12.34"))
        self.assertEqual(_parse_decimal(Decimal("9.99")), Decimal("9.99"))
        self.assertIsNone(_parse_decimal(None))


class TestFetchAllCustomers(unittest.TestCase):
    def test_fetch_all_customers_paginates_and_normalizes(self):
        base_url = "http://example"
        page_1 = {
            "data": [
                {
                    "customer_id": "c1",
                    "date_of_birth": "1990-01-01",
                    "account_balance": "10.50",
                    "created_at": "2020-01-02T03:04:05Z",
                }
            ],
            "total": 2,
            "page": 1,
            "limit": 1,
        }
        page_2 = {
            "data": [
                {
                    "customer_id": "c2",
                    "date_of_birth": None,
                    "account_balance": 5,
                    "created_at": None,
                }
            ],
            "total": 2,
            "page": 2,
            "limit": 1,
        }

        calls = []

        def _fake_get(url, params, timeout):
            calls.append((url, params, timeout))
            if params["page"] == 1:
                return _FakeResponse(page_1)
            if params["page"] == 2:
                return _FakeResponse(page_2)
            return _FakeResponse({"data": [], "total": 2}, status_code=200)

        with patch("services.ingestion.requests.get", side_effect=_fake_get):
            customers = fetch_all_customers(base_url, page_size=1, timeout_s=5)

        self.assertEqual(len(customers), 2)
        self.assertEqual(customers[0]["customer_id"], "c1")
        self.assertEqual(customers[0]["date_of_birth"], date(1990, 1, 1))
        self.assertEqual(customers[0]["account_balance"], Decimal("10.50"))
        self.assertEqual(
            customers[0]["created_at"],
            datetime(2020, 1, 2, 3, 4, 5, tzinfo=timezone.utc),
        )
        self.assertEqual(customers[1]["customer_id"], "c2")

        self.assertEqual(
            calls,
            [
                (f"{base_url}/api/customers", {"page": 1, "limit": 1}, 5),
                (f"{base_url}/api/customers", {"page": 2, "limit": 1}, 5),
            ],
        )

    def test_fetch_all_customers_stops_on_empty_page(self):
        base_url = "http://example"
        page_1 = {"data": [{"customer_id": "c1"}], "total": 10}
        page_2 = {"data": [], "total": 10}

        def _fake_get(url, params, timeout):
            if params["page"] == 1:
                return _FakeResponse(page_1)
            return _FakeResponse(page_2)

        with patch("services.ingestion.requests.get", side_effect=_fake_get):
            customers = fetch_all_customers(base_url, page_size=1, timeout_s=5)

        self.assertEqual([c["customer_id"] for c in customers], ["c1"])


class TestLoadCustomersToPostgres(unittest.TestCase):
    def test_load_customers_to_postgres_invokes_dlt_pipeline(self):
        calls = {"pipeline": [], "run": [], "resource": []}

        class _FakePipeline:
            def run(self, resource):
                calls["run"].append(resource)

        def _fake_resource(**kwargs):
            def _decorator(fn):
                calls["resource"].append(kwargs)
                return fn

            return _decorator

        def _fake_pipeline(**kwargs):
            calls["pipeline"].append(kwargs)
            return _FakePipeline()

        fake_dlt = SimpleNamespace(
            resource=_fake_resource,
            pipeline=_fake_pipeline,
            destinations=SimpleNamespace(postgres=lambda database_url: ("postgres", database_url)),
        )

        customers = [{"customer_id": "c1"}]
        with patch.dict("sys.modules", {"dlt": fake_dlt}):
            load_customers_to_postgres(customers, database_url="postgresql://example")

        self.assertEqual(len(calls["resource"]), 1)
        self.assertEqual(calls["resource"][0]["name"], "customers")
        self.assertEqual(calls["resource"][0]["primary_key"], "customer_id")
        self.assertEqual(calls["resource"][0]["write_disposition"], "merge")
        self.assertEqual(len(calls["pipeline"]), 1)
        self.assertEqual(calls["pipeline"][0]["pipeline_name"], "customer_pipeline")
        self.assertEqual(calls["pipeline"][0]["dataset_name"], "public")
        self.assertEqual(calls["pipeline"][0]["destination"], ("postgres", "postgresql://example"))
        self.assertEqual(len(calls["run"]), 1)


if __name__ == "__main__":
    unittest.main()
