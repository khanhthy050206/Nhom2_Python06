# HỆ THỐNG QUẢN LÝ ĐẶT BÀN NHÀ HÀNG

Đồ án học phần Lập trình Python – giao diện Tkinter, lập trình hướng đối tượng, lưu trữ JSON.

## 1. Yêu cầu môi trường
- Python 3.10 trở lên (khuyến nghị Python 3.11/3.12).
- Windows 10/11 hoặc Linux/macOS có Tkinter.
- Kết nối Internet chỉ cần khi sử dụng chức năng nhập khách hàng từ Random User API.
- Không cần cài MySQL hay hệ quản trị cơ sở dữ liệu. Dữ liệu chính được lưu trong `data/*.json`.

## 2. Cài đặt và chạy
1. Giải nén thư mục dự án.
2. Mở Terminal/CMD tại thư mục `restaurant_management_system`.
3. Kiểm tra Python: `python --version`.
4. Nếu thư mục `data` chưa có dữ liệu, chạy `python seed_data.py` để tạo dữ liệu mẫu. Có thể bỏ qua bước này vì ứng dụng tự tạo file JSON và tài khoản quản trị mặc định.
5. Chạy `python main.py`.

Tài khoản quản trị mặc định lần chạy đầu: `admin` / `Admin@123`. Đổi mật khẩu ngay sau khi đăng nhập lần đầu.

## 3. Chức năng
- Đăng nhập, đăng xuất, đăng ký tài khoản nhân viên, đổi mật khẩu; mật khẩu được băm PBKDF2-HMAC-SHA256 kèm salt.
- Quản lý đặt bàn: tạo, xem, cập nhật, hủy, tìm theo mã/tên/số điện thoại, lọc theo ngày/trạng thái.
- Kiểm tra trùng thời gian, sức chứa bàn, số điện thoại, email, ngày giờ và tiền cọc.
- Quản lý sơ đồ bàn trên Canvas; kéo thả để lưu vị trí; thêm/xóa bàn.
- Quản lý khách hàng, thống kê tỷ lệ sử dụng bàn, trạng thái phiếu và tiền cọc.
- Nhập dữ liệu khách hàng mẫu qua Random User API, làm sạch và lưu JSON.
- Xuất báo cáo CSV, ghi nhật ký hoạt động, sao lưu dữ liệu và khôi phục bản sao gần nhất.

## 4. Cấu trúc thư mục
```
restaurant_management_system/
├── main.py                 # Điểm khởi chạy, sử dụng sys
├── config.py               # Đường dẫn, hằng số, cấu hình giao diện
├── models.py               # User, Admin, Staff, RestaurantTable, Customer, Reservation
├── validators.py           # Regex và kiểm tra nghiệp vụ
├── storage.py              # JSONStore: đọc/ghi nguyên tử và backup
├── services.py             # AuthService, RestaurantService, API, thống kê, CSV
├── widgets.py              # Custom TableMapCanvas kéo thả
├── ui.py                   # Giao diện Tkinter
├── seed_data.py            # Tạo dữ liệu mẫu
├── data/                   # JSON và nhật ký
├── tests/                  # Kiểm thử unittest
└── exports/                # Báo cáo CSV được xuất
```

## 5. File dữ liệu
- `users.json`: tài khoản, vai trò, salt và password hash; không lưu mật khẩu thuần.
- `tables.json`: mã bàn, khu vực, sức chứa, vị trí Canvas.
- `customers.json`: hồ sơ khách hàng.
- `reservations.json`: phiếu đặt bàn, thời gian, số khách, tiền cọc, trạng thái.
- `activity.log`: nhật ký đăng nhập và thao tác.
- `backups/`: các bản sao lưu trước khi ghi JSON.

Nếu file JSON bị xóa, chạy `python seed_data.py` hoặc mở ứng dụng để tạo cấu trúc dữ liệu mặc định. Nếu JSON hỏng, không ghi đè file lỗi; hãy giữ lại file và khôi phục từ bản sao lưu trong menu Dữ liệu.

## 6. Kiểm thử
Chạy: `python -m unittest discover -s tests -v`

Các test kiểm tra Regex, email, ngày giờ, tiền cọc âm, file thiếu/rỗng/sai JSON, đăng nhập, tạo đặt bàn, trùng lịch, tìm kiếm, hủy phiếu và sức chứa bàn.

## 7. Đóng gói EXE (Windows)
Cài PyInstaller: `python -m pip install pyinstaller`
Sau đó chạy: `pyinstaller --noconfirm --windowed --name RestaurantManagement main.py`
File thực thi nằm trong `dist/RestaurantManagement/` hoặc `dist/RestaurantManagement.exe` tùy tùy chọn đóng gói. Vì chương trình cần thư mục `data`, hãy đặt `data` cạnh file EXE khi phân phối. Kiểm tra chạy trên máy khác trước khi nộp.

## 8. API và nguồn dữ liệu
- Random User API: https://randomuser.me/ – tạo dữ liệu người dùng giả lập để minh họa chức năng lấy dữ liệu bên ngoài. Dữ liệu API chỉ dùng để kiểm thử, không phải thông tin khách hàng thật.
- Thư viện giao diện: Tkinter/ttk (Python Standard Library).

## 9. Phạm vi mô phỏng
Đây là phần mềm đồ án học tập. Tỷ lệ sử dụng bàn được tính theo số bàn có ít nhất một phiếu hiệu lực trong phạm vi ngày được chọn chia cho tổng số bàn đang hoạt động; không phải phép đo thời lượng sử dụng thực tế. Tiền cọc được ghi nhận theo phiếu, chưa tích hợp cổng thanh toán.
