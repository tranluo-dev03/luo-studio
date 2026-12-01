# bbq-phong-van-gia-su-ai

Một dự án 2 phần: phần 1 cảnh thường 30 cảnh (9 không lời; BBQ → phòng chờ → phỏng vấn → bếp → bàn ăn),
phần 2 ghép 2 lớp 17 cảnh (robot ô ngang trên, người học toàn khung), sửa "I am Mexico" → "I am from Mexico".

| File | Nội dung |
|---|---|
| `KICH-BAN-BBQ-PHONG-VAN.txt` | sinh bằng `cong-cu/tao_kich_ban.py` |
| `BIEN-THE-BBQ-PHONG-VAN.json` | sinh bằng `cong-cu/tao_bien_the.py` (1 biến thể bám video gốc) |
| `PHAN-TICH-VIDEO-MAU.md` | bảng hành động, chỗ đơn giản hoá |
| `app/production/types/bbq-phong-van-gia-su-ai/` | gen.py, post.py, config.json (sao từ taxi-gia-su-ai) |

App quảng cáo trong lời thoại: **Talka AI** (video mẫu là LangLearn; đổi 30/11/2026). Outro chọn trong Thương hiệu phải là của Talka AI.

Nhân vật (kho, người dùng chọn 30/11/2026; sửa ở `MA` trong `cong-cu/tao_bien_the.py`):

| Vai | Mã kho |
|---|---|
| HOC (mẹ trẻ bế con) | `NU-20-30-LAT-06` |
| CHONG | `NAM-20-30-LAT-08` |
| BAN (người dùng không chỉ định, Claude chọn) | `NAM-20-30-LAT-02` |
| JEFA | `NU-30-45-AUMY-02` |
| CHI (kho chỉ có tới 30-45t, chọn người tóc bạc) | `NU-30-45-LAT-08` |
| DAY (robot Talka AI) | `BOT-TALKA-DEF-LATIN-02` |

Người thật chỉ gửi ảnh MẶT (`anh/mat/<mã>.jpg`, cắt bằng `cong-cu/cat_mat.py`; đổi mã trong `MA` thì chạy lại); trang phục theo vai.
Robot gửi ảnh kho toàn thân (giữ trang phục trong ảnh).
Điện thoại của CHI (cảnh 26, 28, 30) theo kỹ năng chung `SAMPLE/_chung/man_hinh_dt.py` app 003: góc R cận vừa, khung đầu riêng (cảnh 26, `Ảnh bố cục: 25`),
màn hình logo robot + chữ "Talka AI"; cảnh 28, 30 dùng lại khung đầu cảnh 26.

Sửa 01/12/2026 theo góp ý xem thử:
- Cảnh 6 nối khung cuối cảnh 5. Cảnh 7: mẹ bế con ngồi giữa các ứng viên, họ liếc nhìn. Cảnh 8: cười khinh bỉ từ đầu cảnh, giữ 3 s.
- Cảnh 10-12: mẹ bế con, ngồi yên không gật đầu. Cảnh 13, 16: có bàn gỗ giữa hai người.
- Cảnh 18-22 chung một khung (góc N, có xe đẩy em bé): 18 vẽ khung, 19-21 chép khung của 18, 22 nối khung cuối.
- Cảnh 30: điện thoại giữ yên. Cảnh 39: đổi lời sang "không cần tốn nhiều tiền" (bỏ câu "gratis").

Trạng thái (01/12/2026): `kiem-tra --tai-anh` 0 lỗi; bản trước góp ý đã gen tới cảnh 46/47; bản sửa CHƯA gen kiểm chứng (Muse chặn vùng khi không VPN).

## Chạy trên máy khác
Gọi dự án bằng mã `bbq-phong-van-gia-su-ai` (biến thể `bbq-goc-lucia`; tên đặt trong Studio: "3011 BBQ nói xấu vợ"). Dự án Studio nằm trong `userdata/` nên không đi theo git: mở Studio rồi nhập:

    runtime\python.exe SAMPLE\_chung\video-moi.py nhap SAMPLE\bbq-phong-van-gia-su-ai\KICH-BAN-BBQ-PHONG-VAN.txt SAMPLE\bbq-phong-van-gia-su-ai\BIEN-THE-BBQ-PHONG-VAN.json --ten-loai "BBQ phỏng vấn gia sư AI" --ten-du-an "3011 BBQ nói xấu vợ"

Lệnh `nhap` luôn tạo dự án MỚI. Máy đã có dự án cũ muốn dùng lại thì cập nhật kịch bản của loại dự án và biến thể thay vì nhập lại.
Clip đã gen không đi theo; các chỗ chỉnh tay trên lượt gen cũ (cắt cảnh 8, thay clip nghe cảnh 37, 45) không áp dụng cho lượt gen mới, cần soát lại.

Rủi ro: HOC/JEFA/CHI cùng giới chung khung (Muse dễ nhép nhầm); em bé dễ đổi hình giữa các góc; nhân vật quay lưng ở góc H.
Chưa làm: phần kết quả (phỏng vấn lại, BBQ lần 2) đã bàn riêng, không nằm trong bản bám gốc.
