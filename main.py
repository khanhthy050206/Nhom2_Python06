from quan_ly_nha_hang import QuanLyNhaHang


def nhap_thong_tin_dat_ban():
    print("\n===== THÔNG TIN ĐẶT BÀN =====")
    ma = input("Mã đặt bàn: ").strip()
    ten = input("Tên khách hàng: ").strip()
    sdt = input("Số điện thoại: ").strip()
    ngay = input("Ngày giờ (YYYY-MM-DD HH:MM): ").strip()
    so_nguoi = input("Số người: ").strip()
    ma_ban = input("Mã bàn: ").strip()

    return ma, ten, sdt, ngay, so_nguoi, ma_ban


def menu():
    ql = QuanLyNhaHang()

    print("===== ĐĂNG NHẬP HỆ THỐNG =====")
    ten = input("Tên đăng nhập: ").strip()
    mat_khau = input("Mật khẩu: ").strip()

    nguoi_dung = ql.dang_nhap(ten, mat_khau)

    if nguoi_dung is None:
        print("Tên đăng nhập hoặc mật khẩu không đúng!")
        return

    print("\nXin chào:", nguoi_dung.ten_dang_nhap)
    print("Quyền:", nguoi_dung.hien_thi_quyen())

    la_quan_ly = nguoi_dung.vai_tro == "QuanLy"

    while True:
        print("\n========== QUẢN LÝ NHÀ HÀNG ==========")
        print("1. Xem danh sách bàn")
        print("2. Đặt bàn")
        print("3. Xem danh sách đặt bàn")
        print("4. Tìm kiếm đặt bàn")
        print("5. Hủy đặt bàn")

        if la_quan_ly:
            print("6. Thêm bàn")
            print("7. Sửa bàn")
            print("8. Xóa bàn")
            print("9. Thống kê")
            print("10. Sao lưu dữ liệu")
            print("11. Khôi phục dữ liệu")

        print("0. Đăng xuất")
        chon = input("Chọn chức năng: ").strip()

        if chon == "1":
            ql.hien_thi_ban()

        elif chon == "2":
            du_lieu = nhap_thong_tin_dat_ban()
            ok, thong_bao = ql.dat_ban(*du_lieu)
            print(thong_bao)

        elif chon == "3":
            ql.hien_thi_dat_ban()

        elif chon == "4":
            tu_khoa = input("Nhập tên, số điện thoại hoặc mã đặt: ")
            ket_qua = ql.tim_dat_ban(tu_khoa)

            if ket_qua:
                for dat in ket_qua:
                    print(dat)
            else:
                print("Không tìm thấy kết quả!")

        elif chon == "5":
            ma = input("Nhập mã đặt bàn cần hủy: ")
            ok, thong_bao = ql.huy_dat_ban(ma)
            print(thong_bao)

        elif chon == "6" and la_quan_ly:
            ma = input("Mã bàn: ")
            ten_ban = input("Tên bàn: ")
            suc_chua = input("Sức chứa: ")
            ok, thong_bao = ql.them_ban(ma, ten_ban, suc_chua)
            print(thong_bao)

        elif chon == "7" and la_quan_ly:
            ma = input("Mã bàn cần sửa: ")
            ten_ban = input("Tên mới: ")
            suc_chua = input("Sức chứa mới: ")
            ok, thong_bao = ql.sua_ban(ma, ten_ban, suc_chua)
            print(thong_bao)

        elif chon == "8" and la_quan_ly:
            ma = input("Mã bàn cần xóa: ")
            ok, thong_bao = ql.xoa_ban(ma)
            print(thong_bao)

        elif chon == "9" and la_quan_ly:
            ql.thong_ke()

        elif chon == "10" and la_quan_ly:
            ql.sao_luu_du_lieu()

        elif chon == "11" and la_quan_ly:
            xac_nhan = input(
                "Khôi phục sẽ thay dữ liệu hiện tại. Tiếp tục? (y/n): "
            ).lower()

            if xac_nhan == "y":
                ql.khoi_phuc_du_lieu()

        elif chon == "0":
            print("Đã đăng xuất!")
            break

        else:
            print("Lựa chọn không hợp lệ hoặc bạn không có quyền!")


if __name__ == "__main__":
    menu()
