"""Hộp thư nhận mã đăng nhập Muse cho tính năng "Thêm theo lô" / tự điền OTP.

Nhận dòng dán thẳng từ Google Sheet / file txt (parse_line) và đọc mã (tao -> chup trước khi xin mã -> doi_ma).
Các lớp đọc thư lấy từ công cụ kiểm tra tài khoản (app/luo-kiem-tra-tai-khoan/hop_thu.py), giữ bản riêng ở đây
để Studio không phụ thuộc công cụ đó.

Kiểu:  worker    - Cloudflare Worker  /api/inbox?address=
       tempmail  - tuan89.site, mail.accgiare.id.vn ...  /api/temp-mail/inbox?email=
       outlook   - Outlook / Hotmail qua refresh_token + client_id (IMAP XOAUTH2, hỏng thì Microsoft Graph)
       generator - generator.email (đọc HTML; bị chặn thì chuyển sang đọc bằng trình duyệt)
       trinh_duyet - trang lạ: mở trong cửa sổ đăng nhập rồi dò mã trong chữ trên trang
"""
from __future__ import annotations

import email as email_lib
import email.header
import imaplib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

import requests

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
GOI_Y = re.compile(r"muse|meta|facebook|log in|login code", re.I)
MA_CHAC = re.compile(r"(?:use code|login code|code is|your code)\D{0,20}(\d{6})(?!\d)", re.I)
MA_6 = re.compile(r"(?<![\d#&])(\d{6})(?!\d)")
CHAN_BOT = re.compile(r"checking your connection|i am not a robot|drag the slider", re.I)   # trang chống bot của hộp thư


class HopThuLoi(RuntimeError):
    """Hộp thư không đọc được (token hết hạn, trang lỗi, bị chặn)."""


class HopThuCaptcha(HopThuLoi):
    """Trang hộp thư đòi xác minh người thật. Tool không giải captcha: coi như chưa đọc được hộp thư."""


def tim_ma(text: str) -> str | None:
    m = MA_CHAC.search(text or "")
    if m:
        return m.group(1)
    if not GOI_Y.search(text or ""):
        return None
    m = MA_6.search(text or "")
    return m.group(1) if m else None


class _Http:
    def _json(self, url: str) -> dict:
        try:
            r = requests.get(url, headers={"User-Agent": UA, "Accept": "application/json"}, timeout=20)
        except requests.RequestException as exc:
            raise HopThuLoi(f"Không kết nối được hộp thư ({type(exc).__name__})") from None
        if r.status_code != 200:
            raise HopThuLoi(f"Hộp thư trả HTTP {r.status_code}")
        try:
            return r.json()
        except ValueError:
            raise HopThuLoi("Hộp thư không trả JSON (trang đã đổi?)") from None


class Worker(_Http):
    ten = "worker"

    def __init__(self, hop: dict):
        self.goc, self.dia_chi = hop["goc"], hop["dia_chi"]

    def thu(self) -> list[tuple[str, str]]:
        out = []
        for dc in self.dia_chi:
            d = self._json(f"{self.goc}/api/inbox?address={urllib.parse.quote(dc)}")
            for m in d.get("messages") or []:
                out.append((f"{dc}#{m.get('id')}", " ".join(str(m.get(k) or "") for k in
                                                           ("sender_name", "sender", "subject", "preview"))))
        return out


class TempMail(_Http):
    ten = "tempmail"

    def __init__(self, hop: dict):
        self.goc, self.email = hop["goc"], hop["email"]

    def thu(self) -> list[tuple[str, str]]:
        d = self._json(f"{self.goc}/api/temp-mail/inbox?email={urllib.parse.quote(self.email)}")
        if d.get("success") is False:
            raise HopThuLoi(f"Hộp thư báo lỗi: {str(d.get('message') or d.get('error') or d)[:120]}")
        out = []
        for m in d.get("messages") or []:
            chu = " ".join(str(m.get(k) or "") for k in ("sender_name", "from_email", "subject", "snippet"))
            if m.get("otp_code"):
                chu = f"Use code {m['otp_code']} to log in · " + chu
            out.append((str(m.get("id")), chu))
        return out


class Generator:
    """generator.email: thư nằm ngay trong HTML của trang. Không có id thư nên khoá = chính mã."""
    ten = "generator"

    def __init__(self, hop: dict):
        self.url = hop["url"]

    def thu(self) -> list[tuple[str, str]]:
        u = urllib.parse.urlsplit(self.url)
        addr = u.path.strip("/")
        user, _, dom = addr.partition("@")
        try:
            r = requests.get(self.url, headers={"User-Agent": UA}, cookies={"surl": f"{dom}/{user}"}, timeout=25)
        except requests.RequestException as exc:
            raise HopThuLoi(f"Không kết nối được generator.email ({type(exc).__name__})") from None
        if r.status_code != 200 and CHAN_BOT.search(r.text):
            raise HopThuCaptcha(f"generator.email đòi captcha (HTTP {r.status_code})")
        if r.status_code != 200 or addr.lower() not in r.text.lower():
            raise HopThuLoi(f"generator.email không trả hộp thư (HTTP {r.status_code}, có thể bị chặn bot)")
        chu = re.sub(r"(?is)<(script|style).*?</\1>", " ", r.text)
        chu = re.sub(r"(?s)<[^>]+>", " ", chu)
        return [(c, f"Use code {c} to log in") for c in dict.fromkeys(MA_CHAC.findall(chu))]


class TrinhDuyet:
    """Mở link hộp thư trong Chrome đang kiểm tra, dò mã trong chữ trên trang. doc_trang(url) -> chữ trên trang."""
    ten = "trinh_duyet"

    def __init__(self, hop: dict, doc_trang):
        self.url, self.doc_trang = hop["url"], doc_trang

    def thu(self) -> list[tuple[str, str]]:
        for lan in (1, 2):
            chu = self.doc_trang(self.url) or ""
            ma = dict.fromkeys(MA_CHAC.findall(chu))
            if ma or not CHAN_BOT.search(chu):
                return [(c, f"Use code {c} to log in") for c in ma]
            if lan == 1:        # trang "đang kiểm tra kết nối" đôi khi tự qua sau vài giây
                time.sleep(6)
        raise HopThuCaptcha("Trang hộp thư đòi captcha")


# ---------------------------------------------------------------- Outlook / Hotmail
TOKEN_URL = "https://login.microsoftonline.com/consumers/oauth2/v2.0/token"
IMAP_HOST = "outlook.office365.com"
SCOPE = "https://outlook.office.com/IMAP.AccessAsUser.All offline_access"
SCOPE_GRAPH = "https://graph.microsoft.com/Mail.Read offline_access"
GRAPH = "https://graph.microsoft.com/v1.0/me/mailFolders/{}/messages?$top=12&$orderby=receivedDateTime%20desc&$select=id,subject,from,bodyPreview"
THU_MUC = ("INBOX", "Junk")


class Outlook:
    ten = "outlook"

    def __init__(self, hop: dict, luu_token=None):
        self.hop, self.luu_token = hop, luu_token
        self._tk: dict = {}            # scope -> (access token, hạn)
        self.cach = ""                 # "imap" | "graph": cách đã đọc được, giữ nguyên để khoá thư không đổi

    def _token(self, scope: str = SCOPE) -> str:
        tk = self._tk.get(scope)
        if tk and time.time() < tk[1]:
            return tk[0]
        data = urllib.parse.urlencode({"client_id": self.hop["client_id"], "grant_type": "refresh_token",
                                       "refresh_token": self.hop["refresh_token"], "scope": scope}).encode()
        try:
            with urllib.request.urlopen(TOKEN_URL, data, timeout=25) as r:
                d = json.loads(r.read())
        except urllib.error.HTTPError as e:
            try:
                why = json.loads(e.read()).get("error_description", "").split("\r\n")[0]
            except Exception:  # noqa: BLE001
                why = f"HTTP {e.code}"
            raise HopThuLoi("Microsoft từ chối refresh_token (hết hạn / đã đổi mật khẩu Outlook): " + why[:160]) from None
        except OSError as exc:
            raise HopThuLoi(f"Không kết nối được Microsoft ({type(exc).__name__})") from None
        rt = d.get("refresh_token")
        if rt and rt != self.hop["refresh_token"]:
            self.hop["refresh_token"] = rt
            if self.luu_token:
                self.luu_token(rt)
        self._tk[scope] = (d["access_token"], time.time() + int(d.get("expires_in") or 3000) - 120)
        return d["access_token"]

    def thu(self) -> list[tuple[str, str]]:
        """IMAP trước; nhiều hộp Hotmail bán sẵn tắt IMAP ("authenticated but not connected") thì đọc qua Microsoft Graph."""
        if self.cach == "graph":
            return self._graph()
        try:
            out = self._imap()
        except HopThuLoi as loi_imap:
            if self.cach == "imap":
                raise
            try:
                out = self._graph()
            except HopThuLoi as loi_graph:
                raise HopThuLoi(f"{loi_imap} | Graph: {loi_graph}") from None
            self.cach = "graph"
            return out
        self.cach = "imap"
        return out

    def _graph(self) -> list[tuple[str, str]]:
        access = self._token(SCOPE_GRAPH)
        out = []
        for folder in ("inbox", "junkemail"):
            try:
                r = requests.get(GRAPH.format(folder), headers={"Authorization": "Bearer " + access}, timeout=25)
            except requests.RequestException as exc:
                raise HopThuLoi(f"Không kết nối được Microsoft Graph ({type(exc).__name__})") from None
            if r.status_code != 200:
                raise HopThuLoi(f"Microsoft Graph trả HTTP {r.status_code}")
            for m in r.json().get("value") or []:
                tu = (m.get("from") or {}).get("emailAddress") or {}
                out.append((f"G:{folder}#{m.get('id')}", " ".join(str(x or "") for x in (
                    tu.get("name"), tu.get("address"), m.get("subject"), m.get("bodyPreview")))))
        return out

    def _imap(self) -> list[tuple[str, str]]:
        access = self._token()
        try:
            m = imaplib.IMAP4_SSL(IMAP_HOST, 993, timeout=25)
            auth = f"user={self.hop['email']}\x01auth=Bearer {access}\x01\x01"
            m.authenticate("XOAUTH2", lambda _: auth.encode())
        except imaplib.IMAP4.error as exc:
            raise HopThuLoi(f"Không đăng nhập được IMAP Outlook: {exc}") from None
        except OSError as exc:
            raise HopThuLoi(f"Không kết nối được IMAP Outlook ({type(exc).__name__})") from None
        out = []
        try:
            for folder in THU_MUC:
                try:
                    typ, _ = m.select(folder, readonly=True)
                except imaplib.IMAP4.error:
                    continue
                if typ != "OK":
                    continue
                typ, data = m.uid("SEARCH", None, "ALL")
                for uid in reversed((data[0] or b"").split()[-12:] if typ == "OK" else []):
                    typ, got = m.uid("FETCH", uid, "(RFC822)")
                    if typ != "OK" or not got or not isinstance(got[0], tuple):
                        continue
                    msg = email_lib.message_from_bytes(got[0][1])
                    try:
                        subj = str(email.header.make_header(email.header.decode_header(msg.get("Subject", ""))))
                    except Exception:  # noqa: BLE001
                        subj = msg.get("Subject", "")
                    out.append((f"{folder}#{uid.decode()}", f"{msg.get('From', '')} {subj} {_than_thu(msg)[:600]}"))
        finally:
            try:
                m.logout()
            except Exception:  # noqa: BLE001
                pass
        return out


def _than_thu(msg) -> str:
    out = []
    for part in msg.walk() if msg.is_multipart() else [msg]:
        if part.get_content_maintype() != "text":
            continue
        try:
            t = (part.get_payload(decode=True) or b"").decode(part.get_content_charset() or "utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            continue
        if part.get_content_subtype() == "html":
            t = re.sub(r"(?is)<(style|script).*?</\1>", " ", t)
            t = re.sub(r"(?s)<[^>]+>", " ", t)
        out.append(t)
    return re.sub(r"\s+", " ", " ".join(out))


# ---------------------------------------------------------------- dùng chung
def tao(hop: dict, doc_trang=None, luu_token=None):
    k = hop.get("kieu")
    if k == "worker":
        return Worker(hop)
    if k == "tempmail":
        return TempMail(hop)
    if k == "outlook":
        return Outlook(hop, luu_token)
    if k == "generator":
        return _DuPhong(Generator(hop), TrinhDuyet(hop, doc_trang) if doc_trang else None)
    if k == "trinh_duyet" and doc_trang:
        return TrinhDuyet(hop, doc_trang)
    raise HopThuLoi("Dòng này không có hộp thư nhận mã (thiếu link / chuỗi Outlook)")


class _DuPhong:
    """Thử cách đọc nhanh (HTTP) trước; lỗi thì dùng trình duyệt cho tới hết lần kiểm tra này."""

    def __init__(self, chinh, phu):
        self.chinh, self.phu, self.ten = chinh, phu, chinh.ten

    def thu(self):
        if self.chinh is not None:
            try:
                return self.chinh.thu()
            except HopThuLoi:
                if self.phu is None:
                    raise
                self.chinh, self.ten = None, self.phu.ten
        return self.phu.thu()


def chup(hop) -> set:
    """Khoá của các thư đang có. Gọi NGAY TRƯỚC khi bấm Continue ở Muse."""
    return {k for k, _ in hop.thu()}


def doi_ma(hop, bo_qua: set, timeout: float = 150, huy=None, nhip: float = 4) -> str | None:
    """Đợi thư mã MỚI (khoá chưa có trong bo_qua). Hết giờ trả None. Lỗi hộp thư liên tiếp 4 lần -> HopThuLoi."""
    het, loi = time.time() + timeout, 0
    while time.time() < het:
        if huy is not None and huy.is_set():
            return None
        try:
            for khoa, chu in hop.thu():
                if khoa in bo_qua:
                    continue
                ma = tim_ma(chu)
                if ma:
                    return ma
            loi = 0
        except HopThuLoi:
            loi += 1
            if loi >= 4:
                raise
        time.sleep(nhip)
    return None


# ---------------------------------------------------------------- đọc dòng người dùng dán vào
EMAIL_RE = re.compile(r"^[^\s|@,;]+@[^\s|@,;]+\.[A-Za-z]{2,}$")
UUID_RE = re.compile(r"^[0-9a-fA-F-]{36}$")
DINH_DANG = "email|password|refresh_token|client_id, hoặc email kèm link hộp thư (dán cả dòng từ Google Sheet cũng được)"


def _chuoi_outlook(o: str) -> dict | None:
    """'email|password|refresh_token|client_id[|...]' -> hộp thư Outlook (không giữ mật khẩu)."""
    p = [x.strip() for x in o.split("|")]
    if len(p) < 4 or not EMAIL_RE.match(p[0]) or not p[2] or not UUID_RE.match(p[3]):
        return None
    return {"kieu": "outlook", "email": p[0], "refresh_token": p[2], "client_id": p[3]}


def _hop_tu_link(email: str, url: str) -> dict:
    u = urllib.parse.urlsplit(url)
    goc = f"{u.scheme}://{u.netloc}"
    qs = urllib.parse.parse_qs(u.query)
    host = u.netloc.lower()
    if host.endswith("workers.dev") and "a" in qs:
        # link trong sheet hay dùng chung một ?a=... cho cả lô: thử địa chỉ của chính tài khoản trước, rồi địa chỉ trong link
        return {"kieu": "worker", "goc": goc, "dia_chi": list(dict.fromkeys([email, qs["a"][0]])), "url": url}
    if u.path.rstrip("/").endswith("/inbox") and "email" in qs:
        return {"kieu": "tempmail", "goc": goc, "email": qs["email"][0] or email, "url": url}
    if host == "generator.email":
        return {"kieu": "generator", "url": url}
    return {"kieu": "trinh_duyet", "url": url}


def parse_line(line: str) -> dict | None:
    """Một dòng -> {"email": email đăng nhập Muse, "hop": hộp thư nhận mã}. Không đủ thông tin thì trả None.

    Chấp nhận: chuỗi Outlook; "email link"; "email|link"; "email,link"; cả dòng copy từ Google Sheet (ô cách nhau bằng tab)."""
    line = str(line or "").strip().lstrip("\ufeff")
    if not line:
        return None
    if "\t" in line:
        o_ds = line.split("\t")
    elif "http" in line.lower():
        o_ds = re.split(r"\s+|[;,]", line)
    else:
        o_ds = [line]
    o_ds = [o.strip().strip('"') for o in o_ds if o.strip().strip('"')]
    hop = next((h for h in (_chuoi_outlook(o) for o in o_ds if o.count("|") >= 3) if h), None)
    manh = [m.strip() for o in o_ds for m in (o.split("|") if "http" in o.lower() else [o])]
    email = next((m for m in manh if EMAIL_RE.match(m)), "") or (hop or {}).get("email", "")
    if not email:
        return None
    if not hop:
        url = next((m for m in manh if m.lower().startswith(("http://", "https://"))), "")
        if not url:
            return None
        hop = _hop_tu_link(email, url)
    return {"email": email, "hop": hop}


def hop_cua(mail: dict) -> dict:
    """Hộp thư của một bản ghi mail đã lưu. Bản ghi cũ chỉ có email + refresh_token + client_id là Outlook."""
    if mail.get("hop"):
        return mail["hop"]
    return {"kieu": "outlook", "email": mail.get("email"), "refresh_token": mail.get("refresh_token"),
            "client_id": mail.get("client_id")}


def dung_duoc(mail: dict | None) -> bool:
    """Bản ghi mail này có đủ để tự lấy mã không."""
    if not mail:
        return False
    return bool(mail.get("hop") or (mail.get("refresh_token") and mail.get("client_id")))
