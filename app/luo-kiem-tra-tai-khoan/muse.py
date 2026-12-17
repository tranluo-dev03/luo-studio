"""Kiểm tra MỘT tài khoản Muse: đăng nhập bằng mã gửi về hộp thư -> đọc Settings > Usage -> phân loại.

Mỗi lần kiểm tra mở một Chrome riêng với hồ sơ TRỐNG (không đụng Chrome thường, không đụng LUO Studio), xong thì đóng
và xoá hồ sơ. Cookie đăng nhập được trả về để lần sau kiểm tra lại không cần xin mã nữa.

Kết quả (trường "ket_qua"):
  dung_duoc          đăng nhập được, Muse hiện "Connected", còn hạn mức tuần
  het_han_muc        đăng nhập được nhưng hạn mức tuần đã 100% (xem "reset")
  khong_ro_han_muc   đăng nhập được nhưng không đọc được bảng Usage (xem "trang", ảnh chụp)
  bat_tao_tai_khoan  Muse đòi tạo tài khoản mới (tài khoản đã bị xoá)
  khong_connected    đăng nhập được nhưng Muse không hiện "Connected" (đang Connecting / Disconnected...)
  check_human        Muse bắt "Confirm you're human" (kiểm tra người thật / captcha)
  hoi_tai_khoan_meta Muse hỏi "Continue with your Meta Account" (chưa vào được Muse)
  bat_verify         Muse bắt xác minh danh tính / bảo mật khác
  something_went_wrong  trang Muse báo "Something went wrong" dù đã tải lại
  whitelist          Muse báo chưa được cấp quyền / danh sách chờ
  bi_disconnect      Muse đã ngắt tài khoản ("Muse is disconnected... submit a ticket"), VM bị DISABLED
  bi_khoa            Muse báo tài khoản bị khoá / vô hiệu
  khong_co_ma        đã yêu cầu mã nhưng hộp thư không nhận được thư mới
  hop_thu_captcha    trang hộp thư đòi captcha (generator.email) - tài khoản chưa được kiểm tra
  hop_thu_loi        không đọc được hộp thư (token Outlook hết hạn, trang hộp thư lỗi, thiếu link)
  ma_bi_tu_choi      Muse từ chối mã 2 lần
  loi_vpn            Touch VPN không bật được nên KHÔNG mở Muse (tài khoản chưa được kiểm tra)
  loi                lỗi khác (xem "chi_tiet", "trang", ảnh chụp)
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import socket
import subprocess
import threading
import time
import uuid

import requests
import websocket

import hop_thu
from vpn import VpnLoi

SITE = "https://muse.ai/"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
CAN_CO = ("hatch_sess", "hatch_native_auth_device")


# Muse không kết nối VM khi trang bị coi là "đang ẩn" (cửa sổ bị cửa sổ khác che, thu nhỏ, màn hình tự tắt): trang trắng,
# không bao giờ hiện Connected. Các cờ này + _luon_hien() giữ trang luôn ở trạng thái đang xem.
CO_LUON_HIEN = ["--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding",
                "--disable-background-timer-throttling"]
TAT_TINH_NANG = ["CalculateNativeWinOcclusion"]


def _gop_tinh_nang(args: list[str]) -> list[str]:
    """Chrome chỉ nhận --disable-features cuối cùng: gộp mọi cờ (kể cả của Touch VPN) thành một."""
    ds, khac = list(TAT_TINH_NANG), []
    for a in args:
        if a.startswith("--disable-features="):
            ds += a.split("=", 1)[1].split(",")
        else:
            khac.append(a)
    return khac[:1] + ["--disable-features=" + ",".join(dict.fromkeys(ds))] + khac[1:]


# ---------------------------------------------------------------- CDP tối giản
class CDP:
    def __init__(self, ws_url: str, timeout: float = 30):
        self.ws = websocket.create_connection(ws_url, timeout=timeout, max_size=64 << 20)
        self._id, self._lock = 0, threading.Lock()

    def send(self, method: str, params: dict | None = None, timeout: float = 20) -> dict:
        with self._lock:
            self._id += 1
            mid = self._id
            self.ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
            het = time.time() + timeout
            while time.time() < het:
                self.ws.settimeout(max(0.5, het - time.time()))
                try:
                    msg = json.loads(self.ws.recv())
                except websocket.WebSocketTimeoutException:
                    continue
                if msg.get("id") == mid:
                    if "error" in msg:
                        raise RuntimeError(f"{method}: {msg['error']}")
                    return msg.get("result") or {}
            raise TimeoutError(f"CDP {method} quá giờ")

    def js(self, expr: str, timeout: float = 15, cho: bool = False):
        r = self.send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": cho}, timeout)
        if "exceptionDetails" in r:
            raise RuntimeError("JS: " + str(r["exceptionDetails"].get("text"))[:200])
        return (r.get("result") or {}).get("value")

    def close(self):
        try:
            self.ws.close()
        except Exception:  # noqa: BLE001
            pass


def tim_chrome() -> str:
    env = os.environ.get("LUO_CHROME", "").strip()
    if env and os.path.isfile(env):
        return env
    if os.name == "nt":
        for root in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)"), os.environ.get("LOCALAPPDATA")):
            for rel in (("Google", "Chrome", "Application", "chrome.exe"), ("Microsoft", "Edge", "Application", "msedge.exe")):
                p = os.path.join(root or "", *rel)
                if os.path.isfile(p):
                    return p
    else:
        for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
            w = n if os.path.isfile(n) else shutil.which(n)
            if w:
                return w
    raise RuntimeError("Không tìm thấy Chrome / Edge. Cài Google Chrome hoặc đặt biến LUO_CHROME=đường dẫn chrome.exe")


class Chrome:
    def __init__(self, ho_so: str, url: str = "about:blank", exe: str | None = None, them: list[str] | None = None):
        self.ho_so = ho_so
        shutil.rmtree(ho_so, ignore_errors=True)
        os.makedirs(ho_so, exist_ok=True)
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        self.port = s.getsockname()[1]
        s.close()
        exe = exe or tim_chrome()
        args = [exe, f"--remote-debugging-port={self.port}", "--remote-allow-origins=*", f"--user-data-dir={ho_so}",
                "--no-first-run", "--no-default-browser-check", "--disable-sync", "--window-size=1180,860"] \
            + CO_LUON_HIEN + list(them or []) + ["--new-window", url]
        args = _gop_tinh_nang(args)
        if os.name != "nt" and not exe.startswith("/opt/google/"):
            args.insert(1, "--no-sandbox")
        self.proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                     creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
        self.bro, loi = None, None
        for _ in range(60):
            if self.proc.poll() is not None:
                raise RuntimeError("Chrome thoát ngay khi mở")
            try:
                v = requests.get(f"http://127.0.0.1:{self.port}/json/version", timeout=2).json()
                self.bro = CDP(v["webSocketDebuggerUrl"])
                break
            except Exception as exc:  # noqa: BLE001
                loi = exc
                time.sleep(0.5)
        if not self.bro:
            self.dong()
            raise RuntimeError(f"Không kết nối được Chrome: {loi}")

    def _tabs(self) -> list[dict]:
        return [t for t in requests.get(f"http://127.0.0.1:{self.port}/json/list", timeout=5).json() if t.get("type") == "page"]

    def trang_muse(self) -> CDP:
        tabs = self._tabs()
        t = next((x for x in tabs if "muse.ai" in x.get("url", "")), None) or (tabs[0] if tabs else None)
        if not t:
            raise RuntimeError("Không thấy tab muse.ai")
        return CDP(t["webSocketDebuggerUrl"])

    def mo_tab(self, url: str) -> tuple[str, CDP]:
        tid = self.bro.send("Target.createTarget", {"url": url, "background": True})["targetId"]
        for _ in range(20):
            t = next((x for x in self._tabs() if x["id"] == tid), None)
            if t:
                return tid, CDP(t["webSocketDebuggerUrl"])
            time.sleep(0.3)
        raise RuntimeError("Không mở được tab mới")

    def mo_muse(self) -> CDP:
        """Mở muse.ai ở tab mới (đưa lên trước) rồi đóng các tab khác (tab trống, tab chào của tiện ích)."""
        cu = [t["id"] for t in self._tabs()]
        tid, page = self.mo_tab(SITE)
        try:
            self.bro.send("Target.activateTarget", {"targetId": tid})
        except Exception:  # noqa: BLE001
            pass
        for t in cu:
            self.dong_tab(t)
        self._luon_hien(page)
        return page

    @staticmethod
    def _luon_hien(page: "CDP"):
        """Trang luôn tự thấy mình đang được xem (có hiệu lực chừng nào kết nối CDP này còn mở)."""
        for lenh, tham_so in (("Page.enable", {}), ("Emulation.setFocusEmulationEnabled", {"enabled": True}),
                              ("Page.setWebLifecycleState", {"state": "active"})):
            try:
                page.send(lenh, tham_so)
            except Exception:  # noqa: BLE001
                pass

    def dong_tab(self, tid: str):
        try:
            self.bro.send("Target.closeTarget", {"targetId": tid}, timeout=5)
        except Exception:  # noqa: BLE001
            pass

    def cookie(self) -> tuple[dict, dict]:
        ck, exp = {}, {}
        for c in self.bro.send("Storage.getCookies", {}).get("cookies") or []:
            if not str(c.get("domain", "")).lstrip(".").endswith("muse.ai") or not c.get("name"):
                continue
            ck[c["name"]] = c.get("value", "")
            try:
                e = int(float(c.get("expires", -1)))
            except (TypeError, ValueError):
                e = -1
            if e > 0:
                exp[c["name"]] = e
        return ck, exp

    def nap_cookie(self, ck: dict, exp: dict | None):
        now, ps = time.time(), []
        for name, value in (ck or {}).items():
            if not value:
                continue
            e = (exp or {}).get(name)
            p = {"name": name, "value": value, "path": "/", "secure": True,
                 "expires": float(e) if e and float(e) > now + 3600 else now + 7 * 86400}
            if name.startswith("__Host-"):
                p["url"] = SITE
            else:
                p["domain"] = ".muse.ai"
            ps.append(p)
        self.bro.send("Storage.setCookies", {"cookies": ps})

    def song(self) -> bool:
        return self.proc.poll() is None

    def dong(self):
        try:
            if self.bro:
                self.bro.send("Browser.close", {}, timeout=5)
                self.bro.close()
        except Exception:  # noqa: BLE001
            pass
        try:
            self.proc.wait(timeout=8)
        except Exception:  # noqa: BLE001
            try:
                self.proc.kill()
                self.proc.wait(timeout=5)
            except Exception:  # noqa: BLE001
                pass
        for _ in range(8):
            shutil.rmtree(self.ho_so, ignore_errors=True)
            if not os.path.exists(self.ho_so):
                break
            time.sleep(0.7)


# ---------------------------------------------------------------- phiên Muse
# Hỏi /api/session NGAY TRONG TRANG muse.ai: yêu cầu đi theo đường mạng của trình duyệt (qua Touch VPN nếu bật).
# Không gọi từ Python, vì như vậy Muse sẽ thấy IP thật của máy kèm cookie tài khoản.
JS_PHIEN = ("fetch('/api/session', {credentials: 'include', headers: {Accept: 'application/json'}})"
            ".then(async r => ({code: r.status, j: await r.json().catch(() => ({}))})).catch(() => ({code: 0, j: {}}))")


def phien(page: "CDP") -> tuple[int, dict]:
    try:
        r = page.js(JS_PHIEN, timeout=20, cho=True) or {}
    except Exception:  # noqa: BLE001  (trang đang chuyển)
        return 0, {}
    j = r.get("j")
    return int(r.get("code") or 0), (j if isinstance(j, dict) else {})


# ---------------------------------------------------------------- JS trên trang Muse
_VIS = "const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && !e.disabled; };"
_LAB = ("const lab = i => (i.name || '') + ' ' + (i.id || '') + ' ' + (i.placeholder || '') + ' ' + (i.getAttribute('aria-label') || '')"
        " + ' ' + ((i.labels && i.labels[0] && i.labels[0].textContent) || '');")
JS_O_EMAIL = f"(() => {{ {_VIS} {_LAB} const el = [...document.querySelectorAll('input')].filter(vis).find(i => i.type === 'email' || /email/i.test(lab(i))); if (!el) return false; el.focus(); if (el.select) el.select(); return true; }})()"
JS_SAN_SANG = f"(() => {{ if (document.readyState !== 'complete') return false; {_VIS} {_LAB} const el = [...document.querySelectorAll('input')].filter(vis).find(i => i.type === 'email' || /email/i.test(lab(i))); if (!el) return false; return Object.keys(el).some(k => k.startsWith('__reactProps') || k.startsWith('__reactFiber')); }})()"
JS_GIA_TRI_EMAIL = f"(() => {{ {_VIS} {_LAB} const el = [...document.querySelectorAll('input')].filter(vis).find(i => i.type === 'email' || /email/i.test(lab(i))); return el ? el.value : null; }})()"
JS_GUI = f"""(() => {{ {_VIS} const a = document.activeElement, f = a && a.form;
  let b = f && [...f.querySelectorAll('button')].find(x => vis(x) && (x.type === 'submit' || /continue|next|verify|log ?in|submit/i.test(x.textContent)));
  if (!b) b = [...document.querySelectorAll('button')].find(x => vis(x) && /^(continue|next|verify|submit|log in)$/i.test(x.textContent.trim()));
  if (b) {{ b.click(); return true; }} if (f && f.requestSubmit) {{ f.requestSubmit(); return true; }} return false; }})()"""
JS_O_MA = f"""(() => {{ {_VIS} {_LAB}
  const ins = [...document.querySelectorAll('input')].filter(vis).filter(i => i.type !== 'hidden' && i.type !== 'email' && !/email/i.test(lab(i)));
  const one = ins.filter(i => i.maxLength === 1); if (one.length >= 4) {{ one[0].focus(); return 'multi'; }}
  const el = ins.find(i => i.autocomplete === 'one-time-code' || i.inputMode === 'numeric' || i.maxLength === 6 || /code|otp|verif/i.test(lab(i)));
  if (!el) return ''; el.focus(); if (el.select) el.select(); return 'single'; }})()"""
JS_QUA_EMAIL = f"""(() => {{ {_VIS} {_LAB} const ins = [...document.querySelectorAll('input')].filter(vis);
  if (ins.filter(i => i.maxLength === 1).length >= 4) return true;
  if (ins.some(i => i.autocomplete === 'one-time-code' || (/code|otp|verif/i.test(lab(i)) && !/email/i.test(lab(i))))) return true;
  return !ins.some(i => i.type === 'email' || /email/i.test(lab(i))); }})()"""
JS_MA_SAI = f"""(() => {{ {_VIS} const bad = /incorrect|invalid|wrong|expired|didn.?t match|doesn.?t match|not valid|not correct/i;
  const al = [...document.querySelectorAll('[role=alert],[aria-live]')].map(e => e.innerText || '').join(' ');
  if (bad.test(al)) return al.trim().slice(0, 100);
  const code = [...document.querySelectorAll('input')].filter(vis).find(i => i.autocomplete === 'one-time-code' || i.maxLength === 6 || i.maxLength === 1);
  if (!code) return ''; const c = code.closest('form') || (code.parentElement && code.parentElement.parentElement && code.parentElement.parentElement.parentElement);
  const t = (c && c.innerText) || ''; return bad.test(t) ? t.trim().slice(0, 100) : ''; }})()"""
JS_CHU = "(document.body && document.body.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 1500)"

_NHIN = "const visible = e => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';"
_TAM = "if (!b) return null; const r = b.getBoundingClientRect(); return JSON.stringify({x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2)});"
_NHAN = json.dumps(["Settings", "設定", "设置", "Cài đặt"])
JS_NUT_SETTINGS = f"""(() => {{ {_NHIN} const labels = {_NHAN};
  const b = [...document.querySelectorAll('[data-testid="hatch-dock-more"]')].find(visible)
    || [...document.querySelectorAll('button,[role=button]')].find(e => visible(e) && labels.includes((e.getAttribute('aria-label') || '').trim()));
  {_TAM} }})()"""
JS_MUC_SETTINGS = f"""(() => {{ {_NHIN} const labels = {_NHAN}; const exact = e => labels.includes((e.textContent || '').trim());
  const b = [...document.querySelectorAll('[role=menuitem]')].find(e => visible(e) && (exact(e) || [...e.querySelectorAll('span,div')].some(exact)))
    || [...document.querySelectorAll('[role=menu] button,[role=menu] span,[role=menu] div')].find(e => visible(e) && exact(e))
    || [...document.querySelectorAll('div,span,li,button')].filter(e => visible(e) && exact(e) && e.getAttribute('aria-label') !== 'Settings' && e.children.length <= 3).pop();
  {_TAM} }})()"""
JS_HOP_THOAI = "(() => { const d = [...document.querySelectorAll('[role=dialog],[aria-modal=true]')].find(e => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden'); return d ? (d.innerText || '') : ''; })()"

# Dấu hiệu trên trang khi KHÔNG vào được (thứ tự = độ ưu tiên). Thêm mẫu mới ở đây khi gặp trường hợp lạ.
DAU_HIEU = (
    ("bi_disconnect", r"muse is disconnected|we disconnected muse"),
    ("check_human", r"confirm you.{0,3}re human|verify you.{0,3}re human|are you a robot|captcha"),
    ("bi_khoa", r"account (has been |is |was )?(disabled|suspended|banned|locked|deactivated)|no longer (available|active)"),
    ("whitelist", r"waitlist|wait list|not (yet )?available (in|to|for) your|isn.?t available (in|to|for)|request access|not eligible"),
    ("hoi_tai_khoan_meta", r"continue with your meta account|we found a meta account"),
    ("bat_tao_tai_khoan", r"create (your|a new) (meta )?account|finish (setting up|creating)|your birthday|date of birth|choose a (user)?name"),
    ("bat_verify", r"confirm (it.?s you|your identity)|verify (it.?s you|your identity|your account)|security check|unusual activity|suspicious|check your (phone|notifications)|upload (a |your )?(photo|id)|confirm your meta account|go to your authenticator app|two-factor"),
    ("something_went_wrong", r"something went wrong|try again later"),
)
# Câu giải thích ngắn cho từng loại (hiện ở cột chi tiết)
GIAI_THICH = {
    "hop_thu_captcha": "Trang hộp thư đòi captcha nên không đọc được mã - tài khoản CHƯA được kiểm tra",
    "bi_disconnect": "Muse đã ngắt tài khoản (Muse is disconnected), phải gửi ticket mới nối lại được",
    "check_human": "Muse bắt xác minh người thật (Confirm you're human), phải tự mở và xác minh bằng tay",
    "bi_khoa": "Muse báo tài khoản bị khoá / vô hiệu",
    "whitelist": "Tài khoản bị đưa vào danh sách chờ (waitlist), chưa được dùng Muse",
    "hoi_tai_khoan_meta": "Muse báo email đã có Meta Account, chờ bấm chọn dùng tài khoản cũ hay tạo mới (phải tự vào chọn)",
    "bat_tao_tai_khoan": "Muse đòi tạo tài khoản mới (tài khoản cũ đã bị xoá)",
    "bat_verify": "Muse bắt xác minh danh tính / bảo mật",
    "something_went_wrong": "Muse báo 'Something went wrong' (đã tải lại nhiều lần vẫn lỗi)",
}

# Trạng thái kết nối của Muse ở khung bên phải (dưới tên "Muse"): chữ "Connected" đứng riêng một dòng
JS_KET_NOI = r"""(() => { const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  let khac = '';
  for (const e of document.querySelectorAll('span,div,p')) { if (e.children.length) continue;
    const t = (e.innerText || '').trim(); if (!t || t.length > 40 || !vis(e)) continue;
    if (t === 'Connected') return 'Connected';
    if (/^(connecting|reconnecting|disconnected|offline|not connected|starting|waking|unable to connect)/i.test(t)) khac = t; }
  return khac ? '~' + khac : ''; })()"""


def phan_loai_trang(chu: str) -> str:
    for ten, mau in DAU_HIEU:
        if re.search(mau, chu or "", re.I):
            return ten
    return ""


def doc_han_muc(txt: str) -> dict:
    lines = [ln.strip() for ln in (txt or "").split("\n") if ln.strip()]
    out: dict = {"raw": "\n".join(lines[:40])}
    for ln in lines:
        if re.match(r"^(.+?)\s*plan$", ln, re.I):
            out["goi"] = ln
            break
    m = re.search(r"Weekly limit resets? on (.+)", txt or "")
    if m:
        out["reset"] = m.group(1).strip()
    m = re.search(r"(\d+)%\s*used", txt or "")
    if m:
        out["tuan_da_dung"] = int(m.group(1))
    m = re.search(r"(\d+)%\s*used\s*\(([^)]+)\)", txt or "")
    if m:
        out["them_da_dung"] = int(m.group(1))
        out["them_con"] = m.group(2).strip()
    out["co"] = bool(out.get("goi") or "tuan_da_dung" in out)
    return out


# ---------------------------------------------------------------- kiểm tra một tài khoản
class KiemTra:
    def __init__(self, acc: dict, thu_muc: str, cu: dict | None = None, bao=None, huy: threading.Event | None = None,
                 cho_ma: int = 150, giu_cua_so: bool = False, vpn=None):
        self.acc, self.thu_muc, self.cu = acc, thu_muc, cu or {}
        self.bao = bao or (lambda s: None)
        self.huy = huy or threading.Event()
        self.cho_ma, self.giu, self.vpn = cho_ma, giu_cua_so, vpn
        self.ch: Chrome | None = None
        self.kq: dict = {"email": acc["email"], "luc": int(time.time())}
        if self.cu.get("refresh_token") and acc["hop_thu"].get("kieu") == "outlook":
            acc["hop_thu"]["refresh_token"] = self.cu["refresh_token"]   # Microsoft đã cấp token mới ở lần trước

    # ----- tiện ích
    def _ket(self, ket_qua: str, chi_tiet: str = "", page: CDP | None = None, chup: bool = True) -> dict:
        self.kq.update(ket_qua=ket_qua, chi_tiet=GIAI_THICH.get(ket_qua) or chi_tiet)
        if page is not None:
            try:
                self.kq["trang"] = (page.js(JS_CHU) or "")[:600]
                if ket_qua == "loi" and self.kq["trang"]:   # lỗi chưa có tên: ghi luôn chữ Muse đang hiện
                    self.kq["chi_tiet"] = f"{chi_tiet}. Trang Muse hiện: \"{self.kq['trang'][:140]}\""
                if chup:
                    png = page.send("Page.captureScreenshot", {"format": "png"}, timeout=20).get("data")
                    if png:
                        os.makedirs(os.path.join(self.thu_muc, "anh"), exist_ok=True)
                        ten = re.sub(r"[^A-Za-z0-9@._-]", "_", self.acc["email"]) + ".png"
                        with open(os.path.join(self.thu_muc, "anh", ten), "wb") as f:
                            f.write(base64.b64decode(png))
                        self.kq["anh"] = ten
            except Exception:  # noqa: BLE001
                pass
        return self.kq

    def _cho(self, page: CDP, expr: str, timeout: float, nhip: float = 0.8):
        het = time.time() + timeout
        while time.time() < het and not self.huy.is_set():
            try:
                v = page.js(expr)
                if v:
                    return v
            except Exception:  # noqa: BLE001
                pass
            time.sleep(nhip)
        return None

    def _go(self, page: CDP, text: str):
        page.send("Input.insertText", {"text": text})

    def _enter(self, page: CDP):
        for t in ("keyDown", "keyUp"):
            page.send("Input.dispatchKeyEvent", {"type": t, "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13,
                                                 **({"text": "\r"} if t == "keyDown" else {})})

    def _bam(self, page: CDP, expr: str, timeout: float = 8) -> bool:
        raw = self._cho(page, expr, timeout, 0.2)
        if not (isinstance(raw, str) and raw.startswith("{")):
            return False
        pt = json.loads(raw)
        for t in ("mousePressed", "mouseReleased"):
            page.send("Input.dispatchMouseEvent", {"type": t, "x": pt["x"], "y": pt["y"], "button": "left", "clickCount": 1})
        return True

    def _qua_trang_loi(self, page: CDP, lan: int = 3) -> bool:
        """Muse đôi khi trả trang "Something went wrong / Try again" (hay gặp khi đi qua VPN): tải lại vài lần.
        Trả True nếu trang đã hết lỗi."""
        for i in range(lan):
            time.sleep(2)
            try:
                chu = page.js(JS_CHU) or ""
            except Exception:  # noqa: BLE001
                chu = ""
            if not re.search(r"something went wrong|try again later|this site can.?t be reached|ERR_", chu, re.I):
                return True
            self.bao(f"Muse báo lỗi trang, tải lại… (lần {i + 1}/{lan})")
            try:
                page.send("Page.navigate", {"url": SITE})
            except Exception:  # noqa: BLE001
                pass
            self._cho(page, "document.readyState === 'complete'", 40)
            time.sleep(3)
        return False

    def _doc_trang(self, url: str) -> str:
        """Mở link hộp thư trong một tab phụ của Chrome đang kiểm tra, trả chữ trên trang."""
        tid, tab = self.ch.mo_tab(url)
        try:
            self._cho(tab, "document.readyState === 'complete'", 25)
            time.sleep(2.5)
            return tab.js("(document.body && document.body.innerText || '').slice(0, 20000)") or ""
        finally:
            tab.close()
            self.ch.dong_tab(tid)

    def _luu_token(self, rt: str):
        self.kq["refresh_token"] = rt

    # ----- các bước
    def chay(self) -> dict:
        ho_so = os.path.join(self.thu_muc, "ho-so", uuid.uuid4().hex[:12])
        page = None
        try:
            ck, exp = self.cu.get("cookies") or {}, self.cu.get("cookies_exp") or {}
            # Phiên đã lưu chỉ dùng lại khi cùng đường mạng với lúc đăng nhập (cùng bật VPN hoặc cùng IP thật):
            # mang cookie sang IP khác thì Muse trả trang "Something went wrong".
            che_do = "vpn" if self.vpn else "ip_that"
            co_cu = all(ck.get(n) for n in CAN_CO) and (self.cu.get("che_do") or "ip_that") == che_do
            self.kq["che_do"] = che_do
            if self.vpn:
                self.ch = Chrome(ho_so, "about:blank", exe=self.vpn.trinh_duyet(self.bao), them=self.vpn.tham_so(self.bao))
                self.bao("Bật Touch VPN…")
                info = self.vpn.ket_noi(self.ch, self.cu.get("vpn_loc") or "")
                self.kq["vpn_ip"], self.kq["vpn_loc"] = info["ip"], info["loc"]
                self.bao(f"Touch VPN: {info['loc']} ({info['ip']})")
            else:
                self.ch = Chrome(ho_so, "about:blank")
            if co_cu:
                self.ch.nap_cookie(ck, exp)
            page = self.ch.mo_muse()
            self._cho(page, "document.readyState === 'complete'", 40)
            self._qua_trang_loi(page)
            con_phien = False
            if co_cu:
                self.bao("Kiểm tra phiên đã lưu…")
                time.sleep(2)
                ma, j = phien(page)
                if ma == 200 and j.get("status") == "assigned":
                    con_phien = True
                    self.kq["phien"], self.kq["vm"] = j.get("status"), j.get("vm_state")
            if not con_phien:
                if co_cu:   # phiên cũ không còn dùng được: bỏ cookie cũ, đăng nhập lại từ đầu
                    self.bao("Phiên đã lưu không còn dùng được, đăng nhập lại…")
                    try:
                        self.ch.bro.send("Storage.clearCookies", {})
                        page.send("Page.navigate", {"url": SITE})
                        self._cho(page, "document.readyState === 'complete'", 40)
                    except Exception:  # noqa: BLE001
                        pass
                r = self._dang_nhap(page)
                if r:
                    return r
            ck, exp = self.ch.cookie()
            self.kq["cookies"], self.kq["cookies_exp"] = ck, exp
            return self._han_muc(page)
        except hop_thu.HopThuCaptcha as exc:
            return self._ket("hop_thu_captcha", str(exc)[:300], page, chup=False)
        except hop_thu.HopThuLoi as exc:
            return self._ket("hop_thu_loi", str(exc)[:300], page, chup=False)
        except VpnLoi as exc:
            return self._ket("loi_vpn", str(exc)[:300])
        except Exception as exc:  # noqa: BLE001
            return self._ket("loi", f"{type(exc).__name__}: {exc}"[:300], page)
        finally:
            if page:
                page.close()
            if self.ch and not self.giu:
                self.ch.dong()

    def _dang_nhap(self, page: CDP) -> dict | None:
        """Trả None nếu đã có phiên Muse; ngược lại trả kết quả lỗi."""
        email = self.acc["email"]
        hop = hop_thu.tao(self.acc["hop_thu"], doc_trang=self._doc_trang, luu_token=self._luu_token)
        tu_choi = ""
        for vong in (1, 2):
            sent, bo_qua = False, set()
            for lan in (1, 2, 3):
                if self.huy.is_set():
                    return self._ket("loi", "Đã dừng")
                self.bao(f"Chờ trang đăng nhập Muse… (lần {lan}/3)")
                if not self._cho(page, JS_O_EMAIL, 40):
                    chu = page.js(JS_CHU) or ""
                    if lan < 3 and phan_loai_trang(chu) in ("", "something_went_wrong"):   # trang lỗi / chưa tải xong: tải lại
                        self._qua_trang_loi(page, 1)
                        page.send("Page.navigate", {"url": SITE})
                        time.sleep(4)
                        continue
                    return self._ket(phan_loai_trang(chu) or "loi", "Không thấy ô đăng nhập trên trang Muse", page)
                self._cho(page, JS_SAN_SANG, 30)
                time.sleep(1.5)
                page.js(JS_O_EMAIL)
                self._go(page, email)
                time.sleep(0.5)
                if (page.js(JS_GIA_TRI_EMAIL) or "").strip() != email:
                    page.js("location.reload()")
                    time.sleep(3)
                    continue
                self.bao(f"Chụp hộp thư ({hop.ten}) trước khi xin mã…")
                bo_qua = hop_thu.chup(hop)
                if not page.js(JS_GUI):
                    self._enter(page)
                if self._cho(page, JS_QUA_EMAIL, 20, 1):
                    sent = True
                    break
                page.js("location.reload()")
                time.sleep(3)
            if not sent:
                loai = phan_loai_trang(page.js(JS_CHU) or "")
                return self._ket(loai or "loi", "Muse không chuyển sang bước nhập mã (trang chậm, captcha, hoặc email bị từ chối)", page)
            time.sleep(1.5)
            kieu = self._cho(page, JS_O_MA, 12)
            if not kieu:   # không có ô mã: Muse rẽ sang trang khác (tạo tài khoản, xác minh...)
                chu = page.js(JS_CHU) or ""
                return self._ket(phan_loai_trang(chu) or "loi", "Sau khi nhập email Muse không hỏi mã", page)
            self.bao(f"Đã xin mã, đợi thư mới trong hộp thư ({hop.ten})…")
            ma = hop_thu.doi_ma(hop, bo_qua, timeout=self.cho_ma, huy=self.huy)
            if not ma:
                return self._ket("khong_co_ma", f"Quá {self.cho_ma} giây chưa có thư mã mới ({hop.ten})", page, chup=False)
            kieu = self._cho(page, JS_O_MA, 20) or kieu
            if kieu == "multi":
                for chx in ma:
                    self._go(page, chx)
                    time.sleep(0.12)
            else:
                self._go(page, ma)
            self.bao("Đã điền mã, chờ Muse xác nhận…")
            time.sleep(2.5)
            try:
                if page.js(JS_O_MA) and not page.js(JS_GUI):
                    self._enter(page)
            except Exception:  # noqa: BLE001
                pass
            het = time.time() + 75
            sai = ""
            while time.time() < het and not self.huy.is_set():
                ck, _ = self.ch.cookie()
                if all(ck.get(n) for n in CAN_CO):
                    code, j = phien(page)
                    if code == 200:
                        self.kq["phien"], self.kq["vm"] = j.get("status"), j.get("vm_state")
                        if j.get("status") == "assigned":
                            time.sleep(3)   # để trang nhận nốt cookie
                            return None
                try:
                    sai = page.js(JS_MA_SAI) or ""
                except Exception:  # noqa: BLE001
                    sai = ""
                if sai:
                    break
                time.sleep(2)
            if sai and vong == 1:
                tu_choi = sai
                self.bao("Muse báo mã sai / hết hạn, xin mã mới…")
                page.js("location.reload()")
                time.sleep(3)
                continue
            if sai:
                return self._ket("ma_bi_tu_choi", f"Muse từ chối mã 2 lần ({tu_choi} / {sai})", page)
            chu = page.js(JS_CHU) or ""
            loai = phan_loai_trang(chu)
            phien_txt = f" (/api/session: {self.kq.get('phien')})" if self.kq.get("phien") else ""
            return self._ket(loai or "loi", "Đã nhập mã nhưng Muse không cấp phiên làm việc" + phien_txt, page)
        return self._ket("loi", "Không đăng nhập được")

    def _cho_connected(self, page: CDP, timeout: float = 100) -> tuple[bool, str]:
        """Chờ khung bên phải hiện chữ "Connected". Trả (đã connected?, trạng thái cuối nhìn thấy)."""
        het, cuoi = time.time() + timeout, ""
        tai_lai = time.time() + 40
        while time.time() < het and not self.huy.is_set():
            if tai_lai and time.time() > tai_lai:   # trang đôi khi kẹt trắng sau đăng nhập: tải lại một lần
                tai_lai = 0
                self.bao("Chưa Connected, tải lại trang…")
                try:
                    page.send("Page.navigate", {"url": SITE})
                    time.sleep(4)
                except Exception:  # noqa: BLE001
                    pass
            try:
                v = page.js(JS_KET_NOI) or ""
            except Exception:  # noqa: BLE001
                v = ""
            if v == "Connected":
                return True, "Connected"
            if v:
                cuoi = v.lstrip("~")
                self.bao(f"Muse: {cuoi}… (chờ Connected)")
            try:
                loai = phan_loai_trang(page.js(JS_CHU) or "")
            except Exception:  # noqa: BLE001
                loai = ""
            if loai and loai != "something_went_wrong":
                return False, loai
            time.sleep(1.5)
        return False, cuoi

    def _han_muc(self, page: CDP) -> dict:
        self.bao("Đã vào Muse, chờ hiện Connected…")
        if self.kq.get("vm") == "DISABLED":   # Muse đã ngắt tài khoản: trang chỉ còn thông báo + nút gửi ticket
            self._cho(page, "/muse is disconnected/i.test(document.body.innerText)", 15)
        self._qua_trang_loi(page)
        ok, tt = self._cho_connected(page)
        self.kq["ket_noi"] = "" if tt in GIAI_THICH else tt
        if not ok and tt in GIAI_THICH:
            return self._ket(tt, "", page)
        loai = phan_loai_trang(page.js(JS_CHU) or "")
        if loai:
            return self._ket(loai, "", page)
        self.bao("Đọc Settings > Usage…")
        txt = ""
        for lan in (1, 2):
            for _ in range(2):   # đóng hộp thoại chào / menu đang mở
                for t in ("keyDown", "keyUp"):
                    page.send("Input.dispatchKeyEvent", {"type": t, "key": "Escape", "code": "Escape",
                                                         "windowsVirtualKeyCode": 27, "nativeVirtualKeyCode": 27})
                time.sleep(0.1)
            if self._bam(page, JS_NUT_SETTINGS, 30 if lan == 1 else 15) and self._bam(page, JS_MUC_SETTINGS, 8):
                het = time.time() + 20   # chữ "Usage" hiện trước, số "% used" tải sau vài giây
                while time.time() < het:
                    txt = page.js(JS_HOP_THOAI) or ""
                    if re.search(r"\d+%\s*used", txt):
                        break
                    time.sleep(0.4)
                if doc_han_muc(txt)["co"]:
                    break
            time.sleep(2)
        hm = doc_han_muc(txt)
        self.kq["han_muc"] = hm
        them = f"Token thêm: {hm['them_con']}" if hm.get("them_con") else ""
        if not ok:
            return self._ket("khong_connected", f"Đăng nhập được nhưng Muse không hiện Connected sau 100 giây (đã tải lại trang)"
                             + (f" (đang: {tt})" if tt else ""), page)
        if not hm["co"]:
            return self._ket("khong_ro_han_muc", "Connected nhưng không đọc được bảng Usage", page)
        if hm.get("tuan_da_dung", 0) >= 100:
            return self._ket("het_han_muc", f"Hạn mức tuần đã dùng 100%, reset {hm.get('reset') or '?'}. {them}".strip())
        return self._ket("dung_duoc", them)
