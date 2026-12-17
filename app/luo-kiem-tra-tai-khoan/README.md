# Kiểm tra tài khoản Muse

Công cụ riêng (không dùng chung dữ liệu với LUO Studio). Đọc danh sách tài khoản từ Google Sheet, đăng nhập từng tài
khoản bằng mã gửi về hộp thư của nó, chờ Muse hiện **Connected**, đọc hạn mức rồi ghi kết quả.

Mở: bấm đúp `Kiem tra tai khoan Muse.bat` ở thư mục gốc (giao diện ở http://127.0.0.1:8791).

Dòng lệnh:

    python kiem_tra.py --thong-ke
    python kiem_tra.py --chay --tabs taikhoan --trang-thai "chưa dùng" --gioi-han 10
    python kiem_tra.py --chay --email a@x.com --vpn tat
    python kiem_tra.py --csv ket-qua.csv

| File | Việc |
|---|---|
| `sheet.py` | đọc các tab của sheet, nhận ra cột theo nội dung |
| `hop_thu.py` | lấy mã từ 5 kiểu hộp thư: worker, tempmail (tuan89 / accgiare), outlook, generator.email, trang lạ |
| `muse.py` | mở trình duyệt, đăng nhập, chờ Connected, đọc Usage, phân loại lỗi (`DAU_HIEU`) |
| `vpn.py` | tải và bật Touch VPN (Edge / Chromium / Chrome for Testing) |
| `kiem_tra.py` | chạy lô, lưu kết quả, giao diện web |
| `tong_ket.py` | tạo file Excel tổng kết `tong-ket.xlsx` từ kết quả đã lưu |
| `thu_video.py` | thử tạo một video thật bằng tài khoản "Dùng được" (`--so 5` hoặc `--email`), ghi tài khoản nào Muse không cho tạo video; chạy bằng Python trong `.venv`, tốn hạn mức |

**Hộp thư đòi captcha:** generator.email có thể bắt kéo thanh trượt sau nhiều lượt đọc. Tool không giải captcha: ghi
"Hộp thư đòi captcha" (tài khoản chưa được kiểm tra), không xin mã Muse, và sau 3 lần liền thì bỏ qua các hộp cùng
loại còn lại trong lô. Chạy lại những tài khoản đó vào lúc khác.

Dữ liệu ở `userdata/kiem-tra-tai-khoan/`: `ket-qua.json` (có cookie đăng nhập, không chia sẻ), `anh/` (ảnh chụp khi lỗi),
`touchvpn/` (bộ cài Touch VPN).

Gặp trang lỗi mới chưa có tên: xem "Trang Muse" trong chi tiết dòng đó rồi thêm mẫu vào `DAU_HIEU` trong `muse.py`.
