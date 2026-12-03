"""Kiểm thử tự động nghiệp vụ cốt lõi. Chạy: python -m unittest discover -s tests -v"""
import tempfile
import unittest
from pathlib import Path
from datetime import date, timedelta
from unittest.mock import patch

from validators import validate_customer, validate_reservation
from storage import JSONStore
from services import RestaurantService, AuthService


class ValidationTests(unittest.TestCase):
    def test_phone_valid(self): self.assertEqual(validate_customer("An", "0912345678"), "0912345678")
    def test_phone_invalid(self):
        with self.assertRaises(ValueError): validate_customer("An", "123")
    def test_email_invalid(self):
        with self.assertRaises(ValueError): validate_customer("An", "0912345678", "abc@")
    def test_end_before_start(self):
        with self.assertRaises(ValueError): validate_reservation((date.today()+timedelta(days=1)).isoformat(), "20:00", "19:00", 2, 0)
    def test_negative_deposit(self):
        with self.assertRaises(ValueError): validate_reservation((date.today()+timedelta(days=1)).isoformat(), "18:00", "20:00", 2, -1)


class StorageTests(unittest.TestCase):
    def test_read_missing_creates_default(self):
        with tempfile.TemporaryDirectory() as folder:
            store = JSONStore(Path(folder)/"data.json", []); self.assertEqual(store.read(), [])
            self.assertTrue((Path(folder)/"data.json").exists())
    def test_empty_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"data.json"; path.write_text("", encoding="utf-8")
            self.assertEqual(JSONStore(path, []).read(), [])
    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"data.json"; path.write_text("{broken", encoding="utf-8")
            with self.assertRaises(ValueError): JSONStore(path, []).read()


class AuthTests(unittest.TestCase):
    def test_password_hash_and_login(self):
        with tempfile.TemporaryDirectory() as folder:
            import services
            original = services.USERS_FILE
            try:
                services.USERS_FILE = Path(folder)/"users.json"
                auth = AuthService(); user = auth.login("admin", "Admin@123")
                self.assertEqual(user.role, "admin")
                with self.assertRaises(ValueError): auth.login("admin", "wrong")
            finally: services.USERS_FILE = original


class BookingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.folder = Path(self.temp.name)
        import services
        self.patches = []
        for name, filename in [("TABLES_FILE", "tables.json"), ("CUSTOMERS_FILE", "customers.json"), ("RESERVATIONS_FILE", "reservations.json"), ("DATA_DIR", "data")]:
            old = getattr(services, name); setattr(services, name, self.folder/filename); self.patches.append((name, old))
        self.service = RestaurantService()
        self.future = (date.today()+timedelta(days=2)).isoformat()

    def tearDown(self):
        import services
        for name, old in self.patches: setattr(services, name, old)
        self.temp.cleanup()

    def test_create_reservation(self):
        r = self.service.create_reservation("Nguyễn An", "0912345678", "", "B01", self.future, "18:00", "20:00", 2, 100000)
        self.assertEqual(r["status"], "Đã xác nhận")

    def test_overlapping_reservation_rejected(self):
        self.service.create_reservation("Nguyễn An", "0912345678", "", "B01", self.future, "18:00", "20:00", 2, 100000)
        with self.assertRaises(ValueError):
            self.service.create_reservation("Trần Bình", "0987654321", "", "B01", self.future, "19:00", "21:00", 2, 0)

    def test_search_by_phone(self):
        self.service.create_reservation("Nguyễn An", "0912345678", "", "B01", self.future, "18:00", "20:00", 2, 0)
        self.assertEqual(len(self.service.search_reservations("0912345678")), 1)

    def test_cancel_reservation(self):
        r = self.service.create_reservation("Nguyễn An", "0912345678", "", "B01", self.future, "18:00", "20:00", 2, 0)
        self.service.cancel_reservation(r["reservation_id"])
        self.assertEqual(self.service.reservations()[0]["status"], "Đã hủy")

    def test_table_capacity(self):
        with self.assertRaises(ValueError):
            self.service.create_reservation("Nguyễn An", "0912345678", "", "B01", self.future, "18:00", "20:00", 30, 0)


if __name__ == "__main__": unittest.main()
