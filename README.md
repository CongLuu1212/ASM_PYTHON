# News Aggregator (CLI) — Python + MySQL

Mô tả
Project này là một ứng dụng chạy trên Terminal (CLI) thực hiện bài tập: quản lý nguồn tin, thu thập danh sách link bài viết và lấy nội dung chi tiết để lưu vào MySQL. Hệ thống tách riêng hai giai đoạn: (1) lấy danh sách link, (2) lấy nội dung chi tiết — mỗi giai đoạn được quản lý bởi một cronjob riêng.

Chuẩn bị
1. Sao chép `config_example.py` thành `config.py` và cấu hình thông tin MySQL của bạn.
2. Cài đặt các thư viện phụ thuộc:

```bash
pip install -r requirements.txt
```

3. Tạo database và các bảng bằng cách chạy CLI và chọn `Khởi tạo Database`, hoặc import file SQL trực tiếp:

```bash
mysql -u root -p < models.sql
```

Sử dụng
- Chạy giao diện CLI:

```bash
python cli.py
```

- Các mục trong menu:
  - Quản lý nguồn (Manage Sources): Thêm / Sửa / Xóa / Xem nguồn (khi thêm chọn category).
  - Xem tin (View Articles): Hiển thị phân trang, 10 tin mỗi trang. Dùng `N` / `P` để chuyển trang.
  - Điều khiển Cronjob: Chạy lấy link hoặc lấy nội dung một lần, hoặc khởi động scheduler để chạy tự động.

Scheduler (Lịch trình)
- `scheduler.py` đăng ký hai công việc:
  - Hằng ngày lúc 08:00: lấy danh sách link từ các nguồn (lưu với `status=0`).
  - Mỗi 30 phút: lấy nội dung chi tiết cho các bài có `status=0` và cập nhật `status=1`.

Ghi chú & Khuyến nghị
- Điền chính xác `config.py` trước khi chạy (ví dụ XAMPP: user `root`, password rỗng nếu dùng mặc định).
- Bộ crawler hiện dùng quy tắc đơn giản với `requests` + `BeautifulSoup`. Đã có parser riêng cho VnExpress và Tuổi Trẻ nhưng bạn có thể bổ sung selector cụ thể cho từng trang để tăng độ chính xác.
- Script đã thêm `User-Agent` và timeout để giảm nguy cơ bị chặn; cân nhắc tuân thủ `robots.txt` và giới hạn tốc độ khi crawl.

Video Demo
- Ghi một đoạn screencast ngắn demo các chức năng: thêm nguồn, chạy cronjob, và xem phân trang.
- Sau khi upload video lên Google Drive, dán link chia sẻ (Anyone with the link) vào phần dưới.

Demo video link: <https://drive.google.com/file/d/1K50iOAWdDJLsctAScSxiRTb0UqHH5by_/view?usp=drive_link>

Nếu bạn muốn upload bằng script, xem `upload_to_drive.py` và làm theo hướng dẫn trong file để tạo OAuth credentials và upload video (script sẽ in link chia sẻ để bạn dán vào `README.md`).
