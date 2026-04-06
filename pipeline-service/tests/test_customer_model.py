import os
import sys
import tempfile
import unittest
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path


SERVICE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVICE_DIR))

_tmp_dir = tempfile.TemporaryDirectory()
_db_path = Path(_tmp_dir.name) / "test.db"
os.environ.setdefault("DATABASE_URL", f"sqlite+pysqlite:///{_db_path}")

from models.customer import Customer


class TestCustomerToDict(unittest.TestCase):
    def test_to_dict_serializes_fields(self):
        customer = Customer(
            customer_id="c1",
            first_name="Ada",
            last_name="Lovelace",
            email="ada@example.com",
            phone=None,
            address=None,
            date_of_birth=date(1990, 1, 2),
            account_balance=Decimal("123.45"),
            created_at=datetime(2020, 1, 2, 3, 4, 5, tzinfo=timezone.utc),
        )
        payload = customer.to_dict()
        self.assertEqual(payload["customer_id"], "c1")
        self.assertEqual(payload["first_name"], "Ada")
        self.assertEqual(payload["last_name"], "Lovelace")
        self.assertEqual(payload["email"], "ada@example.com")
        self.assertIsNone(payload["phone"])
        self.assertIsNone(payload["address"])
        self.assertEqual(payload["date_of_birth"], "1990-01-02")
        self.assertEqual(payload["account_balance"], "123.45")
        self.assertEqual(payload["created_at"], "2020-01-02T03:04:05+00:00")


if __name__ == "__main__":
    unittest.main()
