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

## Gọi dự án "Nói xấu vợ" (đủ 2 phần, 57 cảnh): MỘT lệnh
    .venv\Scripts\python.exe SAMPLE\bbq-phong-van-gia-su-ai\cong-cu\goi_noi_xau_vo.py          (thêm --uu-tien: lên đầu hàng chờ; --khong-chay: chỉ chuẩn bị)
Lệnh tự: sinh lại kịch bản + biến thể, chạy `cong-cu/kiem_loi_gop_y.py` (21 mục lỗi đã góp ý, hỏng thì dừng), tìm Studio đang mở, tạo (hoặc cập nhật) dự án
"Nói xấu vợ" với loại "Nói xấu vợ (đủ 2 phần)", tái dùng clip của hai dự án cũ nếu còn (cảnh đổi lời được xoá để gen lại), rồi chạy ra video đủ 2 phần.
Máy khác (không có clip cũ): cùng lệnh đó tạo dự án và gen từ đầu. Số cảnh: video chính 1-47, phần cuối 48-57 (đề cương `DE-CUONG-PHAN-3.md`).
Cảnh 8 nối khung cuối cảnh 7 và cảnh 19 vợ quay đầu về phía chồng (02/12/2026, người dùng góp ý). Dự án cũ "3011 BBQ nói xấu vợ" (47 cảnh) và "phần cuối" giữ nguyên, không dùng nữa.

## Chạy trên máy khác (cách thủ công cũ)
Gọi dự án bằng mã `bbq-phong-van-gia-su-ai` (biến thể `bbq-goc-lucia`; tên đặt trong Studio: "3011 BBQ nói xấu vợ"). Dự án Studio nằm trong `userdata/` nên không đi theo git: mở Studio rồi nhập:

    runtime\python.exe SAMPLE\_chung\video-moi.py nhap SAMPLE\bbq-phong-van-gia-su-ai\KICH-BAN-BBQ-PHONG-VAN.txt SAMPLE\bbq-phong-van-gia-su-ai\BIEN-THE-BBQ-PHONG-VAN.json --ten-loai "BBQ phỏng vấn gia sư AI" --ten-du-an "3011 BBQ nói xấu vợ"

Lệnh `nhap` luôn tạo dự án MỚI. Máy đã có dự án cũ muốn dùng lại thì cập nhật kịch bản của loại dự án và biến thể thay vì nhập lại.
Clip đã gen không đi theo; các chỗ chỉnh tay trên lượt gen cũ (cắt cảnh 8, thay clip nghe cảnh 37, 45) không áp dụng cho lượt gen mới, cần soát lại.

Phần 3 (thêm 01/12, theo `DE-CUONG-PHAN-3.md`): 10 cảnh 48-57, phỏng vấn lại -> được nhận -> ở nhà người chồng nhận mình sai -> lời mời Talka AI.
Giám đốc `GD` = `NAM-30-45-AUMY-08`. Góc mới V, W, X, Y (phỏng vấn) và S, T, U (trong nhà, `NEN_CUOI`). Video đủ: 57 cảnh.
Gen riêng phần cuối không đụng cảnh khác: `cong-cu/phan3_rieng.py tao` -> nhập `phan3/*` thành dự án riêng -> `khung` (ảnh bố cục phòng chờ từ cảnh 9 video chính)
-> gen -> `ghep` (chép clip sang cảnh 48-57 của video chính) -> nạp kịch bản + biến thể đủ 57 lượt vào dự án chính.
Lưu ý khi ghép: lời cảnh 14, 19, 20 đã đổi sang "ba tuần"; clip cảnh 14 cũ vẫn nói "một tuần", phải gen lại cảnh 14 (và 15 nối khung).

Kiểm tra tự động clip nghe (01/12/2026): `app/production/types/_chung/bbq_kiem_nghe.py`, gen.py của `bbq-phong-van-gia-su-ai`, `bbq-mo-dau-gia-su-ai`, `bbq-mo-dau-gia-su-ai-hindi` bật.
Clip nghe của người thật nền dời quá 3 px, phóng quá 3% hoặc miệng quá 0,0062 thì gen lại thêm tối đa 2 lần, vẫn xấu thì dùng clip nghe đạt của chính nhân vật. Đã thử trên clip cảnh 37 (13,6 px) và 45 (0,0066-0,0079).
Bộ 30 biến thể (`bien-the-30/`) từ 01/12 có đủ phần 3, mỗi biến thể 57 cảnh: giám đốc theo `GIAM_DOC` trong `tao_30.py`, phần cuối ở phòng khách (bối cảnh số lẻ) hoặc bếp (số chẵn).

Rủi ro: HOC/JEFA/CHI cùng giới chung khung (Muse dễ nhép nhầm); em bé dễ đổi hình giữa các góc; nhân vật quay lưng ở góc H.
Bản bám gốc là phần 1-2; phần 3 (kết quả) là phần thêm mới 01/12, bộ 30 biến thể (`bien-the-30/`) chưa gồm phần 3.
