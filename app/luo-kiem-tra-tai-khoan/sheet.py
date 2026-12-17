"""Đọc danh sách tài khoản Muse từ Google Sheet (chia sẻ bằng link) hoặc file CSV.

Sheet được nhập tay nên mỗi lô một kiểu cột. Không dựa vào vị trí cột cố định:
- Dòng không có email: dòng tên lô ("Lô 4", "Lo 7"...) hoặc dòng tiêu đề (user / status / device / link / lỗi).
- Dòng có email: email = ô đầu tiên là địa chỉ email; hộp thư nhận mã nhận ra theo NỘI DUNG ô (chuỗi Outlook
  email|pass|refresh_token|client_id, hoặc link http), trạng thái nhận ra theo giá trị ("Đang sử dụng"...);
  user / device / ghi chú lấy theo dòng tiêu đề gần nhất.
"""
from __future__ import annotations

import csv
import io
import re
import unicodedata
import urllib.parse

import requests

SHEET_ID = "17v4K9ijkXcLzlzp25AjFHKZJzZ7tR7UUPvPtIVwadr8"
TABS = ["Trang tính1", "taikhoan"]

EMAIL_RE = re.compile(r"^[^\s|@,;]+@[^\s|@,;]+\.[A-Za-z]{2,}$")
UUID_RE = re.compile(r"^[0-9a-fA-F-]{36}$")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"


def khong_dau(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s or "")).replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower().strip()


TRANG_THAI = {"dang su dung": "Đang sử dụng", "chua dung": "Chưa dùng", "bi xoa": "Bị xóa"}


def sheet_id_tu_link(s: str) -> str:
    m = re.search(r"/spreadsheets/d/([A-Za-z0-9_-]+)", s or "")
    return m.group(1) if m else (s or "").strip()


def tai_tab(sheet_id: str, tab: str) -> list[list[str]]:
    """Tải một tab dạng CSV. tab là tên tab, hoặc 'gid:123' để chỉ theo gid."""
    if tab.startswith("gid:"):
        url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={tab[4:]}"
    else:
        url = (f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&headers=0&sheet="
               + urllib.parse.quote(tab))
    r = requests.get(url, headers={"User-Agent": UA}, timeout=40)
    if r.status_code != 200 or "<html" in r.text[:300].lower():
        raise RuntimeError(f"Không tải được tab '{tab}' (HTTP {r.status_code}). Sheet phải bật 'Bất kỳ ai có link đều xem được'.")
    r.encoding = "utf-8"
    return [[c.strip() for c in row] for row in csv.reader(io.StringIO(r.text))]


def doc_csv(path: str) -> list[list[str]]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [[c.strip() for c in row] for row in csv.reader(f)]


def _outlook(cell: str) -> dict | None:
    """'email|password|refresh_token|client_id[|email khôi phục]' -> dict (không giữ mật khẩu)."""
    p = [x.strip() for x in cell.split("|")]
    if len(p) < 4 or "@" not in p[0] or not p[2] or not UUID_RE.match(p[3]):
        return None
    return {"kieu": "outlook", "email": p[0], "refresh_token": p[2], "client_id": p[3]}


def _hop_thu(email: str, cells: list[str]) -> dict:
    for c in cells:
        if c.count("|") >= 3:
            o = _outlook(c)
            if o:
                return o
    url = next((c for c in cells if c.lower().startswith("http")), "")
    if not url:
        return {"kieu": "khong_co"}
    u = urllib.parse.urlsplit(url)
    goc = f"{u.scheme}://{u.netloc}"
    qs = urllib.parse.parse_qs(u.query)
    host = u.netloc.lower()
    if host.endswith("workers.dev") and "a" in qs:
        # Link trong sheet thường dùng chung một địa chỉ ?a=... cho cả lô: thử địa chỉ của chính tài khoản trước,
        # rồi tới địa chỉ ghi trong link (hộp thư gom).
        return {"kieu": "worker", "goc": goc, "dia_chi": list(dict.fromkeys([email, qs["a"][0]])), "url": url}
    if u.path.rstrip("/").endswith("/inbox") and "email" in qs:
        return {"kieu": "tempmail", "goc": goc, "email": qs["email"][0] or email, "url": url}
    if host == "generator.email":
        return {"kieu": "generator", "url": url}
    return {"kieu": "trinh_duyet", "url": url}   # trang lạ: mở bằng trình duyệt rồi dò mã trong chữ trên trang


_TIEU_DE = (("user", "user"), ("status", "status"), ("device", "device"), ("loi", "note"),
            ("link", "link"), ("hom thu", "link"), ("ma nhan", "outlook"), ("thong tin nhan", "outlook"))


def _la_tieu_de(row: list[str]) -> dict | None:
    cols = {}
    for i, c in enumerate(row):
        k = khong_dau(c)
        if not k or len(k) > 90:
            continue
        for key, field in _TIEU_DE:
            if k == key or k.startswith(key):
                cols.setdefault(field, i)
                break
    return cols if len(cols) >= 2 else None


def phan_tich(rows: list[list[str]], tab: str) -> list[dict]:
    out, lo, lo_ghi_chu, cols = [], "", "", {}
    for n, row in enumerate(rows, 1):
        if not any(row):
            continue
        i_mail = next((i for i, c in enumerate(row) if EMAIL_RE.match(c)), None)
        if i_mail is None:
            hd = _la_tieu_de(row)
            if hd:
                cols = hd
            elif re.match(r"^l[oô]\b", row[0].strip(), re.I) or re.match(r"^lo\s*\d", khong_dau(row[0])):
                lo = re.sub(r"\s+", " ", row[0]).strip()
                lo_ghi_chu = " ".join(c for c in row[1:] if c)
            continue
        email = row[i_mail]
        hop = _hop_thu(email, row)
        da_dung = {i_mail}
        status = ""
        for i, c in enumerate(row):
            k = khong_dau(c)
            if k in TRANG_THAI:
                status, _ = TRANG_THAI[k], da_dung.add(i)
                break
        for i, c in enumerate(row):
            if c.lower().startswith("http") or c.count("|") >= 3 or c == "DONGVANFB":
                da_dung.add(i)

        def lay(field):
            i = cols.get(field)
            if i is None or i >= len(row) or i in da_dung:
                return ""
            da_dung.add(i)
            return row[i]
        user, device, note = lay("user"), lay("device"), lay("note")
        thua = [c for i, c in enumerate(row) if c and i not in da_dung]
        if not user and thua and len(thua[0]) <= 20:
            user = thua.pop(0)
        if not device:   # lô không có cột device: ô còn lại dạng "PC Nhi", "VPS-Thanh", "Laptop..." là tên máy
            i = next((i for i, c in enumerate(thua) if re.match(r"^(pc|vps|laptop|linux|may)\b", khong_dau(c))), None)
            if i is not None:
                device = thua.pop(i)
        note = " · ".join([x for x in [note] + thua if x])
        out.append({"email": email, "tab": tab, "lo": lo, "lo_ghi_chu": lo_ghi_chu, "dong": n, "user": user,
                    "status": status, "device": device, "ghi_chu": note, "hop_thu": hop})
    return out


def tai_danh_sach(nguon: str = SHEET_ID, tabs: list[str] | None = None) -> list[dict]:
    """nguon: link / id Google Sheet, hoặc đường dẫn file .csv. Trùng email thì giữ dòng đầu tiên."""
    accs = []
    if nguon.lower().endswith(".csv"):
        accs = phan_tich(doc_csv(nguon), "csv")
    else:
        sid = sheet_id_tu_link(nguon)
        for tab in (tabs or TABS):
            accs += phan_tich(tai_tab(sid, tab), tab)
    seen, out = set(), []
    for a in accs:
        k = a["email"].lower()
        if k not in seen:
            seen.add(k)
            out.append(a)
    return out
