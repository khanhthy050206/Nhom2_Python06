from datetime import datetime


class DatBan:
    def __init__(
        self, ma_dat_ban, ten_khach, so_dien_thoai,
        ngay_gio, so_nguoi, ma_ban, trang_thai="Đã đặt"
    ):
        if not all([
            ma_dat_ban, ten_khach, so_dien_thoai,
            ngay_gio, ma_ban
        ]):
            raise ValueError("Không được bỏ trống thông tin đặt bàn!")

        if int(so_nguoi) <= 0:
            raise ValueError("Số người phải lớn hơn 0!")

        try:
            datetime.strptime(ngay_gio, "%Y-%m-%d %H:%M")
        except ValueError:
            raise ValueError("Ngày giờ phải có dạng YYYY-MM-DD HH:MM!")

        self.ma_dat_ban = ma_dat_ban
        self.ten_khach = ten_khach
        self.so_dien_thoai = so_dien_thoai
        self.ngay_gio = ngay_gio
        self.so_nguoi = int(so_nguoi)
        self.ma_ban = ma_ban
        self.trang_thai = trang_thai

    def to_dict(self):
        return {
            "ma_dat_ban": self.ma_dat_ban,
            "ten_khach": self.ten_khach,
            "so_dien_thoai": self.so_dien_thoai,
            "ngay_gio": self.ngay_gio,
            "so_nguoi": self.so_nguoi,
            "ma_ban": self.ma_ban,
            "trang_thai": self.trang_thai
        }

    @classmethod
    def from_dict(cls, du_lieu):
        return cls(
            du_lieu["ma_dat_ban"],
            du_lieu["ten_khach"],
            du_lieu["so_dien_thoai"],
            du_lieu["ngay_gio"],
            du_lieu["so_nguoi"],
            du_lieu["ma_ban"],
            du_lieu.get("trang_thai", "Đã đặt")
        )

    def __str__(self):
        return (
            f"Mã đặt: {self.ma_dat_ban} | "
            f"Khách: {self.ten_khach} | "
            f"SĐT: {self.so_dien_thoai} | "
            f"Ngày giờ: {self.ngay_gio} | "
            f"Số người: {self.so_nguoi} | "
            f"Mã bàn: {self.ma_ban} | "
            f"Trạng thái: {self.trang_thai}"
        )
