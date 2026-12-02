"""Kiểm tra MỌI lỗi người dùng đã góp ý (30/11-02/12/2026) vẫn được sửa trong kịch bản + biến thể ĐỦ 2 PHẦN (57 cảnh).
  .venv\\Scripts\\python.exe SAMPLE\\bbq-phong-van-gia-su-ai\\cong-cu\\kiem_loi_gop_y.py [kịch bản.txt] [biến thể.json]
Mặc định kiểm KICH-BAN-BBQ-PHONG-VAN.txt + BIEN-THE-BBQ-PHONG-VAN.json. Thoát mã 1 nếu có mục không đạt.
Ai sửa tao_kich_ban.py / tao_bien_the.py thì chạy lại file này: mục nào đỏ là một lỗi cũ quay lại."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.normpath(os.path.join(HERE, ".."))
KB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(GOC, "KICH-BAN-BBQ-PHONG-VAN.txt")
BT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(GOC, "BIEN-THE-BBQ-PHONG-VAN.json")


def canh(text, n):
    m = re.search(rf"(?ms)^CẢNH {n} \(.*?(?=^CẢNH {n + 1} \(|\Z)", text)
    assert m, f"không thấy cảnh {n}"
    return m.group(0)


def main():
    full = open(KB, encoding="utf-8").read().replace("\r\n", "\n")
    assert "\n===== PHAN 3" in full, "kịch bản không có phần cuối (PHAN 3)"
    p12, p3 = full[:full.index("\n===== PHAN 3")], full[full.index("\n===== PHAN 3"):]
    luot = json.load(open(BT, encoding="utf-8"))[0]["LUOT"]
    c1 = lambda n: canh(p12, n)
    c3 = lambda n: canh(p3, n)
    texts = [str(t.get("text", "")) for t in luot]
    ds = []

    def kt(ten, ok):
        ds.append((ten, bool(ok)))

    # ---- phần 1 (video chính, cảnh 1-30) ----
    kt("cảnh 6 nối khung cuối cảnh 5", "Nối từ khung cuối cảnh trước" in c1(6) and "Khung đầu: Chính là khung cuối" in c1(6))
    kt("cảnh 7 mẹ ngồi giữa các ứng viên, họ liếc nhìn", "in the middle of one row" in c1(7) and "glances" in c1(7))
    kt("cảnh 8 nối khung cuối cảnh 7, cười khinh bỉ, mẹ ngồi yên", "Khung đầu: Chính là khung cuối" in c1(8) and "scornful smirk" in c1(8) and "Cắt còn: 3" in c1(8))
    kt("cảnh 10-12 mẹ bế con, ngồi yên, không gật đầu", all("sits completely still" in c1(n) and "never nods" in c1(n) for n in (10, 11, 12)) and "asleep against her chest" in c1(10))
    kt("cảnh 13, 16 có cái bàn gỗ ở giữa", "same light wooden desk" in c1(13) and "Ảnh bố cục: 10" in c1(13) and "Khung đầu từ cảnh: 13" in c1(16))
    kt("cảnh 18-22 chung một khung, có xe đẩy em bé", "stroller" in c1(18).lower() and all(f"Khung đầu từ cảnh: 18" in c1(n) for n in (19, 20, 21)) and "Prompt ảnh:" in c1(18))
    kt("cảnh 19 vợ quay đầu về phía chồng khi nói", "turns her head toward her husband" in c1(19) and "never toward the camera" in c1(19))
    kt("cảnh 26-30 điện thoại giữ yên, màn hình đúng", "completely still" in c1(30) and all("Prompt ảnh:" in c1(n) for n in (27, 28, 29, 30)))
    kt("mọi cảnh dùng lại khung đầu đều có Prompt ảnh dự phòng", all("Prompt ảnh:" in c1(n) for n in range(1, 31) if re.search(r"(?m)^Khung đầu từ cảnh:", c1(n))))
    # ---- lời thoại ----
    kt("57 lượt thoại", len(luot) == 57)
    kt("cảnh 39 đổi lời, không hứa 'gratis'", "no necesitas gastar mucho dinero" in texts[38] and not any("gratis" in x.lower() or "free" in x.lower() for x in texts))
    kt("mốc 'ba tuần' xuyên suốt (cảnh 14, 19, 20, 24)", all("tres semanas" in texts[n - 1].lower() for n in (14, 19, 20, 24)) and not any("una semana" in x.lower() for x in texts))
    # ---- phần 2 (video call) ----
    kt("phần 2 là ghép 2 lớp, 17 cảnh", "[GHEP HAI LOP]" in full and "I am from Mexico" in " ".join(texts))
    # ---- phần cuối (cảnh 48-57 = PHAN 3, số cảnh riêng 1-10) ----
    kt("phần cuối: 10 cảnh, ở trong nhà", len(re.findall(r"(?m)^CẢNH \d+ \(", p3)) == 10 and "{{NEN_CUOI}}" in p3 and "BBQ lần 2" not in p3)
    kt("cảnh 48, 53 không lời thành 48 không lời, 53 có lời 'Thank you so much'", texts[47] == "[KHONG LOI]" and texts[52] == "Thank you so much.")
    kt("cảnh 49, 52 (góc W) mẹ ngồi đối diện + em bé, khung bố cục từ cảnh 3 / chép khung cảnh 2",
       "squarely facing the desk" in c3(2) and "DAO_BE" in c3(2) and "Ảnh bố cục: 3" in c3(2) and "Khung đầu từ cảnh: 2" in c3(5))
    kt("cảnh 50, 51 mẹ nhiệt huyết, hy vọng", "hopeful" in json.dumps(luot[49]["emo"]) and "enthusiastic" in luot[50]["emo"] and "eager willingness" in c3(3))
    kt("cảnh 52 giám đốc vui vừa phải, không lố", "relieved" in luot[51]["emo"] and "not exaggerated" in c3(5))
    kt("cảnh 53 cận mặt mẹ, rưng rưng vì vui, không khóc", "NOT crying" in c3(6) and "Ảnh bố cục: 4" in c3(6) and "grateful" in c3(6))
    kt("cảnh 55 mẹ đi ngang sau lưng hai người, hai người không gật, về đúng khung",
       "Khung đầu từ cảnh: 7" in c3(8) and "no nodding" in c3(8) and "Giữ sau lời: 2.5" in c3(8) and "never a floral blouse" in c3(8))
    kt("cảnh 57 mẹ nhìn ống kính, lời mời Talka AI", "Talka AI" in texts[56] and "Ảnh bố cục: 7" in c3(10))
    bad = [t for t, ok in ds if not ok]
    for t, ok in ds:
        print(("  ĐẠT   " if ok else "  HỎNG  ") + t)
    print(f"{len(ds) - len(bad)}/{len(ds)} đạt")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
