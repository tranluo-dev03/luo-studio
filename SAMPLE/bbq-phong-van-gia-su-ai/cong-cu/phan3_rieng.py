"""Gen RIÊNG phần 3 (10 cảnh cuối) mà không đụng các cảnh khác của video chính, rồi ghép clip sang video chính.
  .venv\\Scripts\\python.exe SAMPLE\\bbq-phong-van-gia-su-ai\\cong-cu\\phan3_rieng.py tao
      -> phan3/KICH-BAN-BBQ-PHAN-3.txt + phan3/BIEN-THE-BBQ-PHAN-3.json (nhập vào Studio thành một dự án riêng)
  ... phan3_rieng.py khung <thư mục chạy dự án riêng> <thư mục chạy video chính>
      -> đặt ảnh phòng chờ của video chính làm ảnh bố cục cho cảnh đầu (chạy trước khi gen)
  ... phan3_rieng.py ghep <thư mục chạy dự án riêng> <thư mục chạy video chính>
      -> chép clip 10 cảnh sang video chính (cảnh chung 48-57); sau đó nạp kịch bản + biến thể đầy đủ vào dự án chính rồi chạy tiếp
Sửa kịch bản gốc (tao_kich_ban.py / tao_bien_the.py) thì chạy lại "tao"."""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.normpath(os.path.join(HERE, ".."))
RA = os.path.join(GOC, "phan3")
KB = os.path.join(RA, "KICH-BAN-BBQ-PHAN-3.txt")
BT = os.path.join(RA, "BIEN-THE-BBQ-PHAN-3.json")
BO_CUC = 11          # số cảnh không có trong phần 3: file scene11_start.png chỉ để làm ảnh bố cục
KHUNG_MAU = 9        # cảnh phòng chờ của video chính (mẹ bế con ngồi một mình)
SO_CANH, LECH = 10, 47


def tao():
    t = open(os.path.join(GOC, "KICH-BAN-BBQ-PHONG-VAN.txt"), encoding="utf-8").read().replace("\r\n", "\n")
    dau = t[:t.index("===== PHAN 1")]
    p3 = t[t.index("===== PHAN 3"):]
    p3 = re.sub(r"^===== PHAN 3:[^\n]*=====", "===== PHAN 1: KET QUA - PHONG VAN LAI - O NHA =====", p3)
    cu = "\nCẢNH 1 ("
    assert p3.count(cu) == 1
    a = p3.index(cu)
    b = p3.index("\nPrompt ảnh:", a)
    p3 = p3[:b] + f"\nẢnh bố cục: {BO_CUC}" + p3[b:]
    os.makedirs(RA, exist_ok=True)
    open(KB, "w", encoding="utf-8").write(dau + p3)
    v = json.load(open(os.path.join(GOC, "BIEN-THE-BBQ-PHONG-VAN.json"), encoding="utf-8"))
    ra = []
    for x in v:
        luot = [dict(l, phan=1) for l in x["LUOT"] if l.get("phan") == 3]
        assert len(luot) == SO_CANH, len(luot)
        y = {k: val for k, val in x.items() if "@" not in k}
        y["name"] = x["name"] + "-phan3"
        y["LUOT"] = luot
        y["refs"] = {k: r for k, r in x.get("refs", {}).items() if "{{" + k + "}}" in p3}   # chỉ ảnh của nhân vật có trong phần 3
        ra.append(y)
    json.dump(ra, open(BT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Đã ghi", KB, "và", BT, "|", len(ra), "biến thể")


def khung(rieng, chinh):
    src = os.path.join(chinh, "phan1", f"scene{KHUNG_MAU}_start.png")
    os.makedirs(os.path.join(rieng, "phan1"), exist_ok=True)
    shutil.copyfile(src, os.path.join(rieng, "phan1", f"scene{BO_CUC}_start.png"))
    print("Đã đặt ảnh bố cục từ", src)


def ghep(rieng, chinh):
    thieu = [n for n in range(1, SO_CANH + 1) if not os.path.exists(os.path.join(rieng, "phan1", f"scene{n}_cut.mp4"))]
    assert not thieu, f"phần 3 chưa gen đủ, thiếu cảnh {thieu}"
    dich = os.path.join(chinh, "phan3")
    os.makedirs(dich, exist_ok=True)
    for n in range(1, SO_CANH + 1):
        for f in os.listdir(os.path.join(rieng, "phan1")):
            if f.startswith(f"scene{n}_"):
                shutil.copy2(os.path.join(rieng, "phan1", f), os.path.join(dich, f))
        for suf in ("cut.mp4", "last.png", "cut.mp4.pre"):
            s = os.path.join(dich, f"scene{n}_{suf}")
            d = os.path.join(chinh, f"scene{LECH + n}_{suf}")
            if os.path.exists(s):
                if os.path.exists(d):
                    os.remove(d)
                os.link(s, d)
    print(f"Đã chép cảnh 1-{SO_CANH} sang cảnh {LECH + 1}-{LECH + SO_CANH} của", chinh)


if __name__ == "__main__":
    lenh = sys.argv[1] if len(sys.argv) > 1 else "tao"
    {"tao": tao, "khung": khung, "ghep": ghep}[lenh](*sys.argv[2:])
