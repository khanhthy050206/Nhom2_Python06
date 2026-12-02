import json
import os
import shutil
from datetime import datetime


class XuLyJSON:
    def __init__(self):
        self.thu_muc_data = "data"
        self.thu_muc_backup = "backup"

        os.makedirs(self.thu_muc_data, exist_ok=True)
        os.makedirs(self.thu_muc_backup, exist_ok=True)

    def doc_du_lieu(self, ten_file):
        duong_dan = os.path.join(self.thu_muc_data, ten_file)

        if not os.path.exists(duong_dan):
            return []

        try:
            with open(duong_dan, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print("Lỗi đọc dữ liệu:", ten_file)
            return []

    def ghi_du_lieu(self, ten_file, du_lieu):
        duong_dan = os.path.join(self.thu_muc_data, ten_file)

        try:
            with open(duong_dan, "w", encoding="utf-8") as file:
                json.dump(du_lieu, file, ensure_ascii=False, indent=4)
            return True
        except OSError:
            print("Không thể ghi dữ liệu!")
            return False

    def sao_luu(self):
        thoi_gian = datetime.now().strftime("%Y%m%d_%H%M%S")
        thu_muc = os.path.join(self.thu_muc_backup, thoi_gian)

        os.makedirs(thu_muc, exist_ok=True)

        for ten_file in os.listdir(self.thu_muc_data):
            nguon = os.path.join(self.thu_muc_data, ten_file)
            dich = os.path.join(thu_muc, ten_file)

            if os.path.isfile(nguon):
                shutil.copy2(nguon, dich)

        print("Sao lưu dữ liệu thành công!")

    def khoi_phuc(self):
        cac_ban_sao = [
            os.path.join(self.thu_muc_backup, ten)
            for ten in os.listdir(self.thu_muc_backup)
            if os.path.isdir(os.path.join(self.thu_muc_backup, ten))
        ]

        if not cac_ban_sao:
            print("Chưa có bản sao lưu!")
            return

        cac_ban_sao.sort(reverse=True)
        ban_sao_moi_nhat = cac_ban_sao[0]

        for ten_file in os.listdir(ban_sao_moi_nhat):
            nguon = os.path.join(ban_sao_moi_nhat, ten_file)
            dich = os.path.join(self.thu_muc_data, ten_file)
            shutil.copy2(nguon, dich)

        print("Khôi phục dữ liệu thành công!")
