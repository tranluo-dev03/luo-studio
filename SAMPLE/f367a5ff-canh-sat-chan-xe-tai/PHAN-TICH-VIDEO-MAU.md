# Phân tích video mẫu `f367a5ff-Xe-tai_-mau.mp4`

Công cụ: `video-moi.py danh-gia`. Lưu ý: video dài 24,1 s làm `phan-tich-video.py` lỗi ở ảnh ghép cuối 0,1 s, nên phân tích chạy trên bản cắt 23,95 s (chưa sửa mã dùng chung; ghi ở README).

## Tổng quan
- 24,0 s, 1440x2560 (9:16), 15 câu, **12 cảnh cắt cứng**, tốc độ nói trung vị 5,0 từ/giây (tối đa 7,4), khoảng lặng giữa lượt ~0,57 s.
- Máy: đứng yên / cầm tay rung nhẹ (không có cú lia thật). Ban đêm, bãi đỗ xe tải, đèn cam; cảnh sát nam, tài xế nam Latin (mũ lưỡi trai ngược, áo henley đỏ rượu, râu muối tiêu).
- Giọng: cảnh sát ~165 Hz (157–179); tài xế ~136 Hz (124–148). Hai người CÙNG GIỚI trong video gốc.
- Ngôn ngữ: tiếng Anh (phụ đề trắng ô đen giữa khung). "LangLearn" trong video gốc → Talka AI trong kịch bản mới.

## Cấu trúc hook / tình huống (theo người dùng chỉ định)
Người dùng gửi nhiều mô tả; chỉ khối "A. Hook … F. CTA" khớp video (cảnh sát chặn xe tải, "Are you loaded or empty?"). Mô tả sân bay/quét kim loại, phụ bếp rửa chén và "format chung chia đôi màn hình" là của video khác nên không dùng (ghi lệch ở README).

| Phần | Giây video | Lượt | Nội dung |
|---|---|---|---|
| A. Hook | 0–3 | 1–2 | "Are you loaded or empty?" / "I'm loaded, sir." |
| B. Hỏi dồn | 3–14 | 3–9 | Last inspection → Company located → License and registration (+ giấy tờ trao tay) |
| C. Twist | 14–19 | 10–12 | "Wow, you're not from the United States. Your English is really good." / "Thank you." |
| D. Reveal | 19–24 | 13–15 | "Honestly, I just practiced 10 minutes a day with LangLearn (→ Talka AI). Real conversations exactly like this one. Here, let me show you." + giơ điện thoại |
| E. Demo app, F. CTA | 27–68 | — | KHÔNG có trong video mẫu (24 s). Không gen |

Hook của kịch bản = lượt 1–2; tình huống = lượt 3–15.

## Bảng hành động (đã xem tong-quan_1.jpg theo từng giây)
| Lượt | Ai nói | Từ/giây | Người nói | Người nghe | Vật dụng | Camera / khung cuối |
|---|---|---|---|---|---|---|
| 1 | Cảnh sát | 3,5 | rọi đèn pin vào cabin, ngẩng hỏi | tài xế nhìn xuống, tay trên bậu | đèn pin sáng trong tay cảnh sát | góc rộng cảnh sát trái / cabin phải-trên, rồi cận cảnh sát ngẩng |
| 2 | Tài xế | 6,0 | trả lời, tay tì bậu cửa sổ | cảnh sát ngoài khung | — | cận tài xế qua cửa sổ |
| 3 | Cảnh sát | 5,4 | hỏi, ngẩng nhìn lên | — | đèn pin | cận cảnh sát |
| 4 | Tài xế | 5,0 | đáp "sir" | — | — | cận tài xế |
| 5 | Cảnh sát | 4,4 | hỏi, nheo mắt vì đèn | — | đèn pin | cận cảnh sát |
| 6 | Tài xế | 2,8 | "Dallas, Texas." | — | — | cận tài xế |
| 7 | Cảnh sát | 5,9 | yêu cầu giấy tờ, tay chìa ra | tài xế lục giấy | đèn pin | góc rộng |
| 8 | Tài xế | 7,4 | đưa giấy tờ xuống tay cảnh sát | cảnh sát nhận | thẻ + giấy trao tay | cận tài xế, tay cảnh sát ở mép dưới |
| 9–11 | Cảnh sát | 2,9–5,3 | nhìn giấy "Okay", ngẩng lên "Wow…", khen | tài xế nhìn xuống | giấy + đèn pin trong tay | góc từ trong cabin (qua vai tài xế) |
| 12–13 | Tài xế | 3,6–4,4 | cảm ơn, khoe luyện 10 phút/ngày | cảnh sát (vai) | — | cận tài xế, vai cảnh sát ở mép phải |
| 14–15 | Tài xế (lời) | 3,0–6,3 | nói khi hình là cận cảnh sát; tay tài xế đưa điện thoại có app robot vào khung | cảnh sát nhướn mày, nhìn điện thoại | điện thoại sáng, giấy trong tay cảnh sát | cận cảnh sát, điện thoại vào từ mép dưới-phải |

Khoảnh khắc chuyển động mạnh (`chuyen-dong_01…12`): hầu hết trùng cảnh cắt; 10,9–12,3 s (đưa giấy tờ) và 22,9–23,9 s (điện thoại vào khung) là hành động thật, đã đưa vào cảnh 8 và 11.

## Video gốc → kịch bản
| Video gốc | Kịch bản | Ghi chú |
|---|---|---|
| 12 cảnh cắt, ≥4 góc máy (rộng ngoài, cận từng người, góc trong cabin) | MỘT góc máy đứng yên, hai người chung khung | đơn giản hoá mục 2.2; đã chạy được ở `xe-tai-canh-sat-gia-su-ai` p1 và `2e3fa1bf-canh-sat-xe-tai` |
| 15 lượt | 11 cảnh: gộp lượt 9+10+11, 12+13, 14+15; mỗi cảnh 1 người nói ≤ 20 từ | |
| Hai nam | Cặp KHÁC GIỚI: tài xế nam Latin + cảnh sát NỮ | cùng giới thì Muse gán giọng lẫn (sổ tay 3.2) |
| LangLearn | Talka AI | theo yêu cầu |
| Màn hình điện thoại hiện app robot | robot trắng không chữ, ánh xanh | Muse không vẽ chữ; logo/end card do Thương hiệu |
| Đèn pin, giấy tờ, điện thoại | token `DAO_DEN` (cả video), `DAO_GIAY` (cảnh 8–9), `DAO_DT` (cảnh 11) | hành động xảy ra trong lúc nói |
| Cảnh 14–15 hình là cận cảnh sát | gộp vào cảnh tài xế nói + giơ điện thoại | một người nói mỗi cảnh |
| Phụ đề trắng ô đen giữa khung | `post.py` + `config.json` (trắng ô đen, y 1320) | |
| Demo app (E) + CTA (F) | không có trong video mẫu; Thương hiệu của dự án | |
