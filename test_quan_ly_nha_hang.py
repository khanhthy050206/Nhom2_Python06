import unittest
import tempfile
import os

from quan_ly_nha_hang import QuanLyNhaHang
from xu_ly_json import XuLyJSON


class TestQuanLyNhaHang(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.ql = QuanLyNhaHang.__new__(QuanLyNhaHang)
        self.ql.luu_tru = XuLyJSON()
        self.ql.luu_tru.thu_muc_data = os.path.join(
            self.temp_dir.name, "data"
        )
        self.ql.luu_tru.thu_muc_backup = os.path.join(
            self.temp_dir.name, "backup"
        )

        os.makedirs(self.ql.luu_tru.thu_muc_data)
        os.makedirs(self.ql.luu_tru.thu_muc_backup)

        self.ql.ds_ban = []
        self.ql.ds_dat_ban = []
        self.ql.ds_nguoi_dung = []

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_them_ban_thanh_cong(self):
        ok, _ = self.ql.them_ban("B01", "Bàn 1", 4)
        self.assertTrue(ok)
        self.assertEqual(len(self.ql.ds_ban), 1)

    def test_khong_them_trung_ma_ban(self):
        self.ql.them_ban("B01", "Bàn 1", 4)
        ok, _ = self.ql.them_ban("B01", "Bàn 2", 4)
        self.assertFalse(ok)

    def test_dat_ban_thanh_cong(self):
        self.ql.them_ban("B01", "Bàn 1", 4)

        ok, _ = self.ql.dat_ban(
            "D01", "Nguyen Van A", "0901234567",
            "2026-12-01 18:00", 2, "B01"
        )

        self.assertTrue(ok)
        self.assertEqual(len(self.ql.ds_dat_ban), 1)

    def test_so_nguoi_vuot_suc_chua(self):
        self.ql.them_ban("B01", "Bàn 1", 2)

        ok, _ = self.ql.dat_ban(
            "D01", "Nguyen Van A", "0901234567",
            "2026-12-01 18:00", 5, "B01"
        )

        self.assertFalse(ok)

    def test_huy_dat_ban(self):
        self.ql.them_ban("B01", "Bàn 1", 4)

        self.ql.dat_ban(
            "D01", "Nguyen Van A", "0901234567",
            "2026-12-01 18:00", 2, "B01"
        )

        ok, _ = self.ql.huy_dat_ban("D01")

        self.assertTrue(ok)
        self.assertEqual(
            self.ql.ds_dat_ban[0].trang_thai, "Đã hủy"
        )


if __name__ == "__main__":
    unittest.main()
