import sys
import unittest
from pathlib import Path


SERVICE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SERVICE_DIR))

from app import app


class TestMockServerAPI(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        resp = self.client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json(), {"status": "ok"})

    def test_list_customers_paginates(self):
        resp = self.client.get("/api/customers?page=1&limit=2")
        self.assertEqual(resp.status_code, 200)
        payload = resp.get_json()
        self.assertIn("data", payload)
        self.assertIn("total", payload)
        self.assertEqual(payload["page"], 1)
        self.assertEqual(payload["limit"], 2)
        self.assertLessEqual(len(payload["data"]), 2)

    def test_list_customers_rejects_invalid_query_params(self):
        self.assertEqual(self.client.get("/api/customers?page=abc").status_code, 400)
        self.assertEqual(self.client.get("/api/customers?limit=abc").status_code, 400)
        self.assertEqual(self.client.get("/api/customers?page=0").status_code, 400)
        self.assertEqual(self.client.get("/api/customers?limit=0").status_code, 400)

    def test_get_customer_404_for_unknown_id(self):
        resp = self.client.get("/api/customers/this-id-does-not-exist")
        self.assertEqual(resp.status_code, 404)


if __name__ == "__main__":
    unittest.main()
