# 30 biến thể mở đầu (BBQ nói xấu vợ)

Sinh lại: `.venv\Scripts\python.exe SAMPLE\bbq-phong-van-gia-su-ai\cong-cu\tao_30.py` (không sửa tay các file ở đây).

| Dự án Studio | Kịch bản | Biến thể | Hậu kỳ |
|---|---|---|---|
| 0112_Spanish Nói xấu vợ_003 | KICH-BAN-30-ES.txt | BIEN-THE-30-ES.json | bbq-mo-dau-gia-su-ai |
| 0112_English Nói xấu vợ_003 | KICH-BAN-30-EN.txt | BIEN-THE-30-EN.json | bbq-mo-dau-gia-su-ai |
| 0112_Hindi Nói xấu vợ_003 | KICH-BAN-30-HI.txt | BIEN-THE-30-HI.json | bbq-mo-dau-gia-su-ai-hindi |

- Số 01-10 trong tên biến thể = bối cảnh: rửa xe, sửa ô tô, bóng đá TV, làm cỏ, bóng rổ, hồ phao, xe bán tải, sơn nhà, chơi game, bi-a.
- Mỗi biến thể 57 cảnh (phần 1, 2 và phần 3 kết quả; từ 01/12). Phần cuối: bối cảnh số lẻ ở phòng khách, số chẵn ở bếp. Phân vai: `../PHAN-VAI-30.md`; lời thoại: `../LOI-THOAI-3-NGON-NGU.md`.
- Tên biến thể: `<Spanish|English|Hindi>_Nói xấu vợ_003_NN` (đổi 02/12/2026). Loại dự án trong Studio: "Nói xấu vợ 003 - <Spanish|English|Hindi>".
- Trạng thái 02/12/2026: đã nạp Studio (máy này, tên mới), đang gen (2 luồng). Thương hiệu Talka AI (bộ `SAMPLE/san-khau-chia-doi-gia-su-ai/thuong-hieu/ni003`): logo cố định góc trên trái + chữ "Talka AI", logo xoay, outro; KHÔNG gắn video giới thiệu (người dùng chốt 02/12).
- Dự án trong Studio nằm ở `userdata/`; sinh lại file không tự cập nhật Studio.

Sửa 02/12/2026 theo góp ý xem 3 biến thể đầu (sửa trong `cong-cu/tao_30.py` + `du_lieu_mo_dau.py`, bản gốc không đổi):
- Cảnh 1: mẹ đứng cách hai người đàn ông 5-8 m (`MD_CHO_ME` / `MD_XA` theo việc), góc điện ảnh chéo sau vai mẹ, mặt bình thường (chưa nghe thấy gì).
- Cảnh 5-6: không còn ở bếp; cận mẹ ngay tại chỗ đứng cảnh 1 (`Ảnh bố cục: 1`), khóc suốt cả hai cảnh (vừa phải), cảnh 6 bỏ đi khỏi chỗ đứng (`MD_DI`).
- Phòng phỏng vấn (cảnh 10-16, phần 3 cảnh 2-6): phòng họp công ty chuyên nghiệp (`NEN_PV` trong `tao_30.py`), bàn gỗ óc chó; luật ngồi cố định (mẹ bên TRÁI, người phỏng vấn bên PHẢI) và em bé luôn trong tay mẹ ở mọi góc; cảnh 14 thêm `Ảnh bố cục: 10`.
- Đã xoá để gen lại cảnh 1, 5, 6, 10-16 của Spanish 01-03 (các cảnh khác giữ).
