"""Tạo dữ liệu mẫu có thể chạy lại khi thư mục data bị xóa."""
import random
from datetime import date, timedelta
from config import DATA_DIR, DEFAULT_TABLES
from storage import JSONStore
from services import AuthService

NAMES = ["Nguyễn Minh Anh", "Trần Hoàng Nam", "Lê Ngọc Hà", "Phạm Gia Bảo", "Đặng Thu Trang", "Võ Quốc Huy"]
PHONES = ["0901234567", "0912345678", "0934567890", "0976543210", "0387654321", "0851234567"]


def seed():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    auth = AuthService()  # tự tạo admin mặc định nếu users.json chưa có
    table_store = JSONStore(DATA_DIR / "tables.json", DEFAULT_TABLES)
    if not table_store.read(): table_store.write(DEFAULT_TABLES, make_backup=False)
    customers = []
    for i, name in enumerate(NAMES):
        customers.append({"customer_id": f"KH{i+1:04d}", "full_name": name, "phone": PHONES[i],
                          "email": f"khach{i+1}@example.com", "note": "Dữ liệu mẫu phục vụ kiểm thử"})
    JSONStore(DATA_DIR / "customers.json", []).write(customers, make_backup=False)
    reservations = []
    rng = random.Random(42)
    for i in range(8):
        day = date.today() + timedelta(days=(i % 5))
        table_id = f"B{i+1:02d}"
        start_hour = 10 + (i % 5) * 2
        reservations.append({"reservation_id": f"DH{i+1:06d}", "customer_id": f"KH{i%6+1:04d}",
            "customer_name": NAMES[i%6], "phone": PHONES[i%6], "table_id": table_id,
            "booking_date": day.isoformat(), "start_time": f"{start_hour:02d}:00", "end_time": f"{start_hour+1:02d}:30",
            "guests": 2 if i % 2 == 0 else 4, "deposit": rng.choice([100000, 200000, 300000]),
            "status": "Đã hủy" if i == 7 else "Đã xác nhận", "note": "Phiếu mẫu", "created_at": date.today().isoformat()})
    JSONStore(DATA_DIR / "reservations.json", []).write(reservations, make_backup=False)
    print("Đã tạo dữ liệu mẫu trong thư mục data/. Tài khoản: admin / Admin@123")

if __name__ == "__main__": seed()
