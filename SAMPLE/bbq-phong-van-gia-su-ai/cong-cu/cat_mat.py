"""Cắt ảnh MẶT (đầu + một đoạn cổ) từ ảnh toàn thân của kho, để ảnh tham chiếu không mang theo quần áo.
  .venv\\Scripts\\python.exe SAMPLE\\bbq-phong-van-gia-su-ai\\cong-cu\\cat_mat.py
Lý do (30/11/2026): Studio dặn Muse "chép cả trang phục" của ảnh NGUOI_*; gửi ảnh toàn thân thì áo trong ảnh kho đè lên trang phục của vai."""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
KHO = os.path.normpath(os.path.join(HERE, "..", "..", "_chung", "kho-nhan-vat", "anh"))
OUT = os.path.normpath(os.path.join(HERE, "..", "anh", "mat"))
CAO_DAU = 0.150   # chiều cao vùng cắt tính từ đỉnh đầu, theo chiều cao cả người (cằm ở khoảng 0,14)


def nguoi(im):
    """Mặt nạ phần KHÔNG phải nền xanh lục."""
    r, g, b = im.split()
    px = zip(r.getdata(), g.getdata(), b.getdata())
    m = Image.new("L", im.size)
    m.putdata([0 if (gg > 140 and gg - rr > 60 and gg - bb > 60) else 255 for rr, gg, bb in px])
    return m


def cat(ma):
    im = Image.open(os.path.join(KHO, ma + ".webp")).convert("RGB")
    if ma.startswith("NAM-20-30-AUMY"):   # nhóm này nền xanh sẫm, ngưỡng nền không nhận ra (01/12): người đứng giữa khung, cắt theo tỉ lệ
        w_, h_ = im.size
        out = im.crop((round(w_ * .36), round(h_ * .025), round(w_ * .64), round(h_ * .185)))
        out = out.resize((768, round(768 * out.height / out.width)), Image.LANCZOS)
        os.makedirs(OUT, exist_ok=True)
        p = os.path.join(OUT, ma + ".jpg")
        out.save(p, quality=95)
        return p
    m = nguoi(im)
    x0, y0, x1, y1 = m.getbbox()
    h = round((y1 - y0) * CAO_DAU)
    dau = m.crop((0, y0, im.width, y0 + round(h * 0.7))).getbbox()   # bề ngang của riêng phần đầu
    cx = (dau[0] + dau[2]) // 2
    w = max(h, dau[2] - dau[0] + 20)
    out = im.crop((cx - w // 2, max(y0 - 12, 0), cx + w // 2, y0 + h))
    out = out.resize((768, round(768 * out.height / out.width)), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, ma + ".jpg")
    out.save(p, quality=95)
    return p


def main():
    sys.path.insert(0, HERE)
    import tao_bien_the as BT
    for k, ma in BT.MA.items():
        if k not in BT.GIU_CA_NGUOI:
            print("Đã ghi", cat(ma))


if __name__ == "__main__":
    main()
