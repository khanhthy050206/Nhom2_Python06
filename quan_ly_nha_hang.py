from ban_an import BanAn
from dat_ban import DatBan
from xu_ly_json import XuLyJSON
from nguoi_dung import QuanLy, NhanVien
from datetime import datetime


class QuanLyNhaHang:
    def __init__(self):
        self.luu_tru = XuLyJSON()
        self.ds_ban = []
        self.ds_dat_ban = []
        self.ds_nguoi_dung = []

        self.tai_du_lieu()
        self.tao_tai_khoan_mac_dinh()

    def tai_du_lieu(self):
        self.ds_ban = [
            BanAn.from_dict(x)
            for x in self.luu_tru.doc_du_lieu("ban_an.json")
        ]

        self.ds_dat_ban = [
            DatBan.from_dict(x)
            for x in self.luu_tru.doc_du_lieu("dat_ban.json")
        ]

        self.ds_nguoi_dung = self.luu_tru.doc_du_lieu("nguoi_dung.json")

    def luu_ban(self):
        self.luu_tru.ghi_du_lieu(
            "ban_an.json",
            [x.to_dict() for x in self.ds_ban]
        )

    def luu_dat_ban(self):
        self.luu_tru.ghi_du_lieu(
            "dat_ban.json",
            [x.to_dict() for x in self.ds_dat_ban]
        )

    def luu_tai_khoan(self):
        self.luu_tru.ghi_du_lieu(
            "nguoi_dung.json",
            self.ds_nguoi_dung
        )

    def tao_tai_khoan_mac_dinh(self):
        if not self.ds_nguoi_dung:
            quan_ly = QuanLy("admin", "123456")
            nhan_vien = NhanVien("nhanvien", "123456")

            self.ds_nguoi_dung = [
                quan_ly.to_dict(),
                nhan_vien.to_dict()
            ]
            self.luu_tai_khoan()

    def dang_nhap(self, ten_dang_nhap, mat_khau):
        from nguoi_dung import NguoiDung

        for tk in self.ds_nguoi_dung:
            nguoi_dung = NguoiDung(
                tk["ten_dang_nhap"], "", tk["vai_tro"]
            )
            nguoi_dung._mat_khau = tk["mat_khau"]

            if (
                nguoi_dung.ten_dang_nhap == ten_dang_nhap
                and nguoi_dung.kiem_tra_mat_khau(mat_khau)
            ):
                if tk["vai_tro"] == "QuanLy":
                    return QuanLy(ten_dang_nhap, mat_khau)
                return NhanVien(ten_dang_nhap, mat_khau)

        return None

    def them_ban(self, ma_ban, ten_ban, suc_chua):
        if any(b.ma_ban == ma_ban for b in self.ds_ban):
            return False, "Mã bàn đã tồn tại!"

        try:
            ban = BanAn(ma_ban, ten_ban, suc_chua)
            self.ds_ban.append(ban)
            self.luu_ban()
            return True, "Thêm bàn thành công!"
        except ValueError as loi:
            return False, str(loi)

    def hien_thi_ban(self):
        if not self.ds_ban:
            print("Chưa có bàn ăn!")
            return

        for ban in self.ds_ban:
            print(ban)

    def tim_ban(self, ma_ban):
        for ban in self.ds_ban:
            if ban.ma_ban == ma_ban:
                return ban
        return None

    def sua_ban(self, ma_ban, ten_moi, suc_chua_moi):
        ban = self.tim_ban(ma_ban)

        if ban is None:
            return False, "Không tìm thấy bàn!"

        try:
            if int(suc_chua_moi) <= 0 or not ten_moi:
                raise ValueError("Thông tin bàn không hợp lệ!")

            ban.ten_ban = ten_moi
            ban.suc_chua = int(suc_chua_moi)
            self.luu_ban()
            return True, "Cập nhật bàn thành công!"
        except ValueError as loi:
            return False, str(loi)

    def xoa_ban(self, ma_ban):
        ban = self.tim_ban(ma_ban)

        if ban is None:
            return False, "Không tìm thấy bàn!"

        if any(
            d.ma_ban == ma_ban and d.trang_thai == "Đã đặt"
            for d in self.ds_dat_ban
        ):
            return False, "Bàn đang có lịch đặt, không thể xóa!"

        self.ds_ban.remove(ban)
        self.luu_ban()
        return True, "Xóa bàn thành công!"

    def dat_ban(
        self, ma_dat_ban, ten_khach, sdt,
        ngay_gio, so_nguoi, ma_ban
    ):
        if any(
            d.ma_dat_ban == ma_dat_ban
            for d in self.ds_dat_ban
        ):
            return False, "Mã đặt bàn đã tồn tại!"

        ban = self.tim_ban(ma_ban)

        if ban is None:
            return False, "Không tìm thấy bàn!"

        try:
            dat = DatBan(
                ma_dat_ban, ten_khach, sdt,
                ngay_gio, so_nguoi, ma_ban
            )

            if dat.so_nguoi > ban.suc_chua:
                return False, "Số người vượt quá sức chứa của bàn!"

            gio_dat = datetime.strptime(
                ngay_gio, "%Y-%m-%d %H:%M"
            )

            for cu in self.ds_dat_ban:
                if cu.ma_ban != ma_ban or cu.trang_thai != "Đã đặt":
                    continue

                gio_cu = datetime.strptime(
                    cu.ngay_gio, "%Y-%m-%d %H:%M"
                )

                if abs((gio_dat - gio_cu).total_seconds()) < 7200:
                    return False, "Bàn đã có lịch đặt trong khoảng 2 giờ!"

            self.ds_dat_ban.append(dat)
            self.luu_dat_ban()
            return True, "Đặt bàn thành công!"

        except ValueError as loi:
            return False, str(loi)

    def hien_thi_dat_ban(self):
        if not self.ds_dat_ban:
            print("Chưa có lịch đặt bàn!")
            return

        for dat in self.ds_dat_ban:
            print(dat)

    def tim_dat_ban(self, tu_khoa):
        ket_qua = []

        for dat in self.ds_dat_ban:
            if (
                tu_khoa.lower() in dat.ten_khach.lower()
                or tu_khoa in dat.so_dien_thoai
                or tu_khoa.lower() in dat.ma_dat_ban.lower()
            ):
                ket_qua.append(dat)

        return ket_qua

    def huy_dat_ban(self, ma_dat_ban):
        for dat in self.ds_dat_ban:
            if dat.ma_dat_ban == ma_dat_ban:
                if dat.trang_thai == "Đã hủy":
                    return False, "Lịch đặt đã được hủy trước đó!"

                dat.trang_thai = "Đã hủy"
                self.luu_dat_ban()
                return True, "Hủy đặt bàn thành công!"

        return False, "Không tìm thấy mã đặt bàn!"

    def thong_ke(self):
        tong_ban = len(self.ds_ban)
        tong_dat = len(self.ds_dat_ban)

        da_dat = sum(
            1 for d in self.ds_dat_ban
            if d.trang_thai == "Đã đặt"
        )

        da_huy = sum(
            1 for d in self.ds_dat_ban
            if d.trang_thai == "Đã hủy"
        )

        print("\n===== THỐNG KÊ NHÀ HÀNG =====")
        print("Tổng số bàn:", tong_ban)
        print("Tổng lịch đặt:", tong_dat)
        print("Lịch đang hoạt động:", da_dat)
        print("Lịch đã hủy:", da_huy)

    def sao_luu_du_lieu(self):
        self.luu_tru.sao_luu()

    def khoi_phuc_du_lieu(self):
        self.luu_tru.khoi_phuc()
        self.tai_du_lieu()
