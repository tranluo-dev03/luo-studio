# Các nhóm biến thể của dự án BBQ nói xấu vợ (ghi 02/12/2026)

Trạng thái: các nhóm 2 và 3 mới chỉ nạp vào Studio, **chưa gen**. Nhóm 1 là video gốc, do phiên khác chạy.

## Nhóm 1. Video gốc (1 biến thể)

- File: `BIEN-THE-BBQ-PHONG-VAN.json`, một biến thể `bbq-goc-lucia`; kịch bản `KICH-BAN-BBQ-PHONG-VAN.txt`.
- Dự án Studio: "BBQ phong vấn gia sư AI - Talka" và "3011 BBQ nói xấu vợ - phần cuối cảnh 48-57" (phiên khác đang gen/sửa).
- Dòng 14, 19, 20 trong file biến thể đã đổi "3 tuần" (tres semanas); dự án 3011 trong Studio **chưa cập nhật** theo.

## Nhóm 2. Bộ 30 biến thể mở đầu (đổi bối cảnh + nhân vật, giữ lời thoại và cốt truyện)

Đổi: hoạt động và khung cảnh mở đầu (10 hoạt động × 3 biến thể: giờ trong ngày, ánh sáng, địa điểm, màu xe/nhà/áo),
nhân vật (lấy từ kho), ngôn ngữ. Giữ: lời thoại (chỉ dịch), cốt truyện, 3 tuần, phần 3 kết quả (57 cảnh mỗi biến thể).

10 hoạt động (số 01-10 trong tên biến thể; mỗi hoạt động có 3 biến thể A/B/C, mỗi biến thể thuộc một nhóm ngôn ngữ khác nhau):

| Số | Hoạt động | A | B | C |
|---|---|---|---|---|
| 01 | Rửa xe | chiều, xe sedan đỏ | tối, SUV đen | sáng sau mưa, xe bán tải xanh |
| 02 | Sửa ô tô | ngày, xe cổ đỏ | chiều, xe sedan xanh kê kích | tối mưa, bán tải trắng |
| 03 | Bóng đá trên TV | ngày, phòng khách hiện đại | tối, nhà nông trại có lò sưởi | chiều, căn loft gạch trần |
| 04 | Làm cỏ sân vườn | sáng sớm, hàng rào trắng | trưa nắng, sân sỏi xương rồng | chiều thu, lá rụng |
| 05 | Bóng rổ | chiều tím cam, sân sau | tối, đèn pha ở lối xe | ngày, sân khu phố xanh |
| 06 | Hồ phao | chiều, hồ tròn đỏ trên sàn gỗ | tối, hồ khung kim loại phát sáng | sáng, hồ chữ nhật xanh, phao vịt |
| 07 | Xe bán tải | sáng, trang trại chuồng đỏ | tối, đèn dây ở thùng xe | ngày âm u, đường đất bên rừng thông |
| 08 | Sơn nhà | chiều, phòng khách trống sơn xanh sage | ngày nắng, sơn ngoài nhà vàng | tối, sơn tường đỏ gạch |
| 09 | Chơi game | tối, đèn LED xanh | ngày, phòng gia đình | chiều, phòng áp mái |
| 10 | Bi-a | tối, bàn nỉ xanh, đèn neon đỏ | ngày, bàn nỉ đỏ | chiều, hiên ngoài trời |

Ba nhóm ngôn ngữ (mỗi nhóm 10 video, không video nào là biến thể của video khác trong cùng nhóm):

| Dự án Studio | Ngôn ngữ | Mẹ (Lucia) | Chồng / bạn chồng | Người đưa app | Người phỏng vấn | Loại hậu kỳ |
|---|---|---|---|---|---|---|
| `0112_Spanish Nói xấu vợ_003` | Tây Ban Nha (gốc) | Latin | da trắng (Âu Mỹ) | Latin | da trắng | `bbq-mo-dau-gia-su-ai` |
| `0112_English Nói xấu vợ_003` | Tiếng Anh (dịch; vẫn học tiếng Anh) | Âu Mỹ | da trắng | Âu Mỹ | Âu Mỹ | `bbq-mo-dau-gia-su-ai` |
| `0112_Hindi Nói xấu vợ_003` | Hindi (dịch; "from India") | Ấn Độ | da trắng | Ấn Độ | Ấn Độ | `bbq-mo-dau-gia-su-ai-hindi` |

Tên biến thể: `<Spanish|English|Hindi>_Nói xấu vợ_003_NN` (NN = 01-10, đổi 02/12/2026). Bảng mã nhân vật từng biến thể: `PHAN-VAI-30.md`.
Lời thoại ba ngôn ngữ: `LOI-THOAI-3-NGON-NGU.md`. Chồng và bạn chồng đều phải trông thành đạt, sạch sẽ kể cả khi mặc đồ lao động.

Mỗi biến thể có 7 ảnh tham chiếu: 5 mặt cắt từ kho, robot Talka AI, màn hình điện thoại Talka AI.
Chưa chọn Thương hiệu (outro Talka AI). Chưa phân vai đạo diễn (GD) của phần 3 cho 30 biến thể.

Sinh lại: `cong-cu/tao_30.py` (đầu ra ở `bien-the-30/`); sinh lại không tự cập nhật Studio.

## Nhóm 3. Biến thể phần cuối (phần 3, cảnh 48-57)

- Dự án Studio "3011 BBQ nói xấu vợ - phần cuối cảnh 48-57"; đề cương `DE-CUONG-PHAN-3.md` (đã duyệt), thư mục `phan3/`.
- Bộ 30 đã gồm phần 3 (bối cảnh số lẻ ở phòng khách, số chẵn ở bếp).
