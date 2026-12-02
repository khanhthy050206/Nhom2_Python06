import hashlib


class NguoiDung:
    def __init__(self, ten_dang_nhap, mat_khau, vai_tro):
        self.ten_dang_nhap = ten_dang_nhap
        self._mat_khau = self.ma_hoa(mat_khau)
        self.vai_tro = vai_tro

    @staticmethod
    def ma_hoa(mat_khau):
        return hashlib.sha256(mat_khau.encode()).hexdigest()

    def kiem_tra_mat_khau(self, mat_khau):
        return self._mat_khau == self.ma_hoa(mat_khau)

    def hien_thi_quyen(self):
        return "Người dùng thông thường"

    def to_dict(self):
        return {
            "ten_dang_nhap": self.ten_dang_nhap,
            "mat_khau": self._mat_khau,
            "vai_tro": self.vai_tro
        }


class QuanLy(NguoiDung):
    def __init__(self, ten_dang_nhap, mat_khau):
        super().__init__(ten_dang_nhap, mat_khau, "QuanLy")

    def hien_thi_quyen(self):
        return "Có toàn quyền quản lý hệ thống"


class NhanVien(NguoiDung):
    def __init__(self, ten_dang_nhap, mat_khau):
        super().__init__(ten_dang_nhap, mat_khau, "NhanVien")

    def hien_thi_quyen(self):
        return "Được xem bàn, đặt bàn và hủy đặt bàn"
