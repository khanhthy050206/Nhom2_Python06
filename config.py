"""Cấu hình tập trung cho ứng dụng quản lý đặt bàn nhà hàng."""
from pathlib import Path

APP_NAME = "Restaurant Management System"
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
BACKUP_DIR = DATA_DIR / "backups"
USERS_FILE = DATA_DIR / "users.json"
TABLES_FILE = DATA_DIR / "tables.json"
CUSTOMERS_FILE = DATA_DIR / "customers.json"
RESERVATIONS_FILE = DATA_DIR / "reservations.json"
ACTIVITY_FILE = DATA_DIR / "activity.log"
EXPORT_DIR = BASE_DIR / "exports"
WINDOW_SIZE = "1280x780"
MIN_WINDOW_SIZE = (1050, 650)
FONT_FAMILY = "Segoe UI"
COLORS = {
    "navy": "#172554", "blue": "#2563EB", "bg": "#F3F6FB",
    "white": "#FFFFFF", "text": "#1E293B", "muted": "#64748B",
    "green": "#16A34A", "orange": "#EA580C", "red": "#DC2626",
    "purple": "#7C3AED", "border": "#E2E8F0"
}
DEFAULT_TABLES = [
    {"table_id": f"B{i:02d}", "name": f"Bàn {i:02d}", "area": "Tầng trệt" if i <= 8 else "Sân vườn",
     "capacity": 2 if i % 3 == 0 else (4 if i % 2 == 0 else 6),
     "x": 70 + ((i - 1) % 5) * 145, "y": 70 + ((i - 1) // 5) * 125,
     "active": True} for i in range(1, 16)
]
