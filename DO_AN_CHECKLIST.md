# ĐỐI CHIẾU QUY ĐỊNH ĐỒ ÁN VÀ THIẾT KẾ

## 1. Mô hình lớp

```mermaid
classDiagram
    class User {
      -username
      -full_name
      -role
      +permissions()
    }
    class Admin {
      +permissions()
    }
    class Staff {
      +permissions()
    }
    class RestaurantTable {
      +table_id
      +name
      +area
      +capacity
      +x
      +y
    }
    class Customer {
      +customer_id
      +full_name
      +phone
      +email
    }
    class Reservation {
      +reservation_id
      +customer_id
      +table_id
      +booking_date
      +start_time
      +end_time
      +guests
      +deposit
      +status
    }
    class JSONStore {
      +read()
      +write()
      +restore_latest()
    }
    class AuthService {
      +register()
      +login()
      +change_password()
    }
    class RestaurantService {
      +create_reservation()
      +update_reservation()
      +cancel_reservation()
      +search_reservations()
      +statistics()
      +export_csv()
      +import_random_customers_api()
    }
    User <|-- Admin
    User <|-- Staff
    RestaurantService ..> JSONStore
    AuthService ..> JSONStore
    RestaurantService ..> Reservation
    RestaurantService ..> Customer
    RestaurantService ..> RestaurantTable
```

## 2. Ma trận phân quyền

| Chức năng | Admin | Nhân viên |
|---|---:|---:|
| Xem dữ liệu, thống kê | Có | Có |
| Tạo đặt bàn | Có | Có |
| Cập nhật/chuyển bàn | Có | Có |
| Hủy đặt bàn | Có | Không |
| Quản lý danh mục bàn | Có | Chỉ xem sơ đồ |
| Sao lưu/khôi phục | Có | Không |
| Xuất CSV | Có | Có |
| Đăng ký tài khoản nhân viên | Có thể đăng ký qua màn hình tạo tài khoản | Có thể đăng ký qua màn hình tạo tài khoản |

## 3. Đối chiếu các yêu cầu trong PDF

| Yêu cầu | Vị trí triển khai |
|---|---|
| Python cơ bản, module | `config.py`, `main.py`, `seed_data.py`, các module còn lại |
| Tối thiểu 4 lớp, đóng gói, kế thừa/đa hình | `models.py`, `services.py`; `Admin` và `Staff` ghi đè `permissions()` |
| JSON, đọc/ghi an toàn, backup | `storage.py`; dữ liệu trong `data/` |
| CRUD + tìm kiếm/lọc | `RestaurantService` và tab Đặt bàn trong `ui.py` |
| Kiểm tra Regex | `validators.py`: số điện thoại, email, mã đặt bàn, ngày |
| Tkinter, Treeview, Canvas, Menu, DateEntry | `ui.py`, `widgets.py` |
| Sơ đồ bàn kéo thả | `TableMapCanvas` trong `widgets.py` |
| Đăng ký, đăng nhập, đổi mật khẩu, phân quyền | `AuthService` và màn hình đăng nhập trong `ui.py` |
| API, làm sạch và lưu JSON | `RestaurantService.import_random_customers_api()` |
| Random tạo dữ liệu mẫu | `seed_data.py` |
| CSV, nhật ký | `services.py`, `data/activity.log`, `exports/` |
| `sys` | `main.py --version` |
| Kiểm thử | `tests/test_services.py` |
| Đóng gói | Hướng dẫn PyInstaller trong `README.md` |

## 4. Bảng kiểm thử đã chạy

Kết quả dưới đây là kết quả chạy tự động trong môi trường phát triển. Nhóm cần chạy lại trên máy nộp bài và bổ sung ảnh chụp màn hình thực tế.

| STT | Trường hợp kiểm thử | Kết quả mong đợi | Kết quả thực tế | Trạng thái |
|---:|---|---|---|---|
| 1 | Số điện thoại đúng định dạng | Chấp nhận | Chấp nhận | Đạt |
| 2 | Số điện thoại sai | Báo lỗi | Báo lỗi | Đạt |
| 3 | Email sai định dạng | Báo lỗi | Báo lỗi | Đạt |
| 4 | Giờ kết thúc trước giờ bắt đầu | Báo lỗi | Báo lỗi | Đạt |
| 5 | Tiền cọc âm | Báo lỗi | Báo lỗi | Đạt |
| 6 | File JSON chưa tồn tại | Tạo file mặc định | Tạo file mặc định | Đạt |
| 7 | File JSON rỗng | Trả dữ liệu mặc định | Trả dữ liệu mặc định | Đạt |
| 8 | File JSON sai cú pháp | Phát sinh lỗi rõ ràng | Phát sinh ValueError | Đạt |
| 9 | Đăng nhập admin đúng | Đăng nhập thành công | Thành công | Đạt |
| 10 | Đăng nhập sai mật khẩu | Từ chối đăng nhập | Từ chối đăng nhập | Đạt |
| 11 | Tạo phiếu đặt bàn hợp lệ | Lưu phiếu | Lưu phiếu | Đạt |
| 12 | Đặt trùng khung giờ cùng bàn | Từ chối | Từ chối | Đạt |
| 13 | Tìm phiếu theo số điện thoại | Trả đúng phiếu | Trả đúng phiếu | Đạt |
| 14 | Hủy phiếu | Chuyển trạng thái thành Đã hủy | Thành công | Đạt |
| 15 | Số khách vượt sức chứa | Từ chối | Từ chối | Đạt |

## 5. Những nội dung nhóm cần tự thực hiện trước khi nộp

1. Chạy ứng dụng trên Windows có giao diện Tkinter và chụp ảnh các màn hình: đăng nhập, tổng quan, đặt bàn, sơ đồ bàn, khách hàng, thống kê.
2. Gọi thử API khi có Internet; lưu ảnh kết quả và ghi nhận trường hợp mất kết nối.
3. Đổi mật khẩu admin mặc định trước khi demo.
4. Tạo bản EXE bằng PyInstaller trên Windows; thử trên máy khác và đảm bảo thư mục `data` đi kèm.
5. Điền tên thành viên, phân công, tỷ lệ đóng góp, tiến độ thực tế vào báo cáo.
6. Đọc và hiểu mã nguồn; không trình bày các chức năng chưa tự chạy thử hoặc chưa hiểu.
