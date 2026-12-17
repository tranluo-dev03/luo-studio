"""Touch VPN cho công cụ kiểm tra: mỗi tài khoản đăng nhập qua một IP khác, không lộ IP thật của máy cho Muse.

- Bộ cài: gói tiện ích Touch VPN (.crx) tải MỘT LẦN từ Chrome Web Store về userdata/kiem-tra-tai-khoan/touchvpn/.
  Cùng một gói chạy được trên mọi trình duyệt nhân Chromium: Microsoft Edge, Chromium, Chrome for Testing.
  Google Chrome thường (từ bản 137) KHÔNG cho nạp tiện ích bằng dòng lệnh, nên khi bật VPN công cụ dùng Edge (Windows),
  Chromium (Linux), hoặc tự tải Chrome for Testing (~150 MB, từ kho chính thức của Google) nếu máy không có cả hai.
- Mỗi lần kiểm tra là một trình duyệt hồ sơ trống có nạp tiện ích: mở trang popup của Touch VPN, chọn vị trí, bấm Connect,
  đo IP ra ngoài. IP đo được trùng IP thật của máy thì coi như VPN chưa bật và KHÔNG mở Muse.
- Tài khoản đã kiểm tra lần trước dùng lại đúng vị trí cũ (Muse dễ đăng xuất phiên khi IP nhảy lung tung);
  tài khoản mới lấy vị trí khác với tài khoản vừa kiểm tra trước nó.
"""
from __future__ import annotations

import io
import json
import os
import platform
import random
import shutil
import struct
import sys
import threading
import time
import zipfile

import requests

EXT_ID = "bihmplhobchoageeokmgbdihknkjbknd"
CRX_URL = ("https://clients2.google.com/service/update2/crx?response=redirect&prodversion=131.0"
           "&acceptformat=crx2,crx3&x=id%3D" + EXT_ID + "%26uc")
PANEL = f"chrome-extension://{EXT_ID}/panel/index.html"
CFT_INDEX = "https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json"
BEST = "Best Choice"
VUNG = {
    "us": ("United States",),
    "eu": ("Czechia", "Denmark", "France", "Germany", "Ireland", "Italy", "Netherlands", "Norway", "Romania", "Spain",
           "Sweden", "Switzerland", "United Kingdom"),
    "any": (),
    "best": None,
}
NHAN_VUNG = {"any": "Ngẫu nhiên toàn thế giới", "us": "Chỉ Mỹ", "eu": "Chỉ châu Âu", "best": "Best Choice (Touch VPN tự chọn)"}
DA_BIET = [
    "Australia - Sydney", "Canada - Toronto", "Czechia - Prague", "Denmark - Copenhagen", "France - Paris",
    "Germany - Frankfurt am Main", "Hong Kong - Hong Kong", "Ireland - Dublin", "Italy - Milan", "Japan - Tokyo",
    "Mexico - Mexico City", "Netherlands - Amsterdam", "Norway - Oslo", "Romania - Bucharest", "Singapore - Singapore",
    "Spain - Madrid", "Sweden - Stockholm", "Switzerland - Zurich", "United Kingdom - London", "United Kingdom - Manchester",
    "United States - Los Angeles", "United States - Miami", "United States - New York", "United States - Newark",
    "United States - San Jose",
]
_JS_TT = r"""(()=>{const t=document.body?document.body.innerText:'';
const on=[...document.querySelectorAll('div,span,a,button')].some(e=>e.children.length==0&&e.innerText&&e.innerText.trim()=='Stop'&&e.getBoundingClientRect().width>0);
let loc='';const m=t.match(/You are browsing from\s*\n\s*([^\n]+)/);if(m)loc=m[1].trim();
const rows=[...document.querySelectorAll('#Locations .row:not(.center)')].map(e=>e.innerText.trim()).filter(Boolean);
return {ready:!!document.querySelector('.location')||on,on,loc,rows};})()"""


class VpnLoi(RuntimeError):
    pass


def _an_toan(names) -> None:
    for n in names:
        if n.startswith(("/", "\\")) or ".." in n.replace("\\", "/").split("/"):
            raise VpnLoi("Gói tải về có đường dẫn lạ, bỏ qua")


class Vpn:
    def __init__(self, data: str, vung: str = "any"):
        self.dir = os.path.join(data, "touchvpn")
        self.ext = os.path.join(self.dir, "ext")
        self.vung = vung if vung in VUNG else "any"
        self._khoa = threading.Lock()
        self._ip_that: str | None = None
        self.vua_dung = ""

    # ----- bộ cài
    def da_cai(self) -> bool:
        return os.path.isfile(os.path.join(self.ext, "manifest.json"))

    def phien_ban(self) -> str:
        try:
            with open(os.path.join(self.ext, "manifest.json"), encoding="utf-8") as f:
                return json.load(f).get("version", "")
        except (OSError, ValueError):
            return ""

    def cai_tien_ich(self, bao=None) -> str:
        """Tải Touch VPN từ Chrome Web Store (một lần), giữ cả file .crx gốc và bản giải nén."""
        with self._khoa:
            if self.da_cai():
                return self.ext
            if bao:
                bao("Tải Touch VPN từ Chrome Web Store (một lần)…")
            r = requests.get(CRX_URL, timeout=60, allow_redirects=True)
            b = r.content
            if r.status_code != 200 or b[:4] != b"Cr24":
                raise VpnLoi(f"Không tải được Touch VPN (HTTP {r.status_code})")
            ver = struct.unpack("<I", b[4:8])[0]
            off = 12 + struct.unpack("<I", b[8:12])[0] if ver == 3 else \
                16 + struct.unpack("<I", b[8:12])[0] + struct.unpack("<I", b[12:16])[0]
            os.makedirs(self.dir, exist_ok=True)
            tmp = self.ext + ".tmp"
            shutil.rmtree(tmp, ignore_errors=True)
            with zipfile.ZipFile(io.BytesIO(b[off:])) as z:
                _an_toan(z.namelist())
                z.extractall(tmp)
            with open(os.path.join(tmp, "manifest.json"), encoding="utf-8") as f:
                man = json.load(f)
            if "proxy" not in man.get("permissions", []):
                shutil.rmtree(tmp, ignore_errors=True)
                raise VpnLoi("Gói tải về không phải Touch VPN")
            with open(os.path.join(self.dir, "touch-vpn.crx"), "wb") as f:
                f.write(b)
            shutil.rmtree(self.ext, ignore_errors=True)
            os.replace(tmp, self.ext)
            return self.ext

    # ----- trình duyệt nạp được tiện ích
    def _cft_nen(self) -> str | None:
        m = platform.machine().lower()
        if os.name == "nt":
            return "win64" if m in ("amd64", "x86_64") else None
        if sys.platform.startswith("linux") and m in ("x86_64", "amd64"):
            return "linux64"
        if sys.platform == "darwin":
            return "mac-arm64" if m == "arm64" else "mac-x64"
        return None

    def _cft_exe(self) -> str | None:
        nen = self._cft_nen()
        if not nen:
            return None
        ten = {"linux64": "chrome", "win64": "chrome.exe"}.get(
            nen, os.path.join("Google Chrome for Testing.app", "Contents", "MacOS", "Google Chrome for Testing"))
        p = os.path.join(self.dir, "chrome-for-testing", f"chrome-{nen}", ten)
        return p if os.path.isfile(p) else None

    def tim_trinh_duyet(self) -> str | None:
        env = os.environ.get("LUO_VPN_BROWSER", "").strip()
        if env and (os.path.isfile(env) or shutil.which(env)):
            return env
        if os.name == "nt":
            for r in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles")):
                p = os.path.join(r or "", "Microsoft", "Edge", "Application", "msedge.exe")
                if os.path.isfile(p):
                    return p
        for n in ("/usr/bin/chromium", "/usr/bin/chromium-browser", "/snap/bin/chromium", "chromium", "chromium-browser",
                  "microsoft-edge", "microsoft-edge-stable"):
            w = n if os.path.isfile(n) else shutil.which(n)
            if w:
                return w
        return self._cft_exe()

    def trinh_duyet(self, bao=None) -> str:
        exe = self.tim_trinh_duyet()
        if exe:
            return exe
        nen = self._cft_nen()
        if not nen:
            raise VpnLoi("Bật Touch VPN cần Microsoft Edge hoặc Chromium (Google Chrome 137+ không nạp được tiện ích)")
        with self._khoa:
            if bao:
                bao("Tải Chrome for Testing (~150 MB, một lần) để chạy Touch VPN…")
            st = requests.get(CFT_INDEX, timeout=30).json()["channels"]["Stable"]
            url = next((d["url"] for d in st["downloads"]["chrome"] if d.get("platform") == nen), None)
            if not url or not url.startswith("https://storage.googleapis.com/chrome-for-testing-public/"):
                raise VpnLoi(f"Không tìm thấy Chrome for Testing cho {nen}")
            base, tmp = os.path.join(self.dir, "chrome-for-testing"), os.path.join(self.dir, "chrome-for-testing.tmp")
            shutil.rmtree(tmp, ignore_errors=True)
            os.makedirs(tmp, exist_ok=True)
            zp = os.path.join(tmp, "chrome.zip")
            with requests.get(url, stream=True, timeout=60) as r:
                r.raise_for_status()
                with open(zp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            with zipfile.ZipFile(zp) as z:
                _an_toan(z.namelist())
                for info in z.infolist():
                    z.extract(info, tmp)
                    mode = (info.external_attr >> 16) & 0o777
                    if mode and os.name != "nt":
                        os.chmod(os.path.join(tmp, info.filename), mode)
            os.unlink(zp)
            shutil.rmtree(base, ignore_errors=True)
            os.replace(tmp, base)
        exe = self._cft_exe()
        if not exe:
            raise VpnLoi("Giải nén Chrome for Testing xong nhưng không thấy tệp chạy")
        return exe

    def tham_so(self, bao=None) -> list[str]:
        ext = self.cai_tien_ich(bao)
        return [f"--load-extension={ext}", f"--disable-extensions-except={ext}",
                "--disable-features=DisableLoadExtensionCommandLineSwitch"]

    def thong_tin(self) -> dict:
        exe = self.tim_trinh_duyet()
        return {"da_cai": self.da_cai(), "phien_ban": self.phien_ban(), "trinh_duyet": exe or "",
                "ten_trinh_duyet": ("Microsoft Edge" if exe and "edge" in exe.lower() else
                                    "Chrome for Testing" if exe and "for-testing" in exe.replace("\\", "/").lower() else
                                    "Chromium" if exe else "(sẽ tải Chrome for Testing)")}

    # ----- kết nối
    def ip_that(self) -> str:
        """IP thật của máy (đo một lần, không qua trình duyệt) để chắc chắn VPN đã đổi IP."""
        if self._ip_that is None:
            try:
                self._ip_that = requests.get("https://api.ipify.org/?format=json", timeout=15).json().get("ip") or ""
            except Exception:  # noqa: BLE001
                self._ip_that = ""
        return self._ip_that

    def _chon(self, rows: list[str], cu: str = "") -> str:
        v = VUNG[self.vung]
        if v is None:
            return BEST
        rows = [r for r in rows if r != BEST]
        pool = [r for r in rows if not v or r.startswith(v)] or [r for r in DA_BIET if not v or r.startswith(v)] or [BEST]
        if cu in pool:
            return cu
        khac = [p for p in pool if p != self.vua_dung] or pool
        return random.choice(khac)

    def ket_noi(self, chrome, loc_cu: str = "", timeout: float = 60) -> dict:
        """Bật Touch VPN trong trình duyệt `chrome` (đối tượng muse.Chrome). Trả {"ip", "loc"}; thất bại -> VpnLoi."""
        that = self.ip_that()
        time.sleep(1.5)   # cho tiện ích nạp xong ở hồ sơ mới
        tid, c = chrome.mo_tab(PANEL)
        try:
            st, het = {}, time.time() + 40
            while time.time() < het:
                time.sleep(1)
                try:
                    st = c.js(_JS_TT) or {}
                    if not st.get("ready") and (c.js("location.href") or "").startswith(("chrome-error", "about:blank")):
                        c.send("Page.navigate", {"url": PANEL})
                except Exception:  # noqa: BLE001
                    st = {}
                if st.get("ready") and (st.get("on") or len(st.get("rows") or []) > 1):
                    break
            if not st.get("ready"):
                raise VpnLoi("Trình duyệt không nạp được Touch VPN (Google Chrome 137+ chặn; cần Edge / Chromium / Chrome for Testing)")
            loc = self._chon(st.get("rows") or [], loc_cu)
            for lan in (1, 2):
                c.js("(n=>{const r=[...document.querySelectorAll('#Locations .row:not(.center)')].find(e=>e.innerText.trim()==n);"
                     "if(!r)return false;r.click();return true;})(" + json.dumps(loc) + ")")
                time.sleep(0.8)
                c.js("(()=>{const e=[...document.querySelectorAll('.title')].find(e=>e.innerText.trim()=='Connect');if(e)e.click();return !!e;})()")
                het = time.time() + timeout
                while time.time() < het:
                    time.sleep(1)
                    st = c.js(_JS_TT) or {}
                    if st.get("on"):
                        break
                if st.get("on"):
                    break
                if lan == 1:   # nơi này không nối được: thử nơi khác
                    self.vua_dung = loc
                    loc = self._chon(st.get("rows") or [], "")
            if not st.get("on"):
                raise VpnLoi(f"Touch VPN không kết nối được ({loc})")
        finally:
            c.close()
            chrome.dong_tab(tid)
        ip = self._do_ip(chrome)
        if not ip:
            raise VpnLoi("Đã bật Touch VPN nhưng không đo được IP ra ngoài, không mở Muse")
        if that and ip == that:
            raise VpnLoi("Touch VPN báo đã nối nhưng IP ra ngoài vẫn là IP thật của máy, không mở Muse")
        self.vua_dung = st.get("loc") or loc
        return {"ip": ip, "loc": self.vua_dung}

    @staticmethod
    def _do_ip(chrome) -> str:
        tid, c = chrome.mo_tab("https://api.ipify.org/?format=json")
        try:
            for _ in range(30):
                time.sleep(0.5)
                try:
                    txt = c.js("document.body ? document.body.innerText : ''") or ""
                    if txt.strip().startswith("{"):
                        return json.loads(txt).get("ip") or ""
                except Exception:  # noqa: BLE001
                    pass
            return ""
        finally:
            c.close()
            chrome.dong_tab(tid)
