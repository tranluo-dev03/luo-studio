"""LUO - Kiểm tra tài khoản Muse (công cụ riêng, không dùng chung dữ liệu với LUO Studio).

Đọc danh sách tài khoản từ Google Sheet, lần lượt đăng nhập từng tài khoản bằng mã gửi về hộp thư của nó, đọc hạn mức
rồi ghi kết quả: tài khoản nào còn dùng được, đã dùng bao nhiêu % tuần, tài khoản nào chết và vì sao.

  python kiem_tra.py                         mở giao diện web  http://127.0.0.1:8791
  python kiem_tra.py --thong-ke              chỉ đọc sheet, in thống kê
  python kiem_tra.py --chay --trang-thai "chưa dùng" --gioi-han 5
  python kiem_tra.py --chay --email a@x.com,b@y.com
  python kiem_tra.py --csv ket-qua.csv       xuất kết quả đã có

Dữ liệu (kết quả, cookie, ảnh chụp) nằm ở userdata/kiem-tra-tai-khoan/ - không đưa lên git.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import sys
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import muse  # noqa: E402
import sheet  # noqa: E402
import vpn as vpn_mod  # noqa: E402

GOC = os.path.dirname(os.path.dirname(HERE))
DATA = os.environ.get("LUO_KIEM_TRA_DATA") or os.path.join(GOC, "userdata", "kiem-tra-tai-khoan")
F_KQ = os.path.join(DATA, "ket-qua.json")
F_CFG = os.path.join(DATA, "cau-hinh.json")
PORT = 8791

NHAN = {
    "dung_duoc": "Dùng được", "het_han_muc": "Hết hạn mức", "khong_connected": "Không Connected",
    "khong_ro_han_muc": "Chưa rõ hạn mức", "check_human": "Check human", "bat_verify": "Bắt verify",
    "whitelist": "Whitelist", "bi_disconnect": "Bị disconnect", "bi_khoa": "Bị khoá", "bat_tao_tai_khoan": "Bị xoá",
    "hoi_tai_khoan_meta": "Chờ chọn Meta Account",
    "something_went_wrong": "Something went wrong", "khong_co_ma": "Không có mã", "hop_thu_loi": "Hộp thư lỗi",
    "hop_thu_captcha": "Hộp thư đòi captcha",
    "ma_bi_tu_choi": "Mã bị từ chối", "loi_vpn": "Lỗi VPN", "loi": "Lỗi khác",
}
_khoa = threading.Lock()


def _doc(path, mac_dinh):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return mac_dinh


def _ghi(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


class Kho:
    def __init__(self):
        self.cfg = {"nguon": sheet.SHEET_ID, "tabs": sheet.TABS, "vpn": True, "vpn_vung": "any", **_doc(F_CFG, {})}
        self.vpn = vpn_mod.Vpn(DATA, self.cfg["vpn_vung"])
        self.kq: dict = _doc(F_KQ, {})
        self.accs: list[dict] = []
        self.loi_sheet = ""
        self.chay = {"dang": False, "hien": "", "buoc": "", "xong": 0, "tong": 0, "bat_dau": 0, "nhat_ky": []}
        self.huy = threading.Event()

    def tai_sheet(self):
        try:
            self.accs = sheet.tai_danh_sach(self.cfg["nguon"], self.cfg["tabs"])
            self.loi_sheet = ""
        except Exception as exc:  # noqa: BLE001
            self.loi_sheet = str(exc)[:300]
        return self.accs

    def luu_kq(self, email: str, kq: dict):
        with _khoa:
            self.kq = _doc(F_KQ, self.kq)   # đọc lại file: có thể một cửa sổ khác (dòng lệnh / giao diện) vừa ghi
            cu = self.kq.get(email.lower()) or {}
            if kq.get("ket_qua") in ("loi_vpn", "hop_thu_captcha") and cu.get("ket_qua") not in (None, "", "khong_co_ma"):
                # chưa kiểm tra được gì mới: giữ kết quả cũ
                return
            if not kq.get("cookies") and cu.get("cookies") and kq.get("ket_qua") in ("khong_co_ma", "hop_thu_loi", "hop_thu_captcha", "loi", "loi_vpn"):
                kq["cookies"], kq["cookies_exp"] = cu["cookies"], cu.get("cookies_exp")   # lỗi tạm: giữ phiên cũ
                kq["che_do"] = cu.get("che_do") or "ip_that"   # ...và đường mạng của phiên đó
            if not kq.get("vpn_loc") and cu.get("vpn_loc"):
                kq["vpn_loc"] = cu["vpn_loc"]
            if not kq.get("refresh_token") and cu.get("refresh_token"):
                kq["refresh_token"] = cu["refresh_token"]
            self.kq[email.lower()] = kq
            _ghi(F_KQ, self.kq)

    def hang(self) -> list[dict]:
        """Danh sách cho giao diện / CSV: thông tin sheet + kết quả, KHÔNG kèm cookie / token."""
        out = []
        try:   # file kết quả đổi (lô chạy ở cửa sổ khác): nạp lại để giao diện luôn thấy kết quả mới nhất
            mt = os.path.getmtime(F_KQ)
            if mt != getattr(self, "_mt", 0):
                self.kq, self._mt = _doc(F_KQ, self.kq), mt
        except OSError:
            pass
        for a in self.accs:
            k = self.kq.get(a["email"].lower()) or {}
            hm = k.get("han_muc") or {}
            out.append({
                "email": a["email"], "tab": a["tab"], "lo": a["lo"], "lo_ghi_chu": a["lo_ghi_chu"], "user": a["user"],
                "status": a["status"], "device": a["device"], "ghi_chu": a["ghi_chu"], "hop_thu": a["hop_thu"]["kieu"],
                "link": a["hop_thu"].get("url", ""), "ket_qua": k.get("ket_qua", ""), "nhan": NHAN.get(k.get("ket_qua", ""), ""),
                "chi_tiet": k.get("chi_tiet", ""), "goi": hm.get("goi", ""), "tuan": hm.get("tuan_da_dung"),
                "reset": hm.get("reset", ""), "them_con": hm.get("them_con", ""), "them_da_dung": hm.get("them_da_dung"),
                "trang": k.get("trang", ""), "anh": k.get("anh", ""), "ket_noi": k.get("ket_noi", ""), "luc": k.get("luc"), "co_phien": bool(k.get("cookies")),
                "vpn": " · ".join(x for x in (k.get("vpn_loc"), k.get("vpn_ip")) if x) if k.get("vpn_ip") else
                       ("Không (IP thật)" if k.get("luc") else ""),
            })
        return out

    # ----- chạy lô
    def bat_dau(self, emails: list[str], nghi: int = 15, cho_ma: int = 150) -> bool:
        if self.chay["dang"]:
            return False
        can = {e.lower() for e in emails}
        ds = [a for a in self.accs if a["email"].lower() in can]
        if not ds:
            return False
        self.huy.clear()
        self.chay.update(dang=True, hien="", buoc="", xong=0, tong=len(ds), bat_dau=int(time.time()), nhat_ky=[])
        threading.Thread(target=self._lo, args=(ds, nghi, cho_ma), daemon=True, name="kiem-tra").start()
        return True

    def _lo(self, ds: list[dict], nghi: int, cho_ma: int):
        loi_vpn = khong_kn = 0
        captcha: dict = {}          # kiểu hộp thư -> số lần liên tiếp bị đòi captcha
        try:
            for i, a in enumerate(ds):
                if self.huy.is_set():
                    break
                if khong_kn >= 8:   # nhiều "Không Connected" liền nhau thường là lỗi phía máy / mạng, không phải tài khoản
                    dong = "Dừng lô: 8 tài khoản liên tiếp không Connected - kiểm tra mạng / máy rồi chạy lại"
                    self.chay["nhat_ky"].append(dong)
                    print(dong, flush=True)
                    break
                if loi_vpn >= 3:
                    self.chay["nhat_ky"].append("Dừng lô: Touch VPN không bật được 3 lần liên tiếp")
                    print("Dừng lô: Touch VPN không bật được 3 lần liên tiếp", flush=True)
                    break
                kieu = a["hop_thu"]["kieu"]
                if captcha.get(kieu, 0) >= 3:   # trang hộp thư đang chặn: gọi tiếp chỉ bị chặn lâu hơn
                    self.chay["xong"] = i + 1
                    continue
                self.chay.update(hien=a["email"], buoc="Mở Chrome…")
                cu = self.kq.get(a["email"].lower()) or {}

                def bao(s, _e=a["email"]):
                    self.chay["buoc"] = s
                    print(f"  [{_e}] {s}", flush=True)
                print(f"[{i + 1}/{len(ds)}] {a['email']} ({a['hop_thu']['kieu']})", flush=True)
                self.vpn.vung = self.cfg.get("vpn_vung") or "any"
                kq = muse.KiemTra(dict(a, hop_thu=dict(a["hop_thu"])), DATA, cu, bao, self.huy, cho_ma,
                                  vpn=self.vpn if self.cfg.get("vpn") else None).chay()
                loi_vpn = loi_vpn + 1 if kq.get("ket_qua") == "loi_vpn" else 0
                khong_kn = khong_kn + 1 if kq.get("ket_qua") == "khong_connected" else 0
                captcha[kieu] = captcha.get(kieu, 0) + 1 if kq.get("ket_qua") == "hop_thu_captcha" else 0
                if self.huy.is_set() and kq.get("chi_tiet") == "Đã dừng":
                    break
                self.luu_kq(a["email"], kq)
                hm = kq.get("han_muc") or {}
                dong = f"{a['email']}: {NHAN.get(kq['ket_qua'], kq['ket_qua'])}"
                if hm.get("co"):
                    dong += f" · {hm.get('goi') or ''} · tuần {hm.get('tuan_da_dung', '?')}%"
                if kq.get("chi_tiet"):
                    dong += f" · {kq['chi_tiet']}"
                print("  => " + dong, flush=True)
                self.chay["nhat_ky"] = (self.chay["nhat_ky"] + [dong])[-200:]
                self.chay["xong"] = i + 1
                if captcha[kieu] == 3:
                    con = sum(x["hop_thu"]["kieu"] == kieu for x in ds[i + 1:])
                    dong = f"Hộp thư {kieu} đòi captcha 3 lần liền: bỏ qua {con} tài khoản cùng loại, chạy lại sau"
                    self.chay["nhat_ky"].append(dong)
                    print(dong, flush=True)
                if i + 1 < len(ds):
                    self.chay["buoc"] = f"Nghỉ {nghi} giây trước tài khoản kế…"
                    self.huy.wait(max(0, nghi))
        finally:
            self.chay.update(dang=False, hien="", buoc="Đã dừng" if self.huy.is_set() else "Xong")

    def csv(self) -> str:
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["Email", "Tab", "Lô", "User", "Trạng thái (sheet)", "Device", "Ghi chú (sheet)", "Hộp thư", "Kết quả",
                    "Gói", "% tuần đã dùng", "Reset", "Credit thêm còn", "Chi tiết", "VPN", "Kiểm tra lúc"])
        for h in self.hang():
            luc = time.strftime("%Y-%m-%d %H:%M", time.localtime(h["luc"])) if h["luc"] else ""
            w.writerow([h["email"], h["tab"], h["lo"], h["user"], h["status"], h["device"], h["ghi_chu"], h["hop_thu"],
                        h["nhan"], h["goi"], "" if h["tuan"] is None else h["tuan"], h["reset"], h["them_con"],
                        h["chi_tiet"], h["vpn"], luc])
        return buf.getvalue()


KHO = Kho()


# ---------------------------------------------------------------- giao diện web
class H(BaseHTTPRequestHandler):
    def log_message(self, *a):  # noqa: D401
        pass

    def _tra(self, code: int, body: bytes, ctype: str, them: dict | None = None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (them or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code: int = 200):
        self._tra(code, json.dumps(obj, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def _cuc_bo(self) -> bool:
        """Chỉ nhận yêu cầu từ chính trang này (chặn trang web khác gọi vào cổng local)."""
        host = (self.headers.get("Host") or "").split(":")[0]
        org = self.headers.get("Origin")
        return host in ("127.0.0.1", "localhost") and (not org or urllib.parse.urlsplit(org).hostname in ("127.0.0.1", "localhost"))

    def do_GET(self):
        if not self._cuc_bo():
            return self._json({"loi": "chỉ dùng trên máy này"}, 403)
        p = urllib.parse.urlsplit(self.path).path
        if p == "/":
            with open(os.path.join(HERE, "giao-dien.html"), "rb") as f:
                return self._tra(200, f.read(), "text/html; charset=utf-8")
        if p == "/api/state":
            return self._json({"hang": KHO.hang(), "chay": KHO.chay, "loi_sheet": KHO.loi_sheet, "cfg": KHO.cfg, "nhan": NHAN,
                               "vpn": {**KHO.vpn.thong_tin(), "vung": vpn_mod.NHAN_VUNG}})
        if p == "/api/csv":
            return self._tra(200, ("﻿" + KHO.csv()).encode("utf-8"), "text/csv; charset=utf-8",
                             {"Content-Disposition": 'attachment; filename="ket-qua-tai-khoan-muse.csv"'})
        if p.startswith("/anh/"):
            ten = os.path.basename(urllib.parse.unquote(p[5:]))
            f = os.path.join(DATA, "anh", ten)
            if ten.endswith(".png") and os.path.isfile(f):
                with open(f, "rb") as fh:
                    return self._tra(200, fh.read(), "image/png")
        self._json({"loi": "không có"}, 404)

    def do_POST(self):
        if not self._cuc_bo():
            return self._json({"loi": "chỉ dùng trên máy này"}, 403)
        n = int(self.headers.get("Content-Length") or 0)
        try:
            d = json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            d = {}
        p = urllib.parse.urlsplit(self.path).path
        if p == "/api/tai-lai":
            if d.get("nguon"):
                KHO.cfg["nguon"] = str(d["nguon"]).strip()
                KHO.cfg["tabs"] = [t.strip() for t in str(d.get("tabs") or "").split(",") if t.strip()] or sheet.TABS
                _ghi(F_CFG, KHO.cfg)
            KHO.tai_sheet()
            return self._json({"ok": not KHO.loi_sheet, "loi": KHO.loi_sheet, "so": len(KHO.accs)})
        if p == "/api/vpn":
            if "bat" in d:
                KHO.cfg["vpn"] = bool(d["bat"])
            if d.get("vung") in vpn_mod.VUNG:
                KHO.cfg["vpn_vung"] = d["vung"]
            _ghi(F_CFG, KHO.cfg)
            if d.get("cai"):
                try:
                    KHO.vpn.cai_tien_ich()
                    KHO.vpn.trinh_duyet()
                except Exception as exc:  # noqa: BLE001
                    return self._json({"ok": False, "loi": str(exc)[:300]})
            return self._json({"ok": True})
        if p == "/api/chay":
            ok = KHO.bat_dau(list(d.get("emails") or []), int(d.get("nghi") or 15), int(d.get("cho_ma") or 150))
            return self._json({"ok": ok, "loi": "" if ok else "Đang chạy lô khác, hoặc chưa chọn tài khoản nào"})
        if p == "/api/dung":
            KHO.huy.set()
            return self._json({"ok": True})
        self._json({"loi": "không có"}, 404)


def thong_ke():
    from collections import Counter
    accs = KHO.accs
    print(f"{len(accs)} tài khoản")
    for ten, khoa in (("Tab / lô", lambda a: f"{a['tab']} · {a['lo']}"), ("Hộp thư", lambda a: a["hop_thu"]["kieu"]),
                      ("Trạng thái (sheet)", lambda a: a["status"] or "(trống)"), ("User", lambda a: a["user"] or "(trống)")):
        print(f"\n{ten}:")
        for k, v in Counter(map(khoa, accs)).most_common():
            print(f"  {v:4d}  {k}")
    kq = Counter(NHAN.get((KHO.kq.get(a["email"].lower()) or {}).get("ket_qua", ""), "(chưa kiểm tra)") for a in accs)
    print("\nKết quả đã có:")
    for k, v in kq.most_common():
        print(f"  {v:4d}  {k}")


def main():
    ap = argparse.ArgumentParser(description="Kiểm tra tài khoản Muse từ Google Sheet")
    ap.add_argument("--nguon", help="link / id Google Sheet, hoặc file .csv")
    ap.add_argument("--tabs", help="tên các tab, cách nhau dấu phẩy (hoặc gid:123)")
    ap.add_argument("--thong-ke", action="store_true")
    ap.add_argument("--chay", action="store_true", help="chạy ngay trong cửa sổ lệnh, không mở giao diện")
    ap.add_argument("--trang-thai", help='lọc theo cột trạng thái của sheet, vd "chưa dùng"')
    ap.add_argument("--user", help="lọc theo user")
    ap.add_argument("--lo", help="lọc theo tên lô (chứa chuỗi này)")
    ap.add_argument("--hop-thu", help="lọc theo kiểu hộp thư: worker, tempmail, outlook, generator")
    ap.add_argument("--email", help="chỉ các email này (cách nhau dấu phẩy)")
    ap.add_argument("--gioi-han", type=int, default=0, help="tối đa bao nhiêu tài khoản")
    ap.add_argument("--kiem-lai", action="store_true", help="kiểm cả tài khoản đã có kết quả")
    ap.add_argument("--nghi", type=int, default=15, help="nghỉ giữa 2 tài khoản (giây)")
    ap.add_argument("--cho-ma", type=int, default=150, help="đợi thư mã tối đa (giây)")
    ap.add_argument("--vpn", choices=["us", "eu", "any", "best", "tat"],
                    help="Touch VPN: vùng, hoặc 'tat' để dùng IP thật của máy (mặc định: any = ngẫu nhiên mọi nước)")
    ap.add_argument("--csv", help="xuất kết quả ra file CSV rồi thoát")
    ap.add_argument("--cong", type=int, default=PORT)
    ap.add_argument("--khong-mo", action="store_true", help="không tự mở trình duyệt")
    a = ap.parse_args()
    if a.nguon:
        KHO.cfg["nguon"] = a.nguon
    if a.tabs:
        KHO.cfg["tabs"] = [t.strip() for t in a.tabs.split(",") if t.strip()]
    if a.vpn:
        KHO.cfg["vpn"] = a.vpn != "tat"
        if a.vpn != "tat":
            KHO.cfg["vpn_vung"] = a.vpn
    KHO.tai_sheet()
    if KHO.loi_sheet:
        print("LỖI đọc sheet:", KHO.loi_sheet)
    if a.thong_ke:
        return thong_ke()
    if a.csv:
        with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
            f.write(KHO.csv())
        return print("Đã ghi", a.csv)
    if a.chay:
        kd = sheet.khong_dau
        ds = KHO.accs
        if a.email:
            can = {e.strip().lower() for e in a.email.split(",")}
            ds = [x for x in ds if x["email"].lower() in can]
        if a.trang_thai:
            ds = [x for x in ds if kd(x["status"]) == kd(a.trang_thai)]
        if a.user:
            ds = [x for x in ds if kd(x["user"]) == kd(a.user)]
        if a.lo:
            ds = [x for x in ds if kd(a.lo) in kd(x["lo"])]
        if a.hop_thu:
            ds = [x for x in ds if x["hop_thu"]["kieu"] == a.hop_thu]
        if not a.kiem_lai and not a.email:
            ds = [x for x in ds if not (KHO.kq.get(x["email"].lower()) or {}).get("ket_qua")]
        if a.gioi_han:
            ds = ds[:a.gioi_han]
        if not ds:
            return print("Không có tài khoản nào khớp bộ lọc.")
        print(f"Kiểm tra {len(ds)} tài khoản (Ctrl+C để dừng)…")
        KHO.bat_dau([x["email"] for x in ds], a.nghi, a.cho_ma)
        try:
            while KHO.chay["dang"]:
                time.sleep(1)
        except KeyboardInterrupt:
            KHO.huy.set()
            print("Đang dừng…")
            while KHO.chay["dang"]:
                time.sleep(1)
        return print("Kết quả lưu ở", F_KQ)
    srv = ThreadingHTTPServer(("127.0.0.1", a.cong), H)
    url = f"http://127.0.0.1:{a.cong}/"
    print(f"Kiểm tra tài khoản Muse: {url}   (đóng cửa sổ này để tắt)")
    if not a.khong_mo:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        KHO.huy.set()


if __name__ == "__main__":
    main()
