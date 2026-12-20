"""Các dịch vụ nghiệp vụ: xác thực, đặt bàn, báo cáo và API."""
import csv
import hashlib
import hmac
import json
import secrets
import urllib.request
import urllib.error
from collections import Counter
from datetime import datetime
from pathlib import Path

from config import (DATA_DIR, BACKUP_DIR, USERS_FILE, TABLES_FILE, CUSTOMERS_FILE,
                    RESERVATIONS_FILE, ACTIVITY_FILE, EXPORT_DIR, DEFAULT_TABLES)
from models import Reservation, Customer, user_from_dict
from storage import JSONStore
from validators import validate_customer, validate_reservation, normalize_time, validate_not_in_past


class ActivityLogger:
    def log(self, username, action, detail=""):
        ACTIVITY_FILE.parent.mkdir(parents=True, exist_ok=True)
        with ACTIVITY_FILE.open("a", encoding="utf-8") as file:
            file.write(f"{datetime.now().isoformat(timespec='seconds')} | {username} | {action} | {detail}\n")


class AuthService:
    def __init__(self):
        self.store = JSONStore(USERS_FILE, [])
        self.logger = ActivityLogger()
        if not self.store.read():
            salt = secrets.token_hex(16)
            self.store.write([{"username": "admin", "full_name": "Quản trị viên", "role": "admin",
                               "salt": salt, "password_hash": self._hash("Admin@123", salt)}], make_backup=False)

    @staticmethod
    def _hash(password, salt):
        return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 180000).hex()

    def register(self, username, full_name, password, role="staff"):
        username = username.strip().lower()
        users = self.store.read()
        if len(username) < 4 or not username.replace("_", "").isalnum():
            raise ValueError("Tên đăng nhập phải từ 4 ký tự, chỉ gồm chữ, số hoặc dấu gạch dưới.")
        if any(u["username"] == username for u in users): raise ValueError("Tên đăng nhập đã tồn tại.")
        if len(password) < 8: raise ValueError("Mật khẩu phải có ít nhất 8 ký tự.")
        if role not in ("admin", "staff"): role = "staff"
        salt = secrets.token_hex(16)
        users.append({"username": username, "full_name": full_name.strip(), "role": role,
                      "salt": salt, "password_hash": self._hash(password, salt)})
        self.store.write(users)
        self.logger.log(username, "REGISTER", f"role={role}")

    def login(self, username, password):
        for item in self.store.read():
            if item["username"] == username.strip().lower():
                candidate = self._hash(password, item["salt"])
                if hmac.compare_digest(candidate, item["password_hash"]):
                    self.logger.log(item["username"], "LOGIN", "Đăng nhập thành công")
                    return user_from_dict(item)
                break
        self.logger.log(username, "LOGIN_FAILED", "Sai thông tin đăng nhập")
        raise ValueError("Tên đăng nhập hoặc mật khẩu không chính xác.")

    def change_password(self, username, old_password, new_password):
        users = self.store.read()
        for item in users:
            if item["username"] == username:
                if not hmac.compare_digest(self._hash(old_password, item["salt"]), item["password_hash"]):
                    raise ValueError("Mật khẩu hiện tại không đúng.")
                if len(new_password) < 8: raise ValueError("Mật khẩu mới cần ít nhất 8 ký tự.")
                item["salt"] = secrets.token_hex(16)
                item["password_hash"] = self._hash(new_password, item["salt"])
                self.store.write(users)
                self.logger.log(username, "CHANGE_PASSWORD")
                return
        raise ValueError("Không tìm thấy tài khoản.")


class RestaurantService:
    ACTIVE_STATUSES = {"Đã xác nhận", "Đã đến", "Đang phục vụ"}

    def __init__(self):
        self.table_store = JSONStore(TABLES_FILE, DEFAULT_TABLES)
        self.customer_store = JSONStore(CUSTOMERS_FILE, [])
        self.reservation_store = JSONStore(RESERVATIONS_FILE, [])
        self.logger = ActivityLogger()
        if not self.table_store.read(): self.table_store.write(DEFAULT_TABLES, make_backup=False)

    def tables(self): return self.table_store.read()
    def customers(self): return self.customer_store.read()
    def reservations(self): return self.reservation_store.read()

    def save_table_position(self, table_id, x, y):
        data = self.tables()
        for table in data:
            if table["table_id"] == table_id:
                table["x"], table["y"] = int(x), int(y)
                self.table_store.write(data)
                return
        raise ValueError("Không tìm thấy bàn.")

    def add_table(self, name, area, capacity):
        data = self.tables()
        capacity = int(capacity)
        if not name.strip() or capacity < 1: raise ValueError("Tên bàn và sức chứa phải hợp lệ.")
        new_id = f"B{max([int(t['table_id'][1:]) for t in data] + [0]) + 1:02d}"
        data.append({"table_id": new_id, "name": name.strip(), "area": area.strip(), "capacity": capacity,
                     "x": 60, "y": 60, "active": True})
        self.table_store.write(data)
        self.logger.log("system", "ADD_TABLE", new_id)

    def delete_table(self, table_id):
        if any(r["table_id"] == table_id and r["status"] in self.ACTIVE_STATUSES for r in self.reservations()):
            raise ValueError("Bàn đang có đặt chỗ hiệu lực, không thể xóa.")
        data = self.tables()
        new_data = [t for t in data if t["table_id"] != table_id]
        if len(new_data) == len(data): raise ValueError("Không tìm thấy bàn.")
        self.table_store.write(new_data)

    def _check_conflict(self, table_id, date, start, end, exclude_id=None):
        for item in self.reservations():
            if item["reservation_id"] == exclude_id or item["table_id"] != table_id or item["booking_date"] != date:
                continue
            if item["status"] not in self.ACTIVE_STATUSES: continue
            # So sánh sau khi chuẩn hóa HH:MM để "9:00" không bị xếp sau "18:00" như so sánh chuỗi thô.
            if normalize_time(start) < normalize_time(item["end_time"]) and normalize_time(end) > normalize_time(item["start_time"]):
                raise ValueError(f"Bàn đã có lịch {item['start_time']}–{item['end_time']} (mã {item['reservation_id']}).")

    def create_reservation(
        self,
        customer_name,
        phone,
        email,
        table_id,
        booking_date,
        start_time,
        end_time,
        guests,
        deposit,
        note=""
    ):
        phone = validate_customer(customer_name, phone, email)
        start_time = normalize_time(start_time) if start_time else start_time
        end_time = normalize_time(end_time) if end_time else end_time

        guests, deposit = validate_reservation(
            booking_date,
            start_time,
            end_time,
            guests,
            deposit
        )

        validate_not_in_past(booking_date, start_time)

        table = next(
            (t for t in self.tables()
             if t["table_id"] == table_id and t.get("active", True)),
            None
        )

        if not table:
            raise ValueError("Bàn không tồn tại hoặc đang ngừng hoạt động.")
    
        if guests > int(table["capacity"]):
            raise ValueError(
                f"Bàn chỉ có sức chứa {table['capacity']} khách."
            )
    
        self._check_conflict(
            table_id, booking_date, start_time, end_time
        )
    
        customers = self.customers()
    
        customer = next(
            (c for c in customers if c["phone"] == phone),
            None
        )
    
        if customer:
            customer.update({
                "full_name": customer_name.strip(),
                "email": email.strip()
            })
        else:
            customer = Customer(
                f"KH{len(customers)+1:04d}",
                customer_name.strip(),
                phone,
                email.strip(),
                ""
            ).to_dict()
            customers.append(customer)
    
        self.customer_store.write(customers)
    
        reservations = self.reservations()
    
        rid = f"DH{len(reservations)+1:06d}"
    
        while any(r["reservation_id"] == rid for r in reservations):
            rid = f"DH{int(rid[2:])+1:06d}"
    
        reservation = Reservation(
            rid,
            customer["customer_id"],
            customer_name.strip(),
            phone,
            table_id,
            booking_date,
            start_time,
            end_time,
            guests,
            deposit,
            "Đã xác nhận",
            note
        ).to_dict()
    
        reservations.append(reservation)
        self.reservation_store.write(reservations)
    
        self.logger.log("system", "CREATE_RESERVATION", rid)
    
        return reservation

    def update_reservation(self, reservation_id, **changes):
        data = self.reservations()
        target = next((r for r in data if r["reservation_id"] == reservation_id), None)
        if not target: raise ValueError("Không tìm thấy phiếu đặt bàn.")
        if target["status"] in {"Đã hủy", "Hoàn thành"}: raise ValueError("Không thể sửa phiếu đã kết thúc.")
        merged = dict(target); merged.update(changes)
        for key in ("start_time", "end_time"):
            if merged.get(key): merged[key] = normalize_time(merged[key])
        phone = validate_customer(merged["customer_name"], merged["phone"], merged.get("email", ""))
        guests, deposit = validate_reservation(merged["booking_date"], merged["start_time"], merged["end_time"], merged["guests"], merged["deposit"])
        if any(merged[k] != target[k] for k in ("booking_date", "start_time")):
            validate_not_in_past(merged["booking_date"], merged["start_time"])
        table = next((t for t in self.tables() if t["table_id"] == merged["table_id"]), None)
        if not table or guests > table["capacity"]: raise ValueError("Bàn không tồn tại hoặc không đủ sức chứa.")
        self._check_conflict(merged["table_id"], merged["booking_date"], merged["start_time"], merged["end_time"], reservation_id)
        merged["phone"], merged["guests"], merged["deposit"] = phone, guests, deposit
        target.update(merged)
        self.reservation_store.write(data)
        self.logger.log("system", "UPDATE_RESERVATION", reservation_id)
        return target

    def cancel_reservation(self, reservation_id):
        data = self.reservations()
        for item in data:
            if item["reservation_id"] == reservation_id:
                if item["status"] == "Hoàn thành": raise ValueError("Không thể hủy phiếu đã hoàn thành.")
                item["status"] = "Đã hủy"
                self.reservation_store.write(data)
                self.logger.log("system", "CANCEL_RESERVATION", reservation_id)
                return
        raise ValueError("Không tìm thấy phiếu đặt bàn.")

    def update_status(self, reservation_id, status):
        allowed = {"Đã xác nhận", "Đã đến", "Đang phục vụ", "Hoàn thành", "Đã hủy", "Vắng mặt"}
        if status not in allowed: raise ValueError("Trạng thái không hợp lệ.")
        data = self.reservations()
        for item in data:
            if item["reservation_id"] == reservation_id:
                item["status"] = status; self.reservation_store.write(data); return
        raise ValueError("Không tìm thấy phiếu.")

    def search_reservations(self, keyword="", date="", status="Tất cả"):
        key = keyword.strip().lower()
        result = []
        for r in self.reservations():
            if key and key not in r["reservation_id"].lower() and key not in r["customer_name"].lower() and key not in r["phone"]:
                continue
            if date and date != r["booking_date"]: continue
            if status != "Tất cả" and r["status"] != status: continue
            result.append(r)
        return sorted(result, key=lambda x: (x["booking_date"], x["start_time"]))

    def statistics(self, date=None):
        """Thống kê theo một ngày; date=None nghĩa là toàn bộ dữ liệu."""
        reservations = [r for r in self.reservations()
                        if (not date or r["booking_date"] == date)]
        return self._summarize_reservations(reservations)

    def statistics_range(self, start_date, end_date):
        """Thống kê phiếu có ngày đặt trong khoảng, bao gồm cả hai đầu."""
        reservations = [r for r in self.reservations()
                        if start_date <= r["booking_date"] <= end_date]
        return self._summarize_reservations(reservations)

    def _summarize_reservations(self, reservations):
        active = [r for r in reservations if r["status"] in self.ACTIVE_STATUSES]
        tables_count = max(1, len([t for t in self.tables() if t.get("active", True)]))
        used_tables = len({r["table_id"] for r in active})
        return {
            "total": len(reservations),
            "active": len(active),
            "cancelled": sum(r["status"] == "Đã hủy" for r in reservations),
            "deposits": sum(float(r["deposit"]) for r in reservations if r["status"] != "Đã hủy"),
            "utilization": round(used_tables / tables_count * 100, 1),
            "by_status": dict(Counter(r["status"] for r in reservations)),
            "by_table": dict(Counter(r["table_id"] for r in active)),
        }

    def export_csv(self, rows=None):
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        rows = self.reservations() if rows is None else rows
        path = EXPORT_DIR / f"bao_cao_dat_ban_{datetime.now():%Y%m%d_%H%M%S}.csv"
        fields = ["reservation_id", "customer_name", "phone", "table_id", "booking_date", "start_time", "end_time", "guests", "deposit", "status", "note"]
        with path.open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=fields); writer.writeheader()
            for row in rows: writer.writerow({k: row.get(k, "") for k in fields})
        return path

    def backup_all(self):
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        target = BACKUP_DIR / f"full_backup_{stamp}"
        target.mkdir()
        for path in (USERS_FILE, TABLES_FILE, CUSTOMERS_FILE, RESERVATIONS_FILE):
            if path.exists():
                import shutil; shutil.copy2(path, target / path.name)
        return target

    def import_random_customers_api(self, count=5):
        """Gọi Random User API, chuẩn hóa dữ liệu và lưu vào customers.json."""
        url = f"https://randomuser.me/api/?results={max(1, min(int(count), 20))}&nat=vn"
        request = urllib.request.Request(url, headers={"User-Agent": "RestaurantManagementStudentProject/1.0"})
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Không thể lấy dữ liệu API. Kiểm tra Internet và thử lại: {exc}") from exc
        customers = self.customers(); imported = 0
        for person in payload.get("results", []):
            name = person.get("name", {})
            full_name = f"{name.get('first', '')} {name.get('last', '')}".strip()
            phone = ''.join(ch for ch in person.get("phone", "") if ch.isdigit())
            if len(phone) < 9: phone = "09" + str(secrets.randbelow(10**8)).zfill(8)
            if any(c["phone"] == phone for c in customers): continue
            customers.append(Customer(f"KH{len(customers)+1:04d}", full_name or "Khách API", phone,
                                      person.get("email", ""), "Dữ liệu nhập từ Random User API").to_dict())
            imported += 1
        self.customer_store.write(customers)
        api_file = DATA_DIR / "api_customers_last_import.json"
        with api_file.open("w", encoding="utf-8") as file: json.dump(payload, file, ensure_ascii=False, indent=2)
        self.logger.log("system", "API_IMPORT_CUSTOMERS", f"imported={imported}")
        return imported
