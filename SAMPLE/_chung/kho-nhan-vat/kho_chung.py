"""Kho ảnh dùng chung cho Studio, Claude và các công cụ dòng lệnh = kho có sẵn + phần người dùng tự thêm.

- Kho có sẵn: danh-muc.json cạnh file này (180 người + 36 bot), đi theo bản phát hành, chỉ đọc.
- Phần người dùng thêm (tab Kho ảnh trong Studio): <dữ liệu Studio>/kho-them/danh-muc.json + anh/. Nằm trong userdata nên cập nhật Studio không mất.
    {"the_loai": [{"id", "ten", "tien_to", "ghi_chu", "thuoc_tinh": [{"k", "ten", "gia_tri": [...]}]}],
     "muc": [{"ma", "loai", "ten", "mo_ta", "file", "tao", <k thuộc tính>: <giá trị>}]}
Dữ liệu Studio: biến môi trường LUO_STUDIO_DATA, hoặc LUO_USERDATA/studio, hoặc userdata/studio ở thư mục gốc."""
import io
import json
import os
import re
import sys
import threading
import time
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
MA_OK = re.compile(r"[A-Z0-9]+(?:-[A-Z0-9]+)+")
MA_CO_SAN = re.compile(r"(?:NAM|NU)-\d+-\d+-[A-Z]+-\d+|BOT-[A-Z]+-[A-Z]+-[A-Z]+-\d+")   # dạng mã của kho có sẵn
TIEN_TO_CO_SAN = ("NAM", "NU", "BOT")
# Hai thể loại có sẵn: người dùng thêm ảnh vào được, nhưng không sửa / xoá thể loại. Số thứ tự ảnh tự thêm bắt đầu từ 101 để không đụng mã có sẵn sau này.
CO_SAN = [
    {"id": "nguoi", "ten": "Nhân vật", "tien_to": "NAM/NU", "co_san": True, "ghi_chu": "",
     "thuoc_tinh": [{"k": "gioi", "ten": "Giới", "bat_buoc": True, "chi_chon": True, "gia_tri": ["Nam", "Nữ"]}, {"k": "tuoi", "ten": "Tuổi", "gia_tri": []},
                    {"k": "thi_truong", "ten": "Thị trường", "gia_tri": []}]},
    {"id": "bot", "ten": "Bot / robot", "tien_to": "BOT", "co_san": True, "ghi_chu": "",
     "thuoc_tinh": [{"k": "bot", "ten": "Bot", "gia_tri": []}, {"k": "loai_bot", "ten": "Loại bot", "gia_tri": []}, {"k": "thi_truong", "ten": "Thị trường", "gia_tri": []}]},
]
MAX_MB = 15
_LOCK = threading.RLock()


def data_dir():
    u = os.environ.get("LUO_USERDATA") or os.path.join(ROOT, "userdata")
    return os.path.join(os.environ.get("LUO_STUDIO_DATA") or os.path.join(u, "studio"), "kho-them")


def _f_co_san():
    return os.path.join(HERE, "danh-muc.json")


def _f_them():
    return os.path.join(data_dir(), "danh-muc.json")


def doc_them():
    """Phần người dùng thêm. File hỏng thì ném ValueError (không coi như rỗng: lần ghi sau sẽ xoá mất dữ liệu)."""
    try:
        with open(_f_them(), encoding="utf-8") as f:
            d = json.load(f)
    except FileNotFoundError:
        d = {}
    except ValueError as e:
        raise ValueError(f"file {_f_them()} bị hỏng: {e}") from None
    return {"the_loai": d.get("the_loai") or [], "muc": d.get("muc") or []}


def _ghi(d):
    os.makedirs(data_dir(), exist_ok=True)
    tmp = _f_them() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, _f_them())


def dau_moc():
    """Đổi khi một trong hai danh mục đổi (để nơi gọi lưu đệm)."""
    def m(p):
        try:
            s = os.stat(p)
            return s.st_mtime_ns, s.st_size
        except OSError:
            return 0
    return m(_f_co_san()), m(_f_them())


def muc_co_san():
    with open(_f_co_san(), encoding="utf-8") as f:
        d = json.load(f)
    return (d.get("nguoi") or []) + (d.get("bot") or [])


def tat_ca():
    """Mọi mục của kho, theo thứ tự: có sẵn, rồi phần tự thêm (có "them": True). Trùng mã thì giữ bản có sẵn."""
    try:
        ds = muc_co_san()
    except (OSError, ValueError):
        ds = []
    co = {r["ma"].upper() for r in ds}
    try:
        them = doc_them()["muc"]
    except ValueError as e:   # phần tự thêm hỏng không được làm hỏng kho có sẵn
        print("CẢNH BÁO kho ảnh:", e, file=sys.stderr)
        them = []
    return ds + [dict(r, them=True) for r in them if r["ma"].upper() not in co]


def the_loai():
    """Hai thể loại có sẵn + thể loại người dùng tạo (phần tự thêm bị hỏng thì chỉ còn hai thể loại có sẵn)."""
    try:
        return CO_SAN + doc_them()["the_loai"]
    except ValueError:
        return list(CO_SAN)


def anh_them(r):
    """Đường dẫn ảnh của một mục tự thêm."""
    return os.path.join(data_dir(), "anh", os.path.basename(r.get("file") or ""))


def phan_loai(r, tl=None):
    """"Nam · 30-45t · Âu Mỹ", "Nền · Quán cà phê · Trong nhà"... (người / bot giữ kiểu cũ: không ghi tên thể loại)."""
    t = next((x for x in (tl if tl is not None else the_loai()) if x["id"] == r.get("loai")), None) or {"ten": r.get("loai") or "", "thuoc_tinh": []}
    dau = [] if t.get("co_san") else [t["ten"]]
    return " · ".join(str(x) for x in dau + [r.get("ten")] + [r.get(a["k"]) for a in t["thuoc_tinh"]] if x)


def dong(r, tl=None):
    """Một dòng gọn "mã | phân loại | mô tả"; ảnh chưa có mô tả thì chỉ chỗ mở ảnh."""
    mo_ta = r.get("mo_ta") or ("(chưa có mô tả, mở ảnh này để xem: " + (anh_them(r) if r.get("them") else f"anh/{r['ma']}.webp") + ")")
    return f"{r['ma']} | {phan_loai(r, tl)} | {mo_ta}"


def tim_ma(text):
    """Các mã kho có trong một đoạn chữ -> ([mục tìm thấy], [mã có dạng mã kho mà không có trong kho])."""
    kho = {r["ma"].upper(): r for r in tat_ca()}
    tt = {t["tien_to"] for t in the_loai() if not t.get("co_san")}
    co, la = [], []
    for s in dict.fromkeys(re.findall(r"(?<![A-Za-z0-9-])[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+(?![A-Za-z0-9-])", text or "")):
        m = s.upper()
        if m in kho:
            if kho[m] not in co:
                co.append(kho[m])
        elif m not in la and (MA_CO_SAN.fullmatch(m) or (s == m and m.split("-")[0] in tt and m.rsplit("-", 1)[1].isdigit())):
            la.append(m)
    return co, la


# ------------------------------------------------------------------ ghi: chỉ Studio gọi
def khong_dau(s):
    """"Quán cà phê" -> "QUAN-CA-PHE" (dùng trong mã)."""
    s = unicodedata.normalize("NFKD", str(s or "").replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Z0-9]+", "-", s.upper()).strip("-")


def _chu(s, n=200):
    return re.sub(r"\s+", " ", str(s or "")).strip()[:n]


def _lay_loai(d, lid):
    t = next((x for x in CO_SAN + d["the_loai"] if x["id"] == lid), None)
    if not t:
        raise ValueError("Không có thể loại này")
    return t


def luu_loai(b, lid=None):
    """Thêm (lid rỗng) hoặc sửa một thể loại của người dùng; trả về thể loại."""
    with _LOCK:
        d = doc_them()
        cu = None
        if lid:
            cu = next((x for x in d["the_loai"] if x["id"] == lid), None)
            if not cu:
                raise ValueError("Không sửa được thể loại có sẵn" if any(x["id"] == lid for x in CO_SAN) else "Không có thể loại này")
        ten = _chu(b.get("ten"), 40)
        if not ten:
            raise ValueError("Chưa đặt tên thể loại")
        khac = [x for x in CO_SAN + d["the_loai"] if x is not cu]
        if any(x["ten"].lower() == ten.lower() for x in khac):
            raise ValueError(f"Đã có thể loại tên “{ten}”")
        tt = khong_dau(b.get("tien_to") or (cu or {}).get("tien_to") or ten).replace("-", "")[:12]
        if not re.fullmatch(r"[A-Z][A-Z0-9]*", tt):
            raise ValueError("Tiền tố mã phải bắt đầu bằng chữ cái (chỉ chữ không dấu và số), vd. NEN")
        if tt in TIEN_TO_CO_SAN or any(x["tien_to"] == tt for x in khac):
            raise ValueError(f"Tiền tố {tt} đã dùng cho thể loại khác")
        if cu and tt != cu["tien_to"] and any(m["loai"] == lid for m in d["muc"]):
            raise ValueError("Thể loại đã có ảnh nên không đổi được tiền tố mã")
        cu_k = {a["k"] for a in (cu or {}).get("thuoc_tinh", [])}
        ds, dung = [], set()
        for a in b.get("thuoc_tinh") or []:
            t = _chu(a.get("ten"), 30)
            if not t:
                continue
            k = a.get("k") if a.get("k") in cu_k and a.get("k") not in dung else None
            n = 1
            while not k:   # khoá mới không được trùng khoá cũ: nếu không, ảnh cũ nhận nhầm giá trị của nhóm đã bỏ
                k = f"tt{n}" if f"tt{n}" not in cu_k | dung else None
                n += 1
            dung.add(k)
            gt = list(dict.fromkeys(x for x in (_chu(v, 40) for v in a.get("gia_tri") or []) if x))
            ds.append({"k": k, "ten": t, "gia_tri": gt[:60]})
        if len(ds) > 6:
            raise ValueError("Tối đa 6 nhóm phân loại")
        for m in d["muc"]:
            if cu and m["loai"] == lid:
                for k in cu_k - dung:
                    m.pop(k, None)
        t = cu
        if t is None:
            goc, n = khong_dau(ten).lower() or "loai", 1
            while any(x["id"] == (goc if n == 1 else f"{goc}-{n}") for x in khac):
                n += 1
            t = {"id": goc if n == 1 else f"{goc}-{n}"}
            d["the_loai"].append(t)
        t.update(ten=ten, tien_to=tt, ghi_chu=_chu(b.get("ghi_chu"), 400), thuoc_tinh=ds)
        _ghi(d)
        return t


def xoa_loai(lid):
    with _LOCK:
        d = doc_them()
        if not any(x["id"] == lid for x in d["the_loai"]):
            raise ValueError("Không xoá được thể loại có sẵn" if any(x["id"] == lid for x in CO_SAN) else "Không có thể loại này")
        n = sum(m["loai"] == lid for m in d["muc"])
        if n:
            raise ValueError(f"Thể loại còn {n} ảnh, xoá hết ảnh rồi mới xoá thể loại")
        d["the_loai"] = [x for x in d["the_loai"] if x["id"] != lid]
        _ghi(d)
        return {"ok": True}


def _ma_doan(loai, k, v):
    """Đoạn mã của một giá trị thuộc tính người / bot: theo đúng cách viết của kho có sẵn ("Âu Mỹ" -> AUMY, India -> IND ở người, INDIA ở bot)."""
    if not v:
        return ""
    if k == "gioi":
        return "NAM" if v == "Nam" else "NU"
    if k == "tuoi":
        return khong_dau(re.sub(r"(\d)\s*(?:t|tuổi)$", r"\1", v, flags=re.I))
    for r in muc_co_san():
        if r["loai"] == loai and str(r.get(k, "")).lower() == v.lower():
            p = r["ma"].split("-")
            return p[-2] if k == "thi_truong" else p[1] if k == "bot" else p[2]
    return khong_dau(v).replace("-", "")


def goi_y_ma(t, r, co):
    """Mã tự sinh kế tiếp của một ảnh thuộc thể loại `t`; `co` = tập mã đã có."""
    if t["id"] == "nguoi":
        doan, n = [_ma_doan("nguoi", k, r.get(k)) for k in ("gioi", "tuoi", "thi_truong")], 101
    elif t["id"] == "bot":
        doan, n = ["BOT"] + [_ma_doan("bot", k, r.get(k)) for k in ("bot", "loai_bot", "thi_truong")], 101
    else:
        doan, n = [t["tien_to"], khong_dau(r.get("ten"))[:30].strip("-")], 1
    goc = "-".join(x for x in doan if x)
    while f"{goc}-{n:02d}" in co:
        n += 1
    return f"{goc}-{n:02d}"


def _chuan_anh(raw):
    """Kiểm tra byte ảnh -> (byte, đuôi). PNG/JPG/WEBP giữ nguyên; định dạng khác, ảnh quá nặng hoặc ảnh điện thoại xoay bằng EXIF thì chuyển."""
    try:
        from PIL import Image, ImageOps
    except ImportError:
        raise ValueError("Máy thiếu thư viện Pillow, chạy lại setup") from None
    try:
        im = Image.open(io.BytesIO(raw))
        im.load()
    except Exception:  # noqa: BLE001
        raise ValueError("File không phải ảnh đọc được (dùng png, jpg, webp)") from None
    if min(im.size) < 64:
        raise ValueError(f"Ảnh quá nhỏ ({im.width}×{im.height})")
    ext = {"PNG": ".png", "JPEG": ".jpg", "WEBP": ".webp"}.get(im.format)
    if ext and im.getexif().get(274, 1) == 1 and len(raw) <= MAX_MB * 1024 * 1024:
        return raw, ext
    im = ImageOps.exif_transpose(im)
    im.thumbnail((3000, 3000))
    trong = im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info
    out = io.BytesIO()
    if trong:
        im.convert("RGBA").save(out, "PNG")
    else:
        im.convert("RGB").save(out, "JPEG", quality=95)
    if out.tell() > MAX_MB * 1024 * 1024:
        raise ValueError(f"Ảnh quá lớn (tối đa {MAX_MB}MB)")
    return out.getvalue(), ".png" if trong else ".jpg"


def _dien(r, t, b):
    """Chép tên, mô tả, thuộc tính từ yêu cầu `b` vào mục `r`."""
    if "ten" in b:
        r["ten"] = _chu(b["ten"], 60)
    if "mo_ta" in b:
        r["mo_ta"] = _chu(b["mo_ta"], 800)
    tt = b.get("tt") or {}
    for a in t["thuoc_tinh"]:
        if a["k"] in tt:
            r[a["k"]] = _chu(tt[a["k"]], 40)
        if a.get("bat_buoc") and not r.get(a["k"]):
            raise ValueError(f"Chưa chọn {a['ten']}")
        if a.get("chi_chon") and r.get(a["k"]) not in a["gia_tri"]:
            raise ValueError(f"{a['ten']} phải là một trong: " + ", ".join(a["gia_tri"]))


def _ghi_anh(ma, raw, ext):
    d = os.path.join(data_dir(), "anh")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, ma + ext)
    with open(p + ".tmp", "wb") as f:
        f.write(raw)
    os.replace(p + ".tmp", p)
    return ma + ext


def them_muc(b, raw):
    """Thêm một ảnh vào kho; trả về mục mới."""
    raw, ext = _chuan_anh(raw)
    with _LOCK:
        d = doc_them()
        t = _lay_loai(d, b.get("loai"))
        r = {"ma": "", "loai": t["id"], "ten": "", "mo_ta": ""}
        _dien(r, t, b)
        co = {x["ma"].upper() for x in muc_co_san()} | {x["ma"].upper() for x in d["muc"]}
        ma = khong_dau(b.get("ma"))
        if ma:
            if not MA_OK.fullmatch(ma) or len(ma) > 60:
                raise ValueError("Mã phải có ít nhất hai đoạn nối bằng dấu gạch, vd. NEN-QUAN-CAFE")
            if ma in co:
                raise ValueError(f"Mã {ma} đã có trong kho")
        r["ma"] = ma or goi_y_ma(t, r, co)
        r["file"], r["tao"] = _ghi_anh(r["ma"], raw, ext), int(time.time())
        d["muc"].append(r)
        _ghi(d)
        return dict(r, them=True)


def sua_muc(ma, b, raw=None):
    """Sửa tên / mô tả / thuộc tính, và thay ảnh nếu có `raw`. Mã giữ nguyên (biến thể đang ghi mã này)."""
    moi = _chuan_anh(raw) if raw else None
    with _LOCK:
        d = doc_them()
        r = next((x for x in d["muc"] if x["ma"] == ma), None)
        if not r:
            raise ValueError("Chỉ sửa được ảnh tự thêm")
        _dien(r, _lay_loai(d, r["loai"]), b)
        cu = anh_them(r)
        if moi:
            r["file"], r["tao"] = _ghi_anh(ma, *moi), int(time.time())
        _ghi(d)
        if cu != anh_them(r) and os.path.isfile(cu):
            os.remove(cu)
        return dict(r, them=True)


def xoa_muc(ma):
    """Xoá một ảnh tự thêm (dự án đã gắn ảnh này có bản chép riêng nên không ảnh hưởng)."""
    with _LOCK:
        d = doc_them()
        r = next((x for x in d["muc"] if x["ma"] == ma), None)
        if not r:
            raise ValueError("Chỉ xoá được ảnh tự thêm")
        d["muc"].remove(r)
        _ghi(d)
        if r.get("file") and os.path.isfile(anh_them(r)):
            os.remove(anh_them(r))
        return {"ok": True}
