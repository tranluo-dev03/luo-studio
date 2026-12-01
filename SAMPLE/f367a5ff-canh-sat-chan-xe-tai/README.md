# Thể loại `f367a5ff-canh-sat-chan-xe-tai`: cảnh sát chặn xe tải ban đêm, tài xế khoe tiếng Anh nhờ Talka AI (người thật)

Video mẫu 24 s (`userdata/studio/claude/_uploads/f367a5ff-Xe-tai_-mau.mp4`), phân tích: [PHAN-TICH-VIDEO-MAU.md](PHAN-TICH-VIDEO-MAU.md). Cấu trúc hook / tình huống: [CAU-TRUC.json](CAU-TRUC.json).
Khuôn: cảnh thường, 2 nhân vật chung khung, MỘT góc máy đứng yên, 11 cảnh (giống `2e3fa1bf-canh-sat-xe-tai`, thêm đạo cụ đèn pin / giấy tờ / điện thoại).
Code riêng: `app/production/types/f367a5ff-canh-sat-chan-xe-tai/` (`post.py`, `config.json`: phụ đề trắng ô đen y 1320).

| Kịch bản | File | Nội dung |
|---|---|---|
| A (goc) | `KICH-BAN-F367A5FF-CANH-SAT-CHAN-XE-TAI.txt` + `BIEN-THE-F367A5FF-CANH-SAT-CHAN-XE-TAI.json` | giữ hook + tình huống như video gốc |
| B (hook) | `KICH-BAN-...-HOOK.txt` + `BIEN-THE-...-HOOK.json` | tình huống giữ nguyên, hook (cảnh 1–2) mới: "Evening, sir. What are you hauling?" / "Just fresh oranges, sir."; token `HOOK_CS`, `HOOK_TV` |

Sinh bằng `cong-cu/tao_kich_ban.py` và `cong-cu/tao_bien_the.py`.

## Cảnh
| Cảnh | Lượt video | Ai nói | Nội dung / hành động |
|---|---|---|---|
| 1–2 (HOOK) | 1–2 | CS, TX | rọi đèn pin hỏi "loaded or empty", tài xế đáp |
| 3–6 | 3–6 | CS/TX xen kẽ | kiểm tra gần nhất, công ty ở đâu |
| 7 | 7 | CS | xin giấy tờ, chìa tay trái |
| 8 | 8 | TX | đưa giấy tờ xuống tay cảnh sát (`DAO_GIAY`); giữ 2,8 s sau lời: cảnh sát nhận và xem giấy |
| 9 | 9–11 | CS | "Okay. Wow, you're not from the United States. Your English is really good." |
| 10 | 12–13 | TX | cảm ơn, luyện 10 phút/ngày với Talka AI |
| 11 | 14–15 | TX | "Real conversations … Here, let me show you." giơ điện thoại (`DAO_DT`) |

## Quyết định (chạy ngầm, không hỏi người dùng)
- Khuôn an toàn: một góc máy, hai người chung khung (video gốc 12 cảnh cắt, ≥4 góc: đơn giản hoá, tránh trôi mặt).
- **Cặp khác giới**: video gốc hai nam; kịch bản dùng tài xế nam Latin (`NAM-30-45-LAT-01`) + cảnh sát nữ (`NU-30-45-AUMY-01`) vì cùng giới, cùng khung làm Muse nhép lẫn. Biến thể sau đổi nhân vật vẫn giữ khác giới.
- Tên app: LangLearn → **Talka AI**.
- Người dùng gửi nhiều mô tả lẫn nhau (sân bay/quét kim loại, phụ bếp rửa chén, "format chung"): chỉ khối "A. Hook … F. CTA" khớp video; các mô tả còn lại không dùng.
- Lệch so với mô tả: video mẫu chỉ dài 24 s (đến "Here, let me show you"), KHÔNG có phần demo app (E, 27–68 s) và CTA (F): không gen, ghi `quang_cao` ở CAU-TRUC.json; end card do Thương hiệu.
- Người dùng nói "I have 25" là lỗi cố định, nhưng lỗi này thuộc phần demo app (không có trong video mẫu) → mọi lượt `fx: none`.
- Ảnh refs lấy từ KHO (`refs` là mã), không gen Muse, không cắt từ video mẫu.
- Hook B đổi cả lời lẫn cách diễn (cảnh sát hạ đèn pin, tài xế nhún vai cười) qua `HOOK_CS`, `HOOK_TV`; không có câu sửa ở sau nên chỉ đổi lượt 1–2.

## Còn khác video mẫu / rủi ro
- Một góc máy thay vì ≥4; góc trong cabin và các cận cảnh bị bỏ.
- Màn hình điện thoại chỉ là robot trắng không chữ (Muse không vẽ chữ); cảnh 11 là điểm dễ lỗi (điện thoại xuất hiện giữa clip).
- Người dùng cần chọn Thương hiệu (logo, Video giới thiệu, Outro) trong trang dự án.
- Lỗi công cụ: `phan-tich-video.py` hỏng với video có phần lẻ cuối < 0,5 s (24,1 s); ghi nhật ký, chưa sửa vì là mã dùng chung.

## Sửa sau góp ý xem thử (23/11/2026)
Cảnh 7 (bỏ mốc hành động theo chữ "license", chống đọc thừa), cảnh 9 (thêm đoạn mở đầu im lặng 1 s cảnh sát xem giấy), cảnh 10 (nói liền mạch từ khung đầu, chỉ mỉm cười không cười thành tiếng), cảnh 11 (cảnh sát luôn nhìn mặt tài xế). Sửa trong `cong-cu/tao_kich_ban.py`, đã cập nhật loại dự án trong Studio.

## Sửa sau soát video final (29/11/2026, bản gen 23/11)
| Lỗi thấy trong final | Sửa |
|---|---|
| Đầu cảnh 9 chèn 1 s cảnh khác (cảnh sát nam, tài xế khác, xe khác), phụ đề cảnh 8 đè lên | Bỏ "Mở đầu video"; cảnh 8 "Giữ sau lời: 2.8". Engine: đoạn mở đầu của cảnh nối khung nay lấy khung cuối cảnh trước |
| Cảnh 8 bị cắt khi giấy chưa trao xong | Như trên |
| Im lặng đầu cảnh 0,9-1,3 s; cảnh 7 có tiếng "heh" trước "Give" | Khối `[CAT LOI]: vad` (engine dò đầu lời theo giọng người). Cắt thử clip cũ: 36,2 → 32,8 s, không mất chữ |
| Tài xế gọi cảnh sát NỮ là "sir" (3 lượt, hook B thêm 1) | "ma'am" |
| Đèn pin đổi tay ở cảnh 7; giấy biến mất cảnh 10-11 | Khoá tay cầm đèn pin, giấy ở tay còn lại tới hết video |
| Chữ "FREIGHTLINER" trên cửa xe từ cảnh 2; chữ "POLICE" trên phù hiệu | SET LOCK + Prompt ảnh: thân xe trơn; phù hiệu vai trơn |
| Tài xế quay mặt vào ống kính (cảnh 6, 10) | Mặt chếch 3/4 sang phải, kể cả khi cười |
| Tay tài xế dài bất thường khi đưa giấy / điện thoại | Khuỷu tay gập, điện thoại sát khung cửa, cảnh sát giơ tay cao |
| Ngắt quãng "Okay ... Wow", "Here ... let me" | Ghi nói liền một hơi |

Chưa gen lại để kiểm chứng phần sửa prompt. Cần khởi động lại LUO Studio (khi hàng đợi rảnh) để phần sửa engine có hiệu lực.
Chưa sửa: màu / độ nét trôi dần qua 11 cảnh nối khung; tiếng nền lúc to lúc nhỏ giữa các clip; kiểm tra tự động "nhìn ống kính" không dùng được ở bố cục này (mặt nhỏ, tối).

## Luồng riêng (29/11/2026)
Gen / sửa dự án này bằng `cong-cu/luong_rieng.py goc|hook [--lan N --lai 8,9]` (luồng thứ 7, ngoài hàng đợi Studio, chỉ cho dự án này). Kết quả: `userdata/studio/runs/<dự án>/<biến thể>-sua<N>/final.mp4`.

Bản goc đã duyệt kỹ thuật mới nhất: `...-8943/bien-the-01-goc-sua2/final.mp4` (29/11, 34,7 s). Còn lại: phù hiệu vai cảnh 1-6 khác cảnh 7-11 (muốn đồng nhất phải gen lại cả 11 cảnh); đèn xanh đỏ phía xa nhấp nháy. Hậu kỳ dùng Whisper small.en.

29/11 17:40: sua2 đã được chép vào `runs/...-8943/bien-the-01-goc` (Studio hiện bản này); bản gen 23/11 giữ ở `bien-the-01-goc-ban-23-11`. Số liệu thời lượng / tài khoản trong hàng đợi Studio vẫn là của lượt 23/11.

## 30/11/2026
- **Video cũ (23/11) đã sửa từ chính clip cũ**, không gen: `cong-cu/sua_ban_cu.py` → `runs/...-8943/bien-the-01-goc-ban-cu-da-sua`, đã chép vào `bien-the-01-goc` (Studio hiện bản này). Sửa được: cảnh lạ chèn, trao giấy bị cắt, im lặng đầu cảnh, ngắt giữa câu, phụ đề. Còn nguyên (nằm trong hình/tiếng cũ): "sir" (3 lượt), đèn pin đổi tay, chữ FREIGHTLINER, tài xế nhìn ống kính, tay dài, giấy mờ ở cảnh cuối.
- **Dự án theo app**: `cong-cu/tao_app.py` → `app/` (kịch bản chung + 30 biến thể mỗi app, 120 nhân vật kho không lặp). Studio: "Cảnh sát chặn xe tải 003 Talka AI" (`Canh-sat-chan-xe-tai-003-Talka-AI-76ae`), "... 005 Aiva AI" (`Canh-sat-chan-xe-tai-005-Aiva-AI-e5ee`); thể loại `app/production/types/f367a5ff-canh-sat-chan-xe-tai-app`. Đã vào hàng đợi (005 trước 003), chờ sau Video call Aiva sân khấu. Lời thoại tiếng Anh cho cả ba thị trường (tiền tố HINDI / Spanish / English chỉ là tên). Mã BOT English dùng như Spanish. Chưa gắn Thương hiệu.

## Dùng ở máy khác: bộ "Cảnh sát xe tải bối cảnh mới"
Người dùng gọi bộ này là **"xe tải bối cảnh mới"** (30 video 003 Talka AI + 30 video 005 Aiva AI). Sau khi Cập nhật, mở LUO Studio rồi chạy ở thư mục gốc:

```powershell
.venv\Scripts\python.exe SAMPLE\f367a5ff-canh-sat-chan-xe-tai\cong-cu\nhap_boi_canh.py
```

Tạo loại "Canh sat xe tai boi canh" và hai dự án "Canh sat xe tai boi canh moi 003 Talka AI" / "... 005 Aiva AI", không gen, không ghi đè dự án trùng tên. Thêm `003` hoặc `005` để chỉ nhập một app. Không cần dự án xe tải cũ: biến thể đã nằm sẵn trong `bien-the-boi-canh/`. Video đã gen và hàng đợi nằm ở máy cũ, không đi theo.

## Bản bối cảnh mới, 60 video (01/12/2026)
- Mỗi video thay 1-3 mục trong danh sách STT người dùng gửi; bảng pick nằm ở `cong-cu/tao_boi_canh.py` (`BANG`, theo số thứ tự biến thể, dùng chung 003 và 005). Giữ thoại, nhân vật, 11 cảnh; dự án app cũ không sửa.
- `tao_boi_canh.py anh` (ảnh ông già Noel + 2 ảnh nữ Noel) → `tao_boi_canh.py` → `bien-the-boi-canh/`, thể loại `f367a5ff-canh-sat-chan-xe-tai-boicanh`. Studio: loại `Canh-sat-xe-tai-boi-canh-db22`, dự án `Canh-sat-xe-tai-boi-canh-moi-003-Talka-AI-880a` và `...-005-Aiva-AI-1c03`.
- Cảnh sát: tất cả người Âu Mỹ da trắng (người dùng, 01/12), 11 ảnh kho trong `CS_TRANG`, lặp giữa các video.
- Tên biến thể = tên cũ + `_<STT>`; ông già Noel: `English_ONG-GIA-NOEL_<BOT>_01` (ghép part 2 theo mã tài xế thì hai video Noel cần part 2 riêng).
- Chạy: `cong-cu/nap_hang_doi.py bien-the-boi-canh/hang-doi.json` (tiến trình nền, tối đa 5 video ngoài BBQ cùng lúc; nhật ký `hang-doi.log`; tạo file `hang-doi.dung` để ngừng nạp). Đừng bấm chạy tất cả trong Studio: mất luồng chừa cho BBQ.

## Part 2 (video call) bản English, trong cabin xe tải đỗ (30/11/2026)
- Công cụ: `cong-cu/tao_call_cabin.py` (kịch bản + biến thể + thể loại `xe-tai-call-app`) → `... anh` (ảnh gốc người lái: khung cận cảnh 11 của part 1 + ảnh kho) → `... dat <dự án>` (chép `base_HOC.png` vào thư mục chạy TRƯỚC khi xếp hàng; thiếu thì gen.py báo lỗi). Ra: `phan-2-call/`.
- Studio: "Video call xe tai English 003 Talka AI" (`Video-call-xe-tai-English-003-Talka-AI-e709`), "... 005 Aiva AI" (`Video-call-xe-tai-English-005-Aiva-AI-c08a`), 10 biến thể mỗi dự án.
- Lời và BOT: đơn `FORM TÊN: English_...` trong `SAMPLE/speaker-tang-4-aiva/don-hang-aiva.txt` (13 lượt, đổi tên app). Người dùng chốt 30/11: bản English dùng BOT Âu Mỹ (003: nam TALKA-DEF-AUMY-02, nữ TALKA-AVA-AUMY-01; 005: nam AIVA-DEF-AUMY-01, nữ AIVA-DEF-AUMY-03).
- **Ghép với part 1: khớp theo MÃ TÀI XẾ** (`English_<mã>_...`), không theo cả tên: part 1 còn mang mã BOT Latin. Đừng để Studio tự khớp theo thứ tự.
- Part 1 English: cảnh sát đang là nhân vật India (quy tắc `CS_CHO` của `tao_app.py`); chưa đổi.
- 30/11 đã ghép 003: `X0181_Xe tải EN_003 (1..10)` trên Drive `3011\003`, bảng đối chiếu ở `D:\Final Luotool\Cảnh sát chặn xe tải 003 Talka AI - da ghep part 2\doi-chieu-ten.txt`.
- 30/11 đã ghép 005: `X0181 Xe tải EN_005 (1..9)`; (10) `NU-20-30-AUMY-05` đã gen xong, chờ người dùng bảo ghép. Part 1 của (5) có phụ đề sai do Muse tự vẽ ("conversationes"), chưa sửa.
- Sửa một video part 2 tại chỗ: `cong-cu/sua_call.py <dự án> <biến thể> --lan N [--lai cảnh] [--cat N:a-b] [--nhanh N:t:x]` → thư mục `<biến thể>-sua<N>`, bản gen của Studio giữ nguyên. (1) và (5) trên Drive là bản `-sua1`.
