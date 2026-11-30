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

Trạng thái (30/11/2026): `kiem-tra` 0 lỗi; CHƯA gen thử; `refs` rỗng (chờ ảnh AI của người dùng).
Trước khi gen: thêm ảnh tham chiếu HOC, CHONG, BAN, JEFA, CHI, DAY vào `REFS`, chạy lại tao_bien_the.py.
Rủi ro: HOC/JEFA/CHI cùng giới chung khung (Muse dễ nhép nhầm); em bé dễ đổi hình giữa các góc; nhân vật quay lưng ở góc H.
Chưa làm: phần kết quả (phỏng vấn lại, BBQ lần 2) đã bàn riêng, không nằm trong bản bám gốc.
