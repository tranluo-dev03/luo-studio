# Đề cương phần 3: kết quả (ĐÃ DUYỆT 01/12; bản gen ĐÃ DUYỆT 02/12)

Đề cương mới viết ngày 01/12/2026, không phải nội dung buổi trao đổi cũ. Đã đưa vào kịch bản và biến thể ngày 01/12 (giám đốc: `NAM-30-45-AUMY-08`, Claude chọn). Gen riêng bằng `cong-cu/phan3_rieng.py`; chưa gen.

Vị trí: sau phần 2 (video call), trước video outro. Cảnh thường, 10 cảnh (48-57), khoảng 30 giây.

## Mạch
Hỏng phỏng vấn vì một câu tiếng Anh → luyện với Talka AI → **trả lời đúng câu đó** → được nhận → **ở nhà, người chồng từng chê phải nhận mình sai**.

## Bảng cảnh

| Cảnh | Góc, bối cảnh | Hành động | Ai nói: lời (nghĩa) |
|---|---|---|---|
| 48 | E, phòng chờ | Mẹ vest bế con, nhìn điện thoại (màn hình không quay ra máy), hít sâu, mỉm cười | không lời |
| 49 | J, qua vai mẹ | Giám đốc ngồi sau bàn, hỏi lại đúng câu cũ | Giám đốc: "So, tell me. What's your greatest strength?" (Hãy cho tôi biết, điểm mạnh lớn nhất của bạn là gì?) |
| 50 | I, mẹ bế con, bàn ở giữa | Mẹ nhìn thẳng, trả lời chắc chắn | Mẹ: "My greatest strength is that I never give up." (Điểm mạnh lớn nhất của tôi là không bao giờ bỏ cuộc.) |
| 51 | I | Mẹ nói tiếp, khẽ chỉnh con trong tay | Mẹ: "And I learn fast, even with a baby." (Và tôi học nhanh, kể cả khi chăm con.) |
| 52 | J | Giám đốc mỉm cười, đặt bút xuống | Giám đốc: "Excellent. Welcome to the team." (Tuyệt vời. Chào mừng bạn vào đội.) |
| 53 | I, cận | Mắt ngấn nước vì vui, hôn đầu con | không lời |
| 54 | S, trong nhà | Chồng và bạn chồng ngồi ghế nói chuyện, mỗi người một cốc; bạn nghiêng người hỏi | Bạn: "Oye, ¿no decías que ella no hablaba inglés?" (Này, chẳng phải ông bảo cô ấy không nói được tiếng Anh à?) |
| 55 | T, cùng phòng, nhìn về phía cửa phòng | Mẹ đồ công sở, bế con, vừa nghe điện thoại vừa đi vào; hai người đàn ông vẫn ngồi ở tiền cảnh | Mẹ: "Yes, Monday at nine. See you there." (Vâng, 9 giờ thứ Hai. Hẹn gặp anh ở đó.) |
| 56 | S | Chồng vẫn ngồi, đặt cốc xuống, nhìn theo vợ, ngượng ngùng nói nhỏ; bạn quay sang nhìn chồng | Chồng: "Me equivoqué contigo." (Anh đã sai về em.) |
| 57 | U, cận mẹ trong cùng phòng | Mẹ quay sang ống kính, cười | Mẹ: "Yo empecé a practicar con Talka AI. ¿Y tú?" (Tôi bắt đầu luyện với Talka AI. Còn bạn?) |

## Phần cuối quay trong nhà (người dùng chốt 01/12, áp dụng cả 30 video)
- Cảnh 54-57 diễn ra trong bếp hoặc phòng khách, bất kể bối cảnh mở đầu của video. Không còn BBQ lần 2.
- Chồng và bạn chồng **ngồi ghế** nói chuyện với nhau.
- Chia phòng (đề xuất của Claude): bối cảnh số lẻ (1, 3, 5, 7, 9) dùng **phòng khách**; số chẵn (2, 4, 6, 8, 10) dùng **bếp**. Mỗi nhóm được 5 và 5.

## Cần chốt
1. **Giám đốc**: cảnh 15 đã hẹn "director general" hỏi câu đó, nên đề cương dùng nhân vật MỚI (chọn mã trong kho). Muốn đỡ tốn thì để người phỏng vấn cũ, và sửa lời cảnh 15.
2. ~~Mốc thời gian vênh trong bản gốc~~: **đã chốt 01/12 là ba tuần** (cảnh 14, 19, 20, 24).
3. **Câu kêu gọi cảnh 57**: không hứa "được nhận việc" hay "miễn phí".

## Khi làm thật
- Thêm `===== PHAN 3 =====` (cảnh thường) trong `cong-cu/tao_kich_ban.py`, thêm 10 lượt `"phan": 3` trong `cong-cu/tao_bien_the.py`; kiểm tra phụ đề của hậu kỳ cho phần mới.
- Cảnh 48-53 dùng lại góc E, I, J (phải vẽ khung đầu mới trong phần 3, bối cảnh có thể lệch nhẹ so với phần 1). Cảnh 54-57 là góc mới S, T, U trong nhà; cảnh 56 chép khung đầu của cảnh 54 để hai người ngồi đúng chỗ.
- Lời trong bảng mới có tiếng Tây Ban Nha và tiếng Anh; nhóm Âu Mỹ và nhóm Hindi cần bản lời riêng (xem `LOI-THOAI-3-NGON-NGU.md`).
- Chi phí mỗi video: thêm 10 clip và khoảng 8 ảnh khung đầu. Làm cho 30 video thì nhân 30.
