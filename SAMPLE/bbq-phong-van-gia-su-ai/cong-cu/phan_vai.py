"""Phân vai 30 biến thể mở đầu (3 nhóm x 10 bối cảnh) từ kho nhân vật; ghi PHAN-VAI-30.md và bảng ảnh mặt anh/phan-vai/nhom-<n>.jpg.
  .venv\\Scripts\\python.exe SAMPLE\\bbq-phong-van-gia-su-ai\\cong-cu\\phan_vai.py
Yêu cầu người dùng 01/12/2026: nhóm 1 mẹ + người đưa app Latin, chồng + người phỏng vấn da trắng; nhóm 2 toàn Âu Mỹ (chồng da trắng);
nhóm 3 mẹ + người đưa app + người phỏng vấn Ấn Độ (Hindi), chồng + bạn chồng da trắng. Mỗi nhóm 10 bối cảnh khác nhau."""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.normpath(os.path.join(HERE, ".."))
KHO = os.path.normpath(os.path.join(GOC, "..", "_chung", "kho-nhan-vat", "anh"))

CANH = {1: "Rửa xe", 2: "Sửa ô tô", 3: "Bóng đá TV", 4: "Làm cỏ", 5: "Bóng rổ", 6: "Hồ phao", 7: "Xe bán tải", 8: "Sơn nhà", 9: "Chơi game", 10: "Bi-a"}
# Mỗi bối cảnh dùng đủ 3 bản A/B/C, mỗi nhóm có 3 bản ban đêm.
NHOM_CANH = {1: "1B 2C 3B 4A 5A 6A 7A 8A 9B 10B", 2: "1A 2A 3A 4B 5B 6B 7B 8B 9C 10C", 3: "1C 2B 3C 4C 5C 6C 7C 8C 9A 10A"}
TEN_NHOM = {1: "Nhóm 1: mẹ Latin", 2: "Nhóm 2: mẹ Âu Mỹ", 3: "Nhóm 3: mẹ Ấn Độ (Hindi)"}

CHONG = [f"NAM-20-30-AUMY-{n:02d}" for n in (5, 6, 7, 8, 10)]          # nam trẻ da trắng, ảnh không đội mũ
BAN_CHONG = [f"NAM-30-45-AUMY-{n:02d}" for n in (2, 4, 5, 9)]          # nam da trắng 30-45
PV_TRANG = [f"NU-30-45-AUMY-{n:02d}" for n in (1, 2, 3, 4, 6, 8, 9, 10)]


def day(nhom, n):
    return f"{nhom}-{n:02d}"


def phan_vai(g, i):
    """Vai của video thứ i (0-9) trong nhóm g."""
    me = day({1: "NU-20-30-LAT", 2: "NU-20-30-AUMY", 3: "NU-20-30-IND"}[g], i + 1)
    if g == 1:
        app, pv = day("NU-30-45-LAT", i + 1), PV_TRANG[i % len(PV_TRANG)]
    else:
        nhom = "NU-30-45-AUMY" if g == 2 else "NU-30-45-IND"
        pv, app = day(nhom, i + 1), day(nhom, (i + 5) % 10 + 1)        # lệch 5 để hai vai trong một video không trùng người
    return {"Mẹ (Lucia)": me, "Chồng": CHONG[(i + g - 1) % 5], "Bạn chồng": BAN_CHONG[(i + g - 1) % 4], "Đưa app": app, "Phỏng vấn": pv}


def mat(ma):
    """Ảnh mặt để duyệt. Ảnh nam 20-30 Âu Mỹ nền xanh sẫm nên cắt theo tỉ lệ (người đứng giữa khung)."""
    im = Image.open(os.path.join(KHO, ma + ".webp")).convert("RGB")
    w, h = im.size
    if ma.startswith("NAM-20-30-AUMY"):
        box = (round(w * .36), round(h * .025), round(w * .64), round(h * .185))
    else:
        r, g_, b = im.split()
        m = Image.new("L", im.size)
        m.putdata([0 if (y > 140 and y - x > 60 and y - z > 60) else 255 for x, y, z in zip(r.getdata(), g_.getdata(), b.getdata())])
        x0, y0, x1, y1 = m.getbbox()
        cao = round((y1 - y0) * .155)
        dau = m.crop((0, y0, w, y0 + round(cao * .7))).getbbox()
        cx = (dau[0] + dau[2]) // 2
        box = (cx - cao // 2, max(y0 - 12, 0), cx + cao // 2, y0 + cao)
    return im.crop(box).resize((200, round(200 * (box[3] - box[1]) / (box[2] - box[0]))))


def chu(co):
    """Phông có dấu tiếng Việt (phông mặc định của PIL hiện ô vuông)."""
    try:
        return ImageFont.truetype("arial.ttf", co)
    except OSError:
        return ImageFont.load_default(co)


def main():
    md = ["# Phân vai 30 biến thể mở đầu", "", "Sinh bằng `cong-cu/phan_vai.py`. Mã nhân vật theo `SAMPLE/_chung/kho-nhan-vat`.", ""]
    os.makedirs(os.path.join(GOC, "anh", "phan-vai"), exist_ok=True)
    seen = []
    for g, ds in NHOM_CANH.items():
        md += [f"## {TEN_NHOM[g]}", "", "| Cảnh | " + " | ".join(phan_vai(g, 0)) + " |", "|---" * 6 + "|"]
        sheet = Image.new("RGB", (150 + 5 * 210, 40 + 10 * 250), "white")
        d = ImageDraw.Draw(sheet)
        for c, vai in enumerate(phan_vai(g, 0)):
            d.text((150 + c * 210 + 5, 10), vai, fill="black", font=chu(20))
        for i, code in enumerate(ds.split()):
            so = int(code[:-1])
            v = phan_vai(g, i)
            assert len(set(v.values())) == 5, (g, code, v)
            seen.append(code)
            md.append(f"| {code} {CANH[so]} | " + " | ".join(v.values()) + " |")
            y = 40 + i * 250
            d.text((8, y + 90), f"{code}\n{CANH[so]}", fill="black", font=chu(20))
            for c, ma in enumerate(v.values()):
                im = mat(ma)
                im.thumbnail((200, 220))
                sheet.paste(im, (150 + c * 210 + 5, y))
                d.text((150 + c * 210 + 5, y + 224), ma, fill="black", font=chu(15))
        sheet.save(os.path.join(GOC, "anh", "phan-vai", f"nhom-{g}.jpg"), quality=88)
        md.append("")
    assert sorted(seen) == sorted(f"{n}{b}" for n in CANH for b in "ABC"), "thiếu hoặc trùng biến thể"
    open(os.path.join(GOC, "PHAN-VAI-30.md"), "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
