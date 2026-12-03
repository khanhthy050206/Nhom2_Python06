"""Các lớp dữ liệu và nghiệp vụ cốt lõi (OOP)."""
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Dict, Any


class User:
    def __init__(self, username: str, full_name: str, role: str):
        self._username = username
        self._full_name = full_name
        self._role = role

    @property
    def username(self): return self._username
    @property
    def full_name(self): return self._full_name
    @property
    def role(self): return self._role

    def permissions(self):
        """Phương thức mặc định; lớp con ghi đè để thể hiện đa hình."""
        return {"view", "create_reservation"}


class Admin(User):
    def __init__(self, username, full_name):
        super().__init__(username, full_name, "admin")

    def permissions(self):
        return {"view", "create_reservation", "edit_reservation", "delete_reservation",
                "manage_tables", "manage_users", "manage_customers", "statistics", "backup", "export"}


class Staff(User):
    def __init__(self, username, full_name):
        super().__init__(username, full_name, "staff")

    def permissions(self):
        return {"view", "create_reservation", "edit_reservation", "manage_customers", "statistics", "export"}


def user_from_dict(data: Dict[str, Any]) -> User:
    if data.get("role") == "admin":
        return Admin(data["username"], data.get("full_name", data["username"]))
    return Staff(data["username"], data.get("full_name", data["username"]))


@dataclass
class RestaurantTable:
    table_id: str
    name: str
    area: str
    capacity: int
    x: int = 50
    y: int = 50
    active: bool = True

    def to_dict(self): return asdict(self)


@dataclass
class Customer:
    customer_id: str
    full_name: str
    phone: str
    email: str = ""
    note: str = ""

    def to_dict(self): return asdict(self)


@dataclass
class Reservation:
    reservation_id: str
    customer_id: str
    customer_name: str
    phone: str
    table_id: str
    booking_date: str
    start_time: str
    end_time: str
    guests: int
    deposit: float
    status: str = "Đã xác nhận"
    note: str = ""
    created_at: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat(timespec="seconds")

    def to_dict(self): return asdict(self)
