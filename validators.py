"""Kiểm tra dữ liệu bằng điều kiện và Regular Expression."""
import re
from datetime import datetime

PHONE_RE = re.compile(r"^(0|\+84)(3|5|7|8|9)[0-9]{8}$")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
CODE_RE = re.compile(r"^DH[0-9]{6}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def normalize_time(text):
    """Chuẩn hóa giờ về dạng HH:MM (thêm số 0 đầu), vd '9:00' -> '09:00'."""
    try: return datetime.strptime(text.strip(), "%H:%M").strftime("%H:%M")
    except ValueError as exc: raise ValueError("Giờ phải có định dạng HH:MM.") from exc


def validate_not_in_past(date_text, start_text):
    """Không cho đặt bàn có giờ bắt đầu đã qua trong ngày hôm nay."""
    now = datetime.now()
    start = datetime.strptime(f"{date_text} {normalize_time(start_text)}", "%Y-%m-%d %H:%M")
    if start < now: raise ValueError("Giờ bắt đầu đã qua, vui lòng chọn khung giờ sau thời điểm hiện tại.")


def validate_customer(name, phone, email=""):
    if not name.strip(): raise ValueError("Họ tên khách hàng không được để trống.")
    normalized = phone.strip().replace(" ", "")
    if not PHONE_RE.fullmatch(normalized): raise ValueError("Số điện thoại không hợp lệ (VD: 0912345678).")
    if email.strip() and not EMAIL_RE.fullmatch(email.strip()): raise ValueError("Email không đúng định dạng.")
    return normalized


def validate_reservation(date_text, start_text, end_text, guests, deposit):
    if not DATE_RE.fullmatch(date_text): raise ValueError("Ngày phải có định dạng YYYY-MM-DD.")
    try: booking_date = datetime.strptime(date_text, "%Y-%m-%d").date()
    except ValueError as exc: raise ValueError("Ngày đặt bàn không tồn tại.") from exc
    if booking_date < datetime.now().date(): raise ValueError("Không thể đặt bàn ở ngày trong quá khứ.")
    try:
        start = datetime.strptime(start_text, "%H:%M")
        end = datetime.strptime(end_text, "%H:%M")
    except ValueError as exc: raise ValueError("Giờ phải có định dạng HH:MM.") from exc
    if end <= start: raise ValueError("Giờ kết thúc phải sau giờ bắt đầu.")
    try: guests, deposit = int(guests), float(deposit)
    except (TypeError, ValueError) as exc: raise ValueError("Số khách và tiền cọc phải là số.") from exc
    if guests < 1 or guests > 30: raise ValueError("Số khách phải từ 1 đến 30.")
    if deposit < 0: raise ValueError("Tiền cọc không được âm.")
    return guests, deposit
