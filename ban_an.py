class BanAn:
    def __init__(self, ma_ban, ten_ban, suc_chua, trang_thai="Trống"):
        if not ma_ban or not ten_ban:
            raise ValueError("Mã bàn và tên bàn không được để trống!")

        if int(suc_chua) <= 0:
            raise ValueError("Sức chứa phải lớn hơn 0!")

        self.ma_ban = ma_ban
        self.ten_ban = ten_ban
        self.suc_chua = int(suc_chua)
        self.trang_thai = trang_thai

    def cap_nhat_trang_thai(self, trang_thai):
        self.trang_thai = trang_thai

    def to_dict(self):
        return {
            "ma_ban": self.ma_ban,
            "ten_ban": self.ten_ban,
            "suc_chua": self.suc_chua,
            "trang_thai": self.trang_thai
        }

    @classmethod
    def from_dict(cls, du_lieu):
        return cls(
            du_lieu["ma_ban"],
            du_lieu["ten_ban"],
            du_lieu["suc_chua"],
            du_lieu.get("trang_thai", "Trống")
        )

    def __str__(self):
        return (
            f"Mã bàn: {self.ma_ban} | "
            f"Tên bàn: {self.ten_ban} | "
            f"Sức chứa: {self.suc_chua} | "
            f"Trạng thái: {self.trang_thai}"
        )
