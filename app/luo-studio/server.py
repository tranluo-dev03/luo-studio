"""LUO Studio - máy chủ cục bộ (stdlib) + bộ chạy job. Không cần cài thêm gói nào ngoài numpy/faster-whisper đã có."""
import base64, json, mimetypes, os, re, shutil, subprocess, sys, threading, time, unicodedata, urllib.error, urllib.parse, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

if os.name == "nt":  # không bật cửa sổ console khi gọi ffmpeg/python con (chạy bằng pythonw)
    _popen_init = subprocess.Popen.__init__

    def _popen_nowin(self, *a, **k):
        k.setdefault("creationflags", 0x08000000)
        _popen_init(self, *a, **k)
    subprocess.Popen.__init__ = _popen_nowin

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("LUO_STUDIO_DATA") or os.path.join(HERE, "data")   # bản đóng gói đặt dữ liệu người dùng ngoài thư mục mã nguồn
PROJ = os.path.join(DATA, "projects")
TYPES = os.path.join(DATA, "types")
RUNS = os.path.join(DATA, "runs")
TPL = os.path.join(HERE, "templates")
UI = os.path.join(HERE, "ui")
PRODUCTION = os.path.abspath(os.path.join(HERE, "..", "production"))
for d in (PROJ, RUNS, TYPES):
    os.makedirs(d, exist_ok=True)

import engine as E  # noqa: E402
import face_mesh as FM  # noqa: E402
import claude_bridge as CB  # noqa: E402

LOCK = threading.RLock()
DEFAULT_SETTINGS = {"api_url": os.environ.get("LUO_API_URL", "http://127.0.0.1:18610"), "api_key": "", "timeout": 900, "retries": 2, "cut": True, "speedfix": True, "normalize": True, "color_mode": "anchor", "color_strength": 1.0, "video_char_refs": True, "listen_mode": "idle", "check_overlap": True, "mouth_note": "", "overlap_retries": 2, "mouth_sens": "normal", "precise_cut": True, "muse_directive": True, "check_camera": True, "fx_hook": True, "cut_margin": 0.5, "voice_split": True, "export_dir": "", "speed_max": 1.25, "chat_every": 1, "parallel": 1, "fx_ding": False, "fx_pop": False, "auto_retry": 3,
                    "logo": "", "endcard": "", "topbar": "", "whisper": "auto", "claude_path": "", "claude_model": "", "claude_parallel": 2,
                    "listen_parallel": False}

# ------------------------------------------------------------------ lưu trữ
def jread(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            txt = f.read()
    except Exception:
        return default
    try:
        return json.loads(txt)
    except Exception:
        try:   # tệp có rác thừa phía sau (ghi chồng cũ): lấy phần JSON hợp lệ đầu tiên thay vì coi như rỗng
            return json.JSONDecoder().raw_decode(txt)[0]
        except Exception:
            return default


_JW_LOCKS = {}
_JW_GUARD = threading.Lock()


def jwrite(path, obj):
    """Ghi JSON an toàn: mỗi lần ghi một tệp tạm riêng + khoá theo đường dẫn, rồi đổi tên nguyên tử.
    (Trước đây mọi luồng dùng chung `<tệp>.tmp`: hai lần ghi chồng nhau làm hỏng queue.json và hàng đợi biến mất.)"""
    with _JW_GUARD:
        lk = _JW_LOCKS.setdefault(os.path.abspath(path), threading.Lock())
    with lk:
        tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(obj, f, ensure_ascii=False, indent=2)
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except OSError:
                    pass


def settings():
    s = dict(DEFAULT_SETTINGS)
    s.update(jread(os.path.join(DATA, "settings.json"), {}) or {})
    if os.environ.get("LUO_API_URL"):  # launcher đã bật LUO-API và chọn cổng thật (cổng 18610 có thể bị chiếm): cổng cũ lưu trong settings.json không được ghi đè
        s["api_url"] = os.environ["LUO_API_URL"]
    return s


def api_key():
    k = settings().get("api_key", "").strip()
    return k or E.G.read_key()


def slug(s):
    s = unicodedata.normalize("NFKD", str(s).strip().replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode()
    s = re.sub(r"[^\w.-]+", "-", s).strip("-")
    return s[:60] or "item"


BUILTIN = {
    "talka-phone": {"name": "Điện thoại + người học", "file": "talka-phone.txt", "defaults": {"POS_DAY": "RIGHT", "POS_HOC": "LEFT"},
                    "turns": {"day_label": "Robot dạy (trong điện thoại)", "hoc_label": "Người học"},
                    "labels": {"NEN_TRAI": "Căn phòng, bàn", "NEN_PHAI": "Nền màn hình điện thoại"}},
    "split-doi-thoai": {"name": "Chia đôi 2 nhân vật", "file": "split-doi-thoai.txt", "defaults": {"POS_DAY": "LEFT", "POS_HOC": "RIGHT"},
                        "turns": {"day_label": "Người dạy (bên trái)", "hoc_label": "Người học (bên phải)"}, "labels": {}},
}


def type_path(tid):
    return os.path.join(TYPES, slug(tid) + ".json")


def list_types():
    out = []
    for f in sorted(os.listdir(TYPES)):
        if f.endswith(".json"):
            t = jread(os.path.join(TYPES, f))
            if t:
                out.append(t)
    return out


def get_type(tid):
    return jread(type_path(tid)) or {"id": tid, "name": tid, "scenes": 0, "fields": [], "series": {}, "turns": {}, "defaults": {}}


def type_text(tid):
    return open(os.path.join(TYPES, slug(tid) + ".txt"), encoding="utf-8").read()


template_text = type_text


def _finish_type(t, script):
    an = E.analyze_script(script)
    if an.get("split"):   # ghép 2 lớp: kiểm tra bố cục ngay khi lưu loại dự án
        import split as SP
        try:
            SP.parse(script)
        except RuntimeError as e:
            raise ValueError(str(e)) from None
    elif not an["scenes"]:
        raise ValueError('Script không có cảnh nào (cần các dòng dạng "CẢNH 1 (0:00–0:05): Tiêu đề")')
    t["split"] = bool(an.get("split"))
    t["scenes"] = an["scenes"]
    t["series"] = an["series"]
    t["fields"] = E.suggest_fields(an["plain"], "LUOT" in an["series"], t.get("fields"))
    t.setdefault("turns", {})
    t["turns"].setdefault("day_label", "Người dạy")
    t["turns"].setdefault("hoc_label", "Người học")
    t.setdefault("defaults", {})
    if "LUOT" in an["series"]:
        t["defaults"].setdefault("POS_DAY", "LEFT")
        t["defaults"].setdefault("POS_HOC", "RIGHT")
    open(os.path.join(TYPES, slug(t["id"]) + ".txt"), "w", encoding="utf-8").write(script)
    t["updated"] = int(time.time())
    jwrite(type_path(t["id"]), t)
    return t


def create_type(b):
    script = b.get("script", "")
    name = (b.get("name") or "").strip() or "Loại mới"
    t = {"id": slug(name) + "-" + uuid.uuid4().hex[:4], "name": name, "builtin": False, "fields": b.get("fields") or [], "turns": b.get("turns") or {},
         "defaults": b.get("defaults") or {}, "created": int(time.time())}
    return _finish_type(t, script)


def update_type(tid, b):
    t = jread(type_path(tid))
    if not t:
        raise ValueError("Không tìm thấy loại dự án")
    for k in ("name", "fields", "turns", "defaults"):
        if k in b:
            t[k] = b[k]
    return _finish_type(t, b.get("script") or type_text(tid))


def refresh_builtin_scripts():
    """Script có sẵn trong templates\ được cập nhật (prompt mới) -> cập nhật loại dự án có sẵn tương ứng, giữ nguyên nhãn trường đã sửa."""
    for tid, c in BUILTIN.items():
        t = jread(type_path(tid))
        if not t:
            continue
        script = open(os.path.join(TPL, c["file"]), encoding="utf-8").read()
        try:
            same = type_text(tid) == script
        except OSError:
            same = False
        if not same:
            _finish_type(t, script)


def seed_types():
    if list_types():
        refresh_builtin_scripts()
        return
    for tid, c in BUILTIN.items():
        script = open(os.path.join(TPL, c["file"]), encoding="utf-8").read()
        an = E.analyze_script(script)
        fields = E.suggest_fields(an["plain"], "LUOT" in an["series"])
        for f in fields:
            if f["key"] in c["labels"]:
                f["label"] = c["labels"][f["key"]]
        _finish_type({"id": tid, "name": c["name"], "builtin": True, "fields": fields, "turns": c["turns"], "defaults": c["defaults"], "created": int(time.time())}, script)


def blank_variant(tid, name="Biến thể 1"):
    t = get_type(tid)
    v = {"name": name}
    for f in t["fields"]:
        v[f["key"]] = f.get("default", "")
    for pre, n in t.get("series", {}).items():
        v[pre] = [] if pre == "LUOT" else [""] * n
    v.update(t.get("defaults", {}))
    return v


def new_project(name, tid, variants=None):
    pid = slug(name) + "-" + uuid.uuid4().hex[:4]
    p = {"id": pid, "name": name, "template": tid, "variants": variants or [blank_variant(tid)], "refs": [], "created": int(time.time())}
    for v in p["variants"]:
        for k, val in get_type(tid).get("defaults", {}).items():
            v.setdefault(k, val)
    save_project(p)
    return p


def seed():
    seed_types()
    if any(f.endswith(".json") for f in os.listdir(PROJ)):
        return
    for fname, tid, name in (("talka-phone.json", "talka-phone", "Talka - nấu ăn"), ("langlearn-turns.json", "split-doi-thoai", "LangLearn - chia đôi")):
        src = jread(os.path.join(PRODUCTION, "variants", fname))
        if src:
            new_project(name, tid, src)


def project_path(pid):
    return os.path.join(PROJ, slug(pid) + ".json")


def load_project(pid):
    return jread(project_path(pid))


# ------------------------------------------------------------------ kho nhân vật / kho bot có sẵn
# SAMPLE/_chung/kho-nhan-vat/danh-muc.json: mã -> ảnh (Google Drive). Biến thể chỉ cần ghi MÃ ở "refs" (vd. "NGUOI_HOC": "NU-30-45-AUMY-05"):
# Studio lấy ảnh trong kho (anh/<MÃ>.webp; máy chưa có thì tự tải theo danh mục) và gắn làm ảnh tham chiếu của nhân vật đó.
KHO_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "SAMPLE", "_chung", "kho-nhan-vat"))
_KHO = {"mt": 0, "items": {}, "mod": None}
_KHO_LOCK = threading.Lock()
# Phần người dùng tự thêm (ảnh + thể loại mới) nằm ở DATA/kho-them; kho_chung.py gộp hai phần, dùng chung cho Studio, Claude và tra-ma.py / video-moi.py.
os.environ.setdefault("LUO_STUDIO_DATA", DATA)   # để kho_chung và các công cụ Claude gọi nhìn đúng thư mục dữ liệu này
if KHO_DIR not in sys.path:
    sys.path.append(KHO_DIR)
import kho_chung as KC  # noqa: E402


def kho_items():
    mt = KC.dau_moc()
    if mt != _KHO["mt"]:
        _KHO.update(items={r["ma"].upper(): r for r in KC.tat_ca()}, mt=mt)
    return _KHO["items"]


def kho_public():
    """Danh mục cho giao diện: bỏ link Drive, thêm "pl" (chữ phân loại) và "v" (đổi khi thay ảnh, để trình duyệt tải lại)."""
    tl = KC.the_loai()
    return [dict({k: v for k, v in r.items() if k not in ("link", "drive_id", "file")}, pl=KC.phan_loai(r, tl), v=r.get("tao", 0)) for r in kho_items().values()]


def kho_code(s):
    """Chuỗi là một mã trong kho (không phân biệt hoa thường) -> mã chuẩn; không phải mã -> None. Chuỗi CÓ DẠNG mã (NAM-/NU-/BOT-...) mà không có trong kho -> ValueError."""
    s = str(s or "").strip().upper()
    if not re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)+", s):
        return None
    if s in kho_items():
        return s
    if re.match(r"(NAM|NU|BOT)-", s) or s.split("-")[0] in {t["tien_to"] for t in KC.the_loai()}:
        raise ValueError(f"mã {s} không có trong kho ảnh")
    return None


def kho_file(code):
    """Đường dẫn ảnh của một mã trong kho; chưa có trên máy thì tải về theo danh mục."""
    if kho_items()[code].get("them"):   # ảnh người dùng tự thêm: nằm sẵn trên máy
        p = KC.anh_them(kho_items()[code])
        if not os.path.isfile(p):
            raise ValueError(f"{code}: mất file ảnh trong kho")
        return p
    if _KHO["mod"] is None:
        with _KHO_LOCK:   # tab Kho nhân vật xin hàng chục ảnh cùng lúc: chỉ một luồng nạp module, và chỉ gán sau khi nạp XONG
            if _KHO["mod"] is None:   # (trước đây gán trước khi nạp xong -> các luồng khác gọi hàm chưa tồn tại -> ảnh lỗi 404)
                import importlib.util
                sp = importlib.util.spec_from_file_location("kho_tai_anh", os.path.join(KHO_DIR, "tai-anh.py"))
                mod = importlib.util.module_from_spec(sp)
                sp.loader.exec_module(mod)
                _KHO["mod"] = mod
    return _KHO["mod"].tai(kho_items()[code])


def kho_thumb(code, src):
    """Ảnh thu nhỏ (rộng 360px, JPEG) của một ảnh kho, lưu đệm trong thư mục dữ liệu; lỗi (thiếu Pillow...) thì trả ảnh gốc."""
    dst = os.path.join(DATA, "kho-thumb", code + ".jpg")
    try:
        if os.path.isfile(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
            return dst
        from PIL import Image
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im = Image.open(src)
        im.thumbnail((360, 720))
        if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info:   # ảnh nền trong suốt (logo, đạo cụ): lót xám nhạt thay vì đen
            im = im.convert("RGBA")
            im = Image.alpha_composite(Image.new("RGBA", im.size, (226, 226, 226, 255)), im)
        im = im.convert("RGB")
        im.save(dst + ".tmp", "JPEG", quality=82)
        os.replace(dst + ".tmp", dst)
        return dst
    except Exception:  # noqa: BLE001
        return src


def _download_image(url, dest_dir, cache):
    """Tải ảnh từ link (link ảnh trực tiếp, hoặc trang xem ảnh như prnt.sc: lấy og:image) vào dest_dir. Trả về (tên tệp, loại)."""
    orig = url
    if orig in cache:
        return cache[orig]
    m = re.search(r"drive\.google\.com/(?:file/d/|open\?id=|uc\?(?:[^#]*&)?id=)([\w-]{20,})", url)
    if m:   # link chia sẻ Google Drive (.../file/d/<id>/view) là trang HTML, chỉ có ảnh thu nhỏ: đổi sang link tải thẳng
        url = f"https://drive.google.com/uc?export=download&id={m.group(1)}"
    elif not re.match(r"^[a-z]+://", url, re.I):   # đường dẫn ảnh trên máy: tuyệt đối, hoặc tương đối từ thư mục gốc (vd. SAMPLE/<thể loại>/anh/robot.webp)
        p = url if os.path.isabs(url) else os.path.join(HERE, "..", "..", url)
        if not os.path.isfile(p):
            raise ValueError(f"không thấy tệp ảnh {url}")
        url = "file:///" + os.path.abspath(p).replace("\\", "/")
    hdr = {"User-Agent": "Mozilla/5.0"}
    for _ in range(2):
        with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=30) as r:
            raw = r.read(15 * 1024 * 1024 + 1)
        if len(raw) > 15 * 1024 * 1024:
            raise ValueError("ảnh quá lớn (tối đa 15MB)")
        ext = ".png" if raw[:8] == b"\x89PNG\r\n\x1a\n" else ".jpg" if raw[:3] == b"\xff\xd8\xff" else ".webp" if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP" else ""
        if ext:
            break
        m = re.search(rb'(?:og|twitter):image"?\s+content="([^"]+)', raw) or re.search(rb'content="([^"]+)"\s+(?:property|name)="(?:og|twitter):image"', raw)
        if not m:
            raise ValueError("link không phải ảnh")
        url = urllib.parse.urljoin(url, m.group(1).decode("utf-8", "ignore").replace("&amp;", "&"))
    else:
        raise ValueError("link không phải ảnh")
    os.makedirs(dest_dir, exist_ok=True)
    fn = uuid.uuid4().hex[:10] + ext
    open(os.path.join(dest_dir, fn), "wb").write(raw)
    cache[orig] = (fn, "image")
    return cache[orig]


def attach_ref_links(p):
    """Biến thể (từ file JSON/CSV hoặc giao diện) có thể gắn ảnh tham chiếu bằng link: "refs": {"NGUOI_DAY": ["https://..."]} hoặc [{"url": "..."}].
    Tải ảnh về thư mục tài sản của dự án và đổi thành {type, file, name} giống ảnh đính kèm từ giao diện. Link lỗi: giữ nguyên kèm "error" để nhìn thấy."""
    d = os.path.join(DATA, "assets", slug(p["id"]))
    cache = {}
    for v in p.get("variants", []):
        refs = v.get("refs")
        if not isinstance(refs, dict):
            continue
        for key, items in list(refs.items()):
            if isinstance(items, (str, dict)):
                items = [items]
            out = []
            for it in items or []:
                if isinstance(it, str):
                    it = {"url": it}
                if it.get("ma") and not it.get("url"):   # {"ma": "<mã kho>"}
                    it = dict(it, url=it["ma"])
                if it.get("url") and not it.get("file"):
                    try:
                        code = kho_code(it["url"])
                        if code:   # mã trong kho nhân vật / kho bot: lấy ảnh của kho, tên hiển thị = mã
                            fn, typ = _download_image(kho_file(code), d, cache)
                            it = {"type": typ, "file": fn, "name": code, "kho": code}
                            out.append(it)
                            continue
                        fn, typ = _download_image(it["url"], d, cache)
                        it = {"type": typ, "file": fn, "name": it.get("name") or it["url"].rstrip("/").rsplit("/", 1)[-1], "url": it["url"]}
                    except Exception as e:  # noqa: BLE001 - link hỏng không được làm hỏng cả dự án
                        it = dict(it, error=str(e)[:120])
                out.append(it)
            refs[key] = out


def save_project(p):
    attach_ref_links(p)
    p["updated"] = int(time.time())
    jwrite(project_path(p["id"]), p)


def project_summary(p):
    return {"id": p["id"], "name": p["name"], "template": p["template"], "variants": len(p["variants"]), "updated": p.get("updated", 0),
            "turns": max((len(v.get("LUOT", [])) for v in p["variants"]), default=0)}


# ------------------------------------------------------------------ hàng đợi
# Mỗi mục = một biến thể cần gen (kind "gen") hoặc một lần hậu kỳ (kind "post"). Người dùng thêm vào hàng đợi, sang tab Chạy tick và bấm Bắt đầu.
QUEUE = []
BATCH = {"state": "idle", "started": 0.0, "ended": 0.0, "ids": [], "parallel": 1}
QUOTA = {"hit": 0.0}   # lần cuối Muse báo hết hạn mức
ICANCEL = {}     # id mục đang chạy -> ItemCancel (dừng riêng một mục)
PENDING = []     # id mục đang chờ luồng trống (thứ tự bấm chạy)
ACTIVE = set()   # id mục đang chạy (gen chiếm luồng; hậu kỳ chạy riêng, không chiếm luồng)
WAKE = {"t": 0.0}   # lúc hẹn gọi lại schedule() cho mục tự chạy lại sau lỗi (retry_at)
AUTO_DELAY = 120    # lỗi không phải do tài khoản: chạy lại sau 2 phút, 4 phút, 6 phút…
# Lỗi cố định (kịch bản / dự án sai): chạy lại cũng lỗi y như vậy, không tự xếp lại hàng chờ
NO_RETRY_RE = re.compile(r"Thiếu khối|lượt thoại nhưng script cần|Dự án đã bị xoá|Biến thể đã bị xoá|Không tìm thấy dự án|ffmpeg: |ffprobe: |No such file|Permission denied")


class ItemCancel:
    def __init__(self):
        self.ev = threading.Event()

    def is_set(self):
        return self.ev.is_set()

QFILE = os.path.join(DATA, "queue.json")


def run_dir(pid, vname):
    return os.path.join(RUNS, slug(pid), slug(vname))


def busy():
    return bool(ACTIVE or PENDING)


def qsave():
    with LOCK:
        keep = [{k: v for k, v in it.items() if k not in ("log", "_requeue", "_prev_trace", "_trace_n")} for it in QUEUE]
    try:
        jwrite(QFILE, {"items": keep})
    except OSError:
        pass


def qload():
    d = jread(QFILE, {}) or {}
    for it in d.get("items", []):
        if it.get("state") == "running":
            it["state"] = "stopped"
        elif it.get("state") == "waiting":
            it["state"] = "queued"
        it["log"] = []
        QUEUE.append(it)


def qfind(iid):
    return next((x for x in QUEUE if x["id"] == iid), None)


def qlog(it, msg, level="info"):
    with LOCK:
        it["log"].append({"t": time.strftime("%H:%M:%S"), "msg": msg, "level": level})
        del it["log"][:-120]


def queue_add(pid, names):
    p = load_project(pid)
    if not p:
        raise RuntimeError("Không tìm thấy dự án")
    T = get_type(p["template"])
    added = []
    with LOCK:
        for name in names:
            v = next((x for x in p["variants"] if x["name"] == name), None)
            if not v:
                continue
            old = next((x for x in QUEUE if x["kind"] == "gen" and x["project"] == pid and x["variant"] == name), None)
            if old and old["state"] == "running":
                continue
            if old:
                QUEUE.remove(old)
            total = len(v.get("LUOT", [])) or (T.get("series") or {}).get("LUOT") or T.get("scenes") or 0
            it = {"id": uuid.uuid4().hex[:8], "kind": "gen", "project": pid, "pname": p["name"], "variant": name, "state": "queued", "scenes": [], "total": total,
                  "raw": "", "final": "", "error": "", "added": time.time(), "started": 0.0, "ended": 0.0, "elapsed": 0.0, "log": []}
            QUEUE.append(it)
            added.append(it["id"])
    qsave()
    return added


def queue_remove(ids):
    with LOCK:
        for iid in ids:
            it = qfind(iid)
            if it and it["state"] != "running":
                if iid in PENDING:
                    PENDING.remove(iid)
                QUEUE.remove(it)
    qsave()


def queue_view():
    with LOCK:
        items = []
        for it in QUEUE:
            c = {k: v for k, v in it.items() if k not in ("_prev_trace", "_trace_n")}
            c["log"] = it["log"][-40:]
            # trace từng bước nặng: không gửi theo mỗi lần hỏi hàng đợi, giao diện lấy riêng qua /api/queue/trace khi bấm xem
            c["scenes"] = [{k: v for k, v in sc.items() if k != "trace"} for sc in it.get("scenes", [])]
            items.append(c)
        return {"items": items, "batch": dict(BATCH), "now": time.time(), "busy": busy()}


TRACE_STEP = {"image": "Gen ảnh", "video": "Gen video", "cut": "Cắt & kiểm tra"}
TRACE_MAX = 80   # số dòng trace tối đa mỗi cảnh (bỏ dòng cũ nhất)


def _trace_scene(it, sc, kw):
    """Ghi trace từng bước của một cảnh (gọi trong LOCK, trước khi cập nhật sc): mỗi lần cảnh đổi bước (trạng thái hoặc ghi chú, vd. "thử lại 1/2",
    "kiểm tra giọng") thì đóng bước cũ (ghi thời lượng) và mở bước mới. Chỉ đổi % tiến độ thì không tính là bước mới."""
    now = time.time()
    tr = sc.setdefault("trace", [])
    st = kw.get("state", sc.get("state"))
    note = kw["note"] if "note" in kw else (sc.get("note", "") if st == sc.get("state") else "")
    if "state" not in kw and "note" not in kw:
        return
    cur = tr[-1] if tr and tr[-1].get("open") else None
    key = [st, note or ""]
    if cur and cur.get("key") == key:
        return
    if cur:
        cur["d"] = round(now - cur["t"], 2)
        cur.pop("open", None)
    if st in TRACE_STEP:
        if tr and tr[-1].get("prev"):   # dòng đầu tiên của lần chạy này sau trace của lần trước
            tr.append({"t": now, "sep": True, "step": "Chạy lại / chạy tiếp"})
        tr.append({"t": now, "key": key, "step": TRACE_STEP[st] + (f" · {note}" if note else ""), "open": True, "api": []})
        it["_trace_n"] = sc["n"]
    del tr[:-TRACE_MAX]


def _trace_close(it):
    """Video dừng / lỗi giữa chừng: đóng bước đang mở của mọi cảnh (ghi thời lượng tới lúc dừng và kết quả của video)."""
    now = time.time()
    why = ("lỗi tài khoản, đổi tài khoản" if it.get("_requeue") == 0 else "lỗi, tự chạy lại") if "_requeue" in it else         {"stopped": "dừng", "error": "lỗi"}.get(it.get("state"), it.get("state") or "")
    with LOCK:
        for sc in it.get("scenes", []):
            for r in sc.get("trace") or []:
                if r.get("open"):
                    r["d"] = round(now - r["t"], 2)
                    r.pop("open", None)
                    r["end"] = why


def _emit_for(it):
    def emit(ev, **kw):
        with LOCK:
            if ev == "scene_init":
                prev = it.pop("_prev_trace", None) or {}
                it["scenes"] = kw["scenes"]
                for sc in it["scenes"]:   # chạy tiếp: giữ trace của lần chạy trước (đánh dấu "prev") để vẫn xem được cảnh đã xong
                    old = prev.get(sc["n"]) or prev.get(str(sc["n"]))
                    if old:
                        sc["trace"] = [dict(r, prev=True) for r in old if not r.get("open")]
            elif ev == "trace":   # một lệnh gen của Api.generate: gắn vào bước đang mở của cảnh đang chạy
                sc = next((x for x in it.get("scenes", []) if x["n"] == it.get("_trace_n")), None)
                tr = (sc or {}).get("trace") or []
                step = tr[-1] if tr and tr[-1].get("open") else None
                if step is None and sc is not None:
                    step = {"t": kw["api"].get("t0", time.time()), "step": "Gen", "api": []}
                    tr.append(step)
                    sc["trace"] = tr
                if step is not None:
                    step.setdefault("api", []).append(kw["api"])
            elif ev == "scene":
                sc = next((x for x in it["scenes"] if x["n"] == kw["n"]), None)
                if sc:
                    _trace_scene(it, sc, kw)
                    st = kw.get("state")
                    if st in ("image", "video", "cut", "done") and not sc.get("t0"):
                        sc["t0"] = time.time()
                    if st == "done":
                        sc["t1"] = time.time()
                    sc.update({k: val for k, val in kw.items() if k != "n"})
            elif ev == "item":   # thông tin của cả video (vd. tài khoản Muse đã ghim)
                it.update(kw)
            elif ev == "log":
                qlog(it, kw["msg"], kw.get("level", "info"))
    return emit


def gen_item(it, cx):
    p = load_project(it["project"])
    if not p:
        raise RuntimeError("Dự án đã bị xoá")
    v = next((x for x in p["variants"] if x["name"] == it["variant"]), None)
    if not v:
        raise RuntimeError("Biến thể đã bị xoá hoặc đổi tên")
    for k, val in get_type(p["template"]).get("defaults", {}).items():
        v.setdefault(k, val)
    s = settings()
    opts = {"api_url": s["api_url"], "api_key": api_key(), "timeout": int(s["timeout"]), "retries": int(s["retries"]), "cut": bool(s["cut"]),
            "speedfix": bool(s.get("speedfix", True)), "speed_max": float(s.get("speed_max", 1.25)), "chat_every": int(s.get("chat_every", 1)), "normalize": bool(s.get("normalize", True)), "color_mode": str(s.get("color_mode", "anchor")), "color_strength": float(s.get("color_strength", 1.0)), "video_char_refs": bool(s.get("video_char_refs", True)), "listen_mode": str(s.get("listen_mode", "idle")), "check_overlap": effective_check_overlap(it, s), "overlap_retries": int(s.get("overlap_retries", 5)), "mouth_sens": str(s.get("mouth_sens", "normal")), "precise_cut": bool(s.get("precise_cut", True)), "muse_directive": bool(s.get("muse_directive", True)), "check_camera": bool(s.get("check_camera", True)), "voice_split": bool(s.get("voice_split", True)), "listen_parallel": bool(s.get("listen_parallel", False)),"cut_margin": float(s.get("cut_margin", 0.5)),
            "only": None, "scene_notes": dict(it.get("notes") or {}), "refs": p.get("refs", []), "field_labels": {f["key"]: f.get("label", f["key"]) for f in get_type(p["template"]).get("fields", [])}, "field_groups": {f["key"]: f.get("group", "other") for f in get_type(p["template"]).get("fields", [])}, "assets_dir": os.path.join(DATA, "assets", slug(it["project"]))}
    cp = custom_post(p)   # thể loại có wireframe bố cục riêng (types/<mã>/assets/layout.png) thì gửi kèm lệnh gen ảnh khung đầu
    if cp and os.path.exists(os.path.join(os.path.dirname(cp), "assets", "layout.png")):
        opts["layout_ref"] = os.path.join(os.path.dirname(cp), "assets", "layout.png")
    # Một video = một tài khoản Muse: mọi cảnh ghim vào cùng tài khoản; chạy tiếp thì ưu tiên tài khoản cũ.
    # Người dùng chọn tay tài khoản (account_pick) thì ép đúng tài khoản đó; tài khoản vừa lỗi với video (avoid) thì không chọn lại.
    pick = (it.get("account_pick") or {}).get("id")
    avoid = [a for a in (it.get("avoid") or []) if a and a != pick]
    old = it.get("account_id")
    opts["pin"], opts["pin_prefer"] = f"video-{it['id']}", pick or (old if old not in avoid else None)
    E.PIN_EXTRA[opts["pin"]] = {"pin_account": pick, "pin_avoid": avoid}
    if pick:
        qlog(it, f"Gen bằng tài khoản chọn tay: {(it.get('account_pick') or {}).get('name') or pick}")
    emit = _emit_for(it)
    E._TL.trace = emit   # Api.generate ghi từng lệnh gen vào trace của cảnh (cùng luồng với run_variant)
    try:
        E.run_variant(v, template_text(p["template"]), run_dir(it["project"], it["variant"]), opts, emit, cx)
    finally:
        E._TL.trace = None
        E.PIN_EXTRA.pop(opts["pin"], None)
        E.release_pin(opts, opts["pin"])
    it["raw"] = "raw.mp4"


def safe_name(name):
    """Tên file hợp lệ trên Windows, giữ nguyên tên biến thể (vd. nam-latin-30-40-mat3)."""
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "-", str(name)).strip(" .")
    return s or "video"


def export_final(pid, vname, project_name, final):
    """Bản cuối mang TÊN BIẾN THỂ: file `<tên biến thể>.mp4` cạnh final.mp4 và một bản trong thư mục xuất (mặc định data/exports/<tên dự án>/). Dùng hard link để không tốn thêm dung lượng."""
    def put(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        try:
            os.remove(dst)
        except OSError:
            pass
        try:
            os.link(final, dst)
        except OSError:
            shutil.copy2(final, dst)
        return dst
    fn = safe_name(vname) + ".mp4"
    put(os.path.join(os.path.dirname(final), fn))
    base = settings().get("export_dir") or os.path.join(DATA, "exports")
    return put(os.path.join(base, safe_name(project_name), fn))


def _pcm(path, ss=0.0, t=None):
    """Âm thanh mono 16 kHz của file (float32 -1..1), tuỳ chọn một đoạn."""
    import numpy as np
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.3f}"] if ss else []) + ["-i", path] + (["-t", f"{t:.3f}"] if t else []) + ["-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"]
    d = E.crun(cmd, capture_output=True).stdout
    return np.frombuffer(d[: len(d) // 2 * 2], np.int16).astype(np.float32) / 32768.0


def _match_start(ref, sig, expect, span=1.0, sr=16000):
    """Vị trí (giây) trong `sig` nơi đoạn âm thanh `ref` (đầu một clip) xuất hiện, tìm quanh `expect` ± span bằng tương quan chéo chuẩn hoá. None nếu không khớp rõ."""
    import numpy as np
    lo = max(0, int((expect - span) * sr))
    hi = min(len(sig), int((expect + span) * sr) + len(ref))
    seg = sig[lo:hi]
    if len(ref) < sr // 2 or len(seg) < len(ref) or float(np.abs(ref).max()) < 0.01:
        return None
    n = 1 << (len(seg) + len(ref)).bit_length()
    corr = np.fft.irfft(np.fft.rfft(seg, n) * np.conj(np.fft.rfft(ref, n)), n)[: len(seg) - len(ref) + 1]
    cs = np.concatenate(([0.0], np.cumsum(seg.astype(np.float64) ** 2)))
    win = cs[len(ref):len(ref) + len(corr)] - cs[:len(corr)]
    ncc = corr / (np.sqrt(win * float((ref.astype(np.float64) ** 2).sum())) + 1e-9)
    i = int(np.argmax(ncc))
    return (lo + i) / sr if ncc[i] > 0.5 else None


def scene_marks(d, raw):
    """Ghi scenes.json = [{turn, start, end}] mốc (giây) của từng cảnh trong raw.mp4. Mốc dự kiến tính từ độ dài các clip scene<N>_cut.mp4 (hiệu chỉnh theo độ dài raw.mp4),
    rồi tinh chỉnh bằng cách khớp âm thanh đầu mỗi clip với raw.mp4 (độ dài clip chỉ cho mốc lệch tới ~0,7 giây ở vài cảnh, đã đo). Trả về đường dẫn file, hoặc None nếu thiếu clip."""
    try:
        clips, durs, n = [], [], 1
        while os.path.exists(os.path.join(d, f"scene{n}_cut.mp4")):
            clips.append(os.path.join(d, f"scene{n}_cut.mp4"))
            durs.append(E.video_duration(clips[-1]))
            n += 1
        total = sum(durs)
        if not durs or total <= 0 or not os.path.exists(raw):
            return None
        rawdur = E.duration(raw)
        k = rawdur / total
        if not 0.97 <= k <= 1.03:
            return None   # raw.mp4 không khớp các clip (đã sửa tay?): không dùng mốc theo cảnh
        starts, t = [], 0.0
        for du in durs:
            starts.append(t * k)
            t += du
        try:
            sig = _pcm(raw)
            for i in range(1, len(clips)):   # cảnh 1 luôn bắt đầu ở 0
                ref = _pcm(clips[i], t=2.0)
                m = _match_start(ref, sig, starts[i])
                if m is not None and abs(m - starts[i]) <= 1.0:
                    starts[i] = m
            starts = [starts[0]] + [max(starts[i], starts[i - 1] + 0.3) for i in range(1, len(starts))]   # luôn tăng dần
        except Exception:  # noqa: BLE001 - khớp âm thanh lỗi: dùng mốc tính từ độ dài clip
            pass
        marks = [{"turn": i, "start": round(starts[i], 3), "end": round(starts[i + 1] if i + 1 < len(starts) else rawdur, 3)} for i in range(len(starts))]
        for i, m in enumerate(marks):   # cảnh có đoạn không lời ghép trước (trường "Mở đầu"): lời nói bắt đầu sau đoạn đó
            try:
                pre = float(open(clips[i] + ".pre").read().strip())
                m["speech"] = round(min(m["end"] - 0.3, m["start"] + pre * k), 3)
            except (OSError, ValueError):
                pass
        path = os.path.join(d, "scenes.json")
        jwrite(path, marks)
        return path
    except (OSError, RuntimeError, ValueError):
        return None


def custom_post(p):
    """Hậu kỳ riêng theo thể loại video: app/production/types/<mã thể loại>/post.py (mã trùng tên thư mục SAMPLE/<mã thể loại>).
    Thứ tự: khoá "post" trong file loại; dòng "loai: <mã>" trong khối [HAU KY] của kịch bản; với Talka bảng từ vựng (kịch bản cũ chưa khai báo):
    tên loại bắt đầu bằng KICH-BAN-TALKA hoặc kịch bản dùng token {{NEN_BANG}} và {{NEN_PHO}}."""
    tid = p.get("template") or ""
    try:
        t = jread(type_path(tid)) or {}
    except (OSError, ValueError):
        t = {}
    name = t.get("post") or ""
    if not name:   # chưa khai báo trong file loại: kịch bản tự khai báo, hoặc nhận theo tên loại / token (user có thể đặt tên loại tuỳ ý khi nhập)
        try:
            script = template_text(tid) or ""
        except Exception:  # noqa: BLE001
            script = ""
        m = re.search(r"^\[HAU KY\]:[ \t]*\r?\n(?:(?!\[)[^\n]*\n)*?[ \t]*loai:[ \t]*([\w-]+)", script + "\n", re.M)   # khối [HAU KY] có dòng "loai: <mã thể loại>"
        if m:
            name = m.group(1)
        elif tid.upper().startswith("KICH-BAN-TALKA") or (("{{NEN_BANG}}" in script or "{{NEN_XANH}}" in script) and "{{NEN_PHO}}" in script):
            name = "talka-bang-tu-vung"
    name = {"talka_vocab": "talka-bang-tu-vung"}.get(name, name)   # tên cũ
    path = os.path.join(PRODUCTION, "types", name, "post.py") if name else ""
    return path if path and os.path.exists(path) else ""


def post_item(it, opts, cx):
    s = settings()
    p = load_project(it["project"])
    v = next(x for x in p["variants"] if x["name"] == it["variant"])
    d = run_dir(it["project"], it["variant"])
    raw, final = os.path.join(d, "raw.mp4"), os.path.join(d, "final.mp4")
    body = os.path.join(d, "body.mp4")
    if opts.get("rebrand") and os.path.exists(body) and os.path.getmtime(body) >= os.path.getmtime(raw):   # đã có bản hậu kỳ chưa gắn thương hiệu: chỉ ghép + gắn lại, không chạy lại phụ đề
        qlog(it, "Dùng lại bản hậu kỳ đã có, chỉ ghép và gắn thương hiệu")
        _relink(body, final)
        _brand(it, p, final, cx)
        return _finish_post(it, final)
    cp = custom_post(p)
    if cp:
        sc_file = scene_marks(d, raw)
        if not sc_file:
            raise RuntimeError("Hậu kỳ riêng cần mốc cảnh (thiếu clip scene*_cut.mp4)")
        vfile = os.path.join(d, "variant.json")
        jwrite(vfile, v)   # hậu kỳ riêng lấy từ vựng / lời quảng cáo từ chính biến thể này
        cmd = [sys.executable, "-I", cp, raw, "--scenes", sc_file, "--out", final, "--variant", vfile]
        qlog(it, "Hậu kỳ riêng: " + os.path.basename(os.path.dirname(cp)))
        _run_post(it, cmd, final, cx)
        _brand(it, p, final, cx)
        return _finish_post(it, final)
    subs = E.subs_from_variant(v, auto_hook=bool(s.get("fx_hook", True)))
    if not subs and os.path.exists(os.path.join(d, "script.txt")):   # loại dự án không dùng LUOT (vd. lồng tiếng ngoài khung): phụ đề lấy từ trường Voice của script đã gen
        subs = E.subs_from_script(open(os.path.join(d, "script.txt"), encoding="utf-8").read())
    jwrite(os.path.join(d, "subs.json"), subs)
    text = " ".join(u["t"] for u in subs)
    model = opts.get("whisper") or s.get("whisper", "auto")
    if model == "auto":
        model = "medium" if re.search(r"[¿¡áéíóúñüàèìòùâêôãõç]", text, re.I) else "small.en"
    cmd = [sys.executable, "-I", os.path.join(PRODUCTION, "postprocess.py"), raw, "--subs", os.path.join(d, "subs.json"), "--out", final, "--no-tighten", "--model", model]
    logo, endcard, topbar = opts.get("logo") or s["logo"], opts.get("endcard") or s["endcard"], opts.get("topbar") or s["topbar"]
    if _branding(p):
        logo = endcard = topbar = ""
    if logo and os.path.exists(logo):
        cmd += ["--logo-mov" if logo.lower().endswith((".mov", ".webm")) else "--topbar", logo]
    elif topbar and os.path.exists(topbar):
        cmd += ["--topbar", topbar]
    else:
        cmd += ["--no-topbar"]
    cmd += ["--endcard", endcard] if endcard and os.path.exists(endcard) else ["--no-endcard"]
    if opts.get("ding", s.get("fx_ding")):
        cmd.append("--ding")
    if opts.get("pop", s.get("fx_pop")):
        cmd.append("--pop")
    if s.get("fx_hook", True):
        cmd.append("--hook-fx")
    sc_file = scene_marks(d, raw)   # mốc từng cảnh trong raw.mp4: căn phụ đề theo từng cảnh (video trộn ngôn ngữ không bị lệch dây chuyền)
    if sc_file:
        cmd += ["--scenes", sc_file]
    qlog(it, "Hậu kỳ: " + os.path.basename(final))
    _run_post(it, cmd, final, cx)
    _brand(it, p, final, cx)
    _finish_post(it, final)


def _branding(p):
    """Cài đặt thương hiệu của dự án đã bật và còn file nào dùng được: {fly, logo, intro, outro, logo_pos, logo_size, logo_text} hoặc {}."""
    b = p.get("branding") or {}
    if not b.get("enabled"):
        return {}
    out = {k: (b.get(k) or "") for k in ("fly", "logo", "intro", "outro")}
    out.update(logo_pos=b.get("logo_pos") or "tl", logo_size=b.get("logo_size") or 9, logo_text=b.get("logo_text") or "", fly_opacity=16 if b.get("fly_opacity") in (None, "") else b["fly_opacity"], extra_dir=b.get("extra_dir") or "")
    return out if any(out[k] and os.path.exists(out[k]) for k in ("fly", "logo", "intro", "outro", "extra_dir")) else {}


def _relink(src, dst):
    """dst thành bản của src (hard link, khác ổ đĩa thì chép). Không đụng tới các file khác đang link tới dst cũ."""
    if os.path.abspath(src) == os.path.abspath(dst):
        return
    tmp = dst + ".link"
    if os.path.exists(tmp):
        os.remove(tmp)
    try:
        os.link(src, tmp)
    except OSError:
        shutil.copy2(src, tmp)
    os.replace(tmp, dst)


def _natural(s):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", s)]


def extra_pairs(p):
    """Khớp video trong thư mục "Video ghép thêm" với biến thể: trùng tên trước, phần còn lại lần lượt theo thứ tự (biến thể theo dự án, file theo tên tự nhiên).
    Trả về ({tên biến thể: {"file", "how"}}, [file không dùng tới])."""
    folder = (p.get("branding") or {}).get("extra_dir") or ""
    if not folder or not os.path.isdir(folder):
        return {}, []
    files = sorted((f for f in os.listdir(folder) if f.lower().endswith((".mp4", ".mov", ".m4v", ".webm")) and os.path.isfile(os.path.join(folder, f))), key=_natural)
    by_name = {}
    for f in files:
        by_name.setdefault(slug(os.path.splitext(f)[0]).lower(), f)
    names = [v["name"] for v in p.get("variants", [])]
    out, used = {}, set()
    for n in names:
        f = by_name.get(slug(n).lower())
        if f and f not in used:
            out[n] = {"file": os.path.join(folder, f), "how": "tên"}
            used.add(f)
    rest = [f for f in files if f not in used]
    for n in (x for x in names if x not in out):
        if not rest:
            break
        f = rest.pop(0)
        out[n] = {"file": os.path.join(folder, f), "how": "thứ tự"}
    return out, rest


def extra_preview(p):
    pairs, unused = extra_pairs(p)
    rows = []
    for v in p.get("variants", []):
        m = pairs.get(v["name"]) or {}
        rows.append({"variant": v["name"], "file": os.path.basename(m.get("file", "")), "how": m.get("how", ""), "ready": os.path.exists(os.path.join(run_dir(p["id"], v["name"]), "raw.mp4"))})
    return {"rows": rows, "unused": unused}


def extra_run(p):
    """Ghép lại cho mọi biến thể đã có video thô và có video khớp. Bản có body.mp4 chỉ ghép + gắn thương hiệu; bản cũ chưa có thì chạy lại hậu kỳ một lần (không gen lại, không tốn credit Muse)."""
    pairs, _ = extra_pairs(p)
    started, skipped = 0, []
    for v in p.get("variants", []):
        n = v["name"]
        if n not in pairs or not os.path.exists(os.path.join(run_dir(p["id"], n), "raw.mp4")):
            continue
        try:
            start_post(p["id"], n, {"rebrand": True})
            started += 1
        except RuntimeError as e:
            skipped.append(f"{n}: {e}")
    return {"started": started, "skipped": skipped}


def _brand(it, p, final, cx):
    """Bước cuối của hậu kỳ: [video ghép thêm], logo bay (lặp đến hết video) + logo cố định phủ lên video, rồi nối video giới thiệu app + outro (production/branding.py).
    Giữ body.mp4 = bản hậu kỳ chưa gắn gì, để lần sau đổi video ghép / thương hiệu không phải chạy lại phụ đề và không ghép chồng lên intro, outro."""
    b = _branding(p)
    if not b:
        return
    extra = ""
    if b.get("extra_dir"):
        extra = (extra_pairs(p)[0].get(it["variant"]) or {}).get("file", "")
        if not extra:
            qlog(it, "Không có video ghép thêm khớp với biến thể này, bỏ qua bước ghép", "warn")
    use = {}
    for k in ("fly", "logo", "intro", "outro"):
        f = b[k]
        if f and not os.path.exists(f):
            qlog(it, f"Không thấy file {k} của dự án, bỏ qua: {f}", "warn")
        elif f:
            use[k] = f
    if not use and not extra:
        return
    _relink(final, os.path.join(os.path.dirname(final), "body.mp4"))
    tmp = final + ".brand.mp4"
    cmd = [sys.executable, "-I", os.path.join(PRODUCTION, "branding.py"), final, "--out", tmp]
    if extra:
        cmd += ["--extra", extra]
        qlog(it, "Ghép thêm: " + os.path.basename(extra))
    for k, flag in (("fly", "--fly"), ("logo", "--logo"), ("intro", "--intro"), ("outro", "--outro")):
        if k in use:
            cmd += [flag, use[k]]
    if "fly" in use:
        cmd += ["--fly-opacity", str(b["fly_opacity"])]
    if "logo" in use:
        cmd += ["--logo-pos", str(b["logo_pos"]), "--logo-size", str(b["logo_size"])]
        if b["logo_text"]:
            cmd += ["--logo-text", b["logo_text"]]
    if use:
        qlog(it, "Thương hiệu: " + ", ".join({"fly": "logo bay", "logo": "logo cố định", "intro": "video giới thiệu", "outro": "outro"}[k] for k in use))
    try:
        _run_post(it, cmd, tmp, cx)
        os.replace(tmp, final)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def _run_post(it, cmd, final, cx):
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    for line in proc.stdout:
        line = line.rstrip()
        if line and not cx.is_set():
            qlog(it, line)
        if cx.is_set():
            proc.kill()
            raise E.Cancelled()
    proc.wait()
    if proc.returncode != 0 or not os.path.exists(final):
        raise RuntimeError("Hậu kỳ lỗi, xem nhật ký")


def _finish_post(it, final):
    it["final"] = "final.mp4"
    try:
        out = export_final(it["project"], it["variant"], it.get("pname") or it["project"], final)
        it["export"] = out
        qlog(it, "Đã xuất: " + out)
    except OSError as e:
        qlog(it, f"Không xuất được bản mang tên biến thể: {e}", "warn")


def _discard_inflight(it, hint=True):
    """Dừng giữa chừng: bỏ clip dở của cảnh đang gen để lần tiếp tục tạo lệnh gen mới cho đúng video đó (giữ các cảnh đã xong và ảnh khung đầu)."""
    if it.get("kind") != "gen":
        return
    cur = next((x for x in it.get("scenes", []) if x.get("state") != "done"), None)
    if not cur:
        return
    d = run_dir(it["project"], it["variant"])
    for suffix in ("clip.mp4", "cut.mp4", "last.png"):
        try:
            os.remove(os.path.join(d, f"scene{cur['n']}_{suffix}"))
        except OSError:
            pass
    if hint:   # tự chạy lại / tự đổi tài khoản thì không cần nhắc bấm Chạy tiếp
        qlog(it, f"Đã dừng ở cảnh {cur['n']}. Bấm Chạy tiếp để gen lại video cảnh này và đi tiếp.")


def _run_item(iid):
    it = qfind(iid)
    if not it or it["state"] == "running":
        return
    cx = ICANCEL[iid] = ItemCancel()
    with LOCK:
        it.pop("_requeue", None)
        it.pop("user_stop", None)
        it.update({"state": "running", "error": "", "started": time.time(), "ended": 0.0, "stopping": False, "retry_at": 0})
        if it["kind"] == "gen" and not it.get("only_post"):
            it["_prev_trace"] = {sc["n"]: sc["trace"] for sc in it.get("scenes", []) if sc.get("trace")}
            it["scenes"] = []
        if it["kind"] == "gen":
            it["phase"] = "post" if it.get("only_post") else "gen"
            if not it.get("only_post"):
                it["final"] = ""   # chạy lại từ đầu: bản hậu kỳ cũ không còn đúng với clip mới
    qsave()
    try:
        if it["kind"] == "gen":
            if not it.get("only_post"):
                gen_item(it, cx)
            # Hậu kỳ là bước cuối của chính video này (cùng một mục trong hàng đợi): gen + ghép clip xong thì hậu kỳ luôn, video cuối cùng là bản đã hậu kỳ
            if os.path.exists(os.path.join(run_dir(it["project"], it["variant"]), "raw.mp4")):
                it["phase"] = "post"
                qlog(it, "Hậu kỳ…")
                with E.assembly_slot(lambda: qlog(it, f"Chờ đến lượt hậu kỳ (tối đa {E.ASM_MAX} video hậu kỳ cùng lúc)")):
                    post_item(it, it.get("opts") or {}, cx)
        else:
            with E.assembly_slot(lambda: qlog(it, f"Chờ đến lượt hậu kỳ (tối đa {E.ASM_MAX} video hậu kỳ cùng lúc)")):
                post_item(it, it.get("opts") or {}, cx)
        it["state"] = "done"
        it["auto_tries"], it["avoid"] = 0, []
        qlog(it, "Xong")
    except E.Cancelled:
        it["state"] = "stopped"
        _discard_inflight(it)
    except E.AccountError as e:
        # Lỗi do tài khoản (phiên hỏng, không được tạo video, hết hạn mức): chỉ dừng video này, giữ các cảnh đã xong, bỏ tài khoản lỗi khỏi
        # lựa chọn của video rồi chạy tiếp NGAY bằng tài khoản khác đang bật. Hết tài khoản để đổi thì LUO-API báo lỗi thường -> tự chạy lại sau.
        if e.kind == "quota":
            QUOTA["hit"] = time.time()
        bad = e.account or it.get("account_id")
        if not bad:
            _fail_or_retry(it, e)
        else:
            name = it.get("account") if bad == it.get("account_id") else bad
            with LOCK:
                if (it.get("account_pick") or {}).get("id") == bad:
                    it.pop("account_pick", None)
                    qlog(it, f"Bỏ tài khoản chọn tay {name} vì nó lỗi", "warn")
                av = it.setdefault("avoid", [])
                if bad not in av:
                    av.append(bad)
            it["state"] = "stopped"
            it["error"] = str(e)[:300]
            it["_requeue"] = 0
            _discard_inflight(it, hint=False)
            qlog(it, f"{'Hết hạn mức' if e.kind == 'quota' else 'Lỗi tài khoản'} {name}: {e}. Tự đổi sang tài khoản khác đang bật và chạy tiếp từ cảnh đang dở", "warn")
    except Exception as e:  # noqa: BLE001
        _fail_or_retry(it, e)
    finally:
        _trace_close(it)
        ICANCEL.pop(iid, None)
        it.pop("only_post", None)
        it["phase"] = ""
        it["stopping"] = False
        it["ended"] = time.time()
        it["elapsed"] = round(it["ended"] - it["started"], 1)
        qsave()


def _fail_or_retry(it, e):
    """Lỗi không phải do tài khoản (hoặc không còn tài khoản để đổi): không dừng cả lượt chạy. Video này tạm dừng, giữ các cảnh đã xong và tự
    xếp lại cuối hàng chờ, chạy lại sau vài phút (tối đa cài đặt auto_retry lần), các video khác vẫn chạy tiếp. Lỗi cố định thì báo lỗi luôn."""
    msg = str(e)
    E.log_exc(f"video {it.get('variant')} lỗi: {msg[:120]}")
    n, maxn = int(it.get("auto_tries") or 0), max(0, int(settings().get("auto_retry", 3) or 0))
    if NO_RETRY_RE.search(msg) or n >= maxn or it.get("kind") != "gen":
        it["state"] = "error"
        it["error"] = msg[:300]
        qlog(it, f"Lỗi - {e}" + (f" (đã tự chạy lại {n} lần)" if n else ""), "error")
        return
    delay = AUTO_DELAY * (n + 1)
    it["auto_tries"] = n + 1
    it["state"] = "stopped"
    it["error"] = msg[:300]
    it["avoid"] = []   # vòng sau thử lại mọi tài khoản (cookie có thể đã được sửa, hạn mức có thể đã hồi)
    it["_requeue"] = delay
    _discard_inflight(it, hint=False)
    qlog(it, f"Lỗi - {e}. Tự xếp lại hàng chờ, chạy lại sau {delay // 60} phút (lần {n + 1}/{maxn}); các video khác vẫn chạy tiếp", "warn")


# Cửa sổ ứng dụng: launcher.py đặt "window_proc" = tiến trình cửa sổ nó mở và chờ; "on" = người dùng chọn Chạy nền -> launcher không tắt
# Studio/LUO-API khi cửa sổ đóng mà chạy tiếp tới khi Tắt hẳn (SIGTERM) hoặc tắt máy.
BG = {"on": False, "window_proc": None}


def window_alive():
    p = BG.get("window_proc")
    return p is not None and p.poll() is None


def window_action(action):
    if action == "background":
        BG["on"] = True
        if window_alive():
            threading.Timer(1.0, BG["window_proc"].terminate).start()   # để kịp trả lời trang trước khi đóng cửa sổ
        return {"ok": True, "background": True}
    if action == "quit":
        quit_all = BG.get("quit")   # launcher đặt: tắt LUO-API + trình duyệt con, xoá running.json, thoát
        if os.name == "nt" and not quit_all:
            return {"error": "Tắt từ giao diện chưa hỗ trợ trên Windows: đóng cửa sổ dòng lệnh LUO Studio"}
        import signal

        def bye():
            if window_alive():   # đóng cả cửa sổ ứng dụng, không để lại cửa sổ trỏ vào Studio đã tắt (lần mở sau Chrome sẽ "mở trong phiên cũ" rồi thoát ngay)
                BG["window_proc"].terminate()
            if os.name == "nt":   # Windows: SIGTERM = TerminateProcess, khối finally của launcher không chạy -> gọi thẳng bước dọn của launcher
                quit_all()
            os.kill(os.getpid(), signal.SIGTERM)   # launcher bắt SIGTERM -> thoát êm, tắt LUO-API + trình duyệt con
        threading.Timer(1.0, bye).start()
        return {"ok": True}
    return {"error": "action phải là background hoặc quit"}


# Trần số video chạy song song. 8 đủ cho máy 6 nhân; máy chủ nhiều nhân đặt LUO_MAX_PARALLEL (và MUSE2API_CONCURRENCY của LUO-API) cao hơn.
MAX_PARALLEL = max(1, int(os.environ.get("LUO_MAX_PARALLEL", "") or 32))


def _slots():
    return max(1, min(int(settings().get("parallel", 1) or 1), MAX_PARALLEL))


def _worker(iid):
    try:
        _run_item(iid)
    finally:
        with LOCK:
            ACTIVE.discard(iid)
            it = qfind(iid)
            if it is not None and "_requeue" in it:   # tự chạy lại: đổi tài khoản thì chạy ngay (đầu hàng chờ), lỗi khác thì sau vài phút (cuối hàng chờ)
                delay = it.pop("_requeue")
                it["state"] = "waiting"
                it["retry_at"] = time.time() + delay if delay else 0
                if iid not in PENDING:
                    PENDING.append(iid) if delay else PENDING.insert(0, iid)
                if iid not in BATCH["ids"]:
                    BATCH["ids"].append(iid)
                BATCH["state"] = "running"
        qsave()
        schedule()


def _wake():
    WAKE["t"] = 0.0
    schedule()


def schedule():
    """Còn luồng trống thì lấy mục chờ kế tiếp ra chạy; hết việc thì đóng lượt chạy."""
    with LOCK:
        used = sum(1 for i in ACTIVE if (qfind(i) or {}).get("kind") == "gen")
        now, wake, i = time.time(), 0.0, 0
        while i < len(PENDING) and used < _slots():
            iid = PENDING[i]
            it = qfind(iid)
            if not it or it["state"] != "waiting":
                PENDING.pop(i)
                continue
            ra = float(it.get("retry_at") or 0)
            if ra > now:   # đang chờ tự chạy lại sau lỗi: nhường luồng cho mục sau
                wake = min(wake or ra, ra)
                i += 1
                continue
            PENDING.pop(i)
            it["retry_at"] = 0
            ACTIVE.add(iid)
            used += 1
            threading.Thread(target=_worker, args=(iid,), daemon=True).start()
        if not wake:
            wake = min((float((qfind(x) or {}).get("retry_at") or 0) for x in PENDING if float((qfind(x) or {}).get("retry_at") or 0) > now), default=0.0)
        if wake and (not WAKE["t"] or WAKE["t"] < now or wake < WAKE["t"]):
            WAKE["t"] = wake
            t = threading.Timer(max(1.0, wake - now + 0.5), _wake)
            t.daemon = True
            t.start()
        if not ACTIVE and not PENDING and BATCH["state"] == "running":
            BATCH.update({"state": "done", "ended": time.time()})
        BATCH["parallel"] = _slots()


def queue_start(ids, parallel=None):
    """Thêm các mục vào lượt chạy bất cứ lúc nào: còn luồng thì chạy ngay, hết luồng thì chờ."""
    if parallel:
        st = settings()
        st["parallel"] = max(1, min(int(parallel), MAX_PARALLEL))
        jwrite(os.path.join(DATA, "settings.json"), st)
    ids = [i for i in ids if qfind(i) and qfind(i)["state"] not in ("running", "waiting")]
    if not ids:
        raise RuntimeError("Chưa chọn mục nào")
    with LOCK:
        if not busy():
            BATCH.update({"state": "running", "started": time.time(), "ended": 0.0, "ids": []})
        BATCH["state"] = "running"
        for iid in ids:
            it = qfind(iid)
            it["state"] = "waiting"
            it.update({"retry_at": 0, "auto_tries": 0, "avoid": []})   # người dùng bấm chạy: đếm lại số lần tự chạy lại, thử lại mọi tài khoản
            PENDING.append(iid)
            BATCH["ids"].append(iid)
    qsave()
    schedule()


def stop_items(ids=None):
    """Dừng một số mục (hoặc tất cả nếu ids=None): mục đang chờ thì rút khỏi hàng chờ, mục đang chạy thì báo dừng."""
    with LOCK:
        targets = set(ids) if ids else set(PENDING) | set(ACTIVE)
        for iid in list(PENDING):
            if iid in targets:
                PENDING.remove(iid)
                it = qfind(iid)
                if it and it["state"] == "waiting":
                    it["state"] = "queued"
                    it["retry_at"] = 0
        for iid in targets:
            cx, it = ICANCEL.get(iid), qfind(iid)
            if it:
                it["user_stop"] = time.time()   # người dùng chủ động dừng: tab Video mới báo "dừng" ngay, không chờ 30 giây
            if cx and it:
                cx.ev.set()
                it["stopping"] = True
                qlog(it, "Đang dừng…")
    qsave()
    schedule()


def stop_and_wait(it, secs=30):
    """Dừng một video đang chạy và chờ nó dừng hẳn. False nếu chưa dừng được."""
    if it["state"] != "running":
        return True
    stop_items([it["id"]])
    for _ in range(int(secs / 0.3)):
        if it["state"] != "running":
            return True
        time.sleep(0.3)
    return it["state"] != "running"


def set_item_account(iid, acc_id, label=""):
    """Người dùng chọn tay tài khoản Muse cho một video (acc_id rỗng = về tự động). Video đang chạy thì dừng rồi chạy tiếp ngay bằng tài khoản mới
    (giữ các cảnh đã xong); video đang lỗi / đã dừng thì chạy tiếp luôn; video chưa chạy thì chỉ ghi lại, dùng khi bắt đầu."""
    it = qfind(iid)
    if not it or it.get("kind") != "gen":
        raise RuntimeError("Không đổi được tài khoản cho mục này")
    was = it["state"]
    if was == "running" and not stop_and_wait(it):
        raise RuntimeError("Video đang bận, chưa dừng được. Thử lại sau vài giây.")
    with LOCK:
        if acc_id:
            it["account_pick"] = {"id": acc_id, "name": label or acc_id}
            it["avoid"] = [a for a in (it.get("avoid") or []) if a != acc_id]
        else:
            it.pop("account_pick", None)
    qlog(it, f"Chọn tay tài khoản {label or acc_id} cho video" if acc_id else "Bỏ chọn tay: tài khoản tự động")
    qsave()
    if was in ("running", "error", "stopped") and it["state"] not in ("running", "waiting"):
        queue_start([iid])
        return True
    return False


def start_post(pid, vname, opts):
    if any(x["kind"] == "gen" and x["project"] == pid and x["variant"] == vname and x["state"] == "running" for x in QUEUE):
        raise RuntimeError("Video này đang gen, đợi gen xong mới hậu kỳ được")
    if not os.path.exists(os.path.join(run_dir(pid, vname), "raw.mp4")):
        raise RuntimeError("Chưa có video thô")
    p = load_project(pid)
    gen = next((x for x in QUEUE if x["kind"] == "gen" and x["project"] == pid and x["variant"] == vname and x["state"] not in ("running", "waiting")), None)
    if gen:   # hậu kỳ lại ngay trong mục gen của video này (không tạo thẻ riêng)
        gen["opts"] = {k: opts.get(k, "") for k in ("logo", "endcard", "topbar", "whisper", "rebrand")}
        gen["only_post"] = True
        with LOCK:
            ACTIVE.add(gen["id"])
            if BATCH["state"] != "running":
                BATCH.update({"state": "running", "started": time.time(), "ended": 0.0, "ids": []})
            if gen["id"] not in BATCH["ids"]:
                BATCH["ids"].append(gen["id"])
        threading.Thread(target=_worker, args=(gen["id"],), daemon=True).start()
        return gen["id"]
    it = {"id": uuid.uuid4().hex[:8], "kind": "post", "project": pid, "pname": (p or {}).get("name", pid), "variant": vname, "state": "queued", "scenes": [], "total": 0,
          "raw": "raw.mp4", "final": "", "error": "", "added": time.time(), "started": 0.0, "ended": 0.0, "elapsed": 0.0, "log": [], "opts": {k: opts.get(k, "") for k in ("logo", "endcard", "topbar", "whisper", "rebrand")}}
    with LOCK:
        QUEUE[:] = [x for x in QUEUE if not (x["kind"] == "post" and x["project"] == pid and x["variant"] == vname and x["state"] != "running")]
        QUEUE.append(it)
    with LOCK:  # hậu kỳ chạy ngay ở luồng riêng, không chờ luồng gen
        ACTIVE.add(it["id"])
        if BATCH["state"] != "running":
            BATCH.update({"state": "running", "started": time.time(), "ended": 0.0, "ids": []})
        BATCH["ids"].append(it["id"])
    threading.Thread(target=_worker, args=(it["id"],), daemon=True).start()
    return it["id"]


qload()


_DUR = {}   # (đường dẫn, mtime, cỡ) -> độ dài video; ffprobe mỗi video ~0,3 giây nên không đo lại mỗi lần mở tab Kết quả


def _durations(paths):
    """Độ dài (giây) của nhiều video: lấy từ bộ nhớ đệm, video mới/đổi thì đo song song."""
    from concurrent.futures import ThreadPoolExecutor

    def key(p):
        st = os.stat(p)
        return (p, int(st.st_mtime), st.st_size)

    def one(k):
        try:
            return round(E.duration(k[0]), 1)
        except Exception:  # noqa: BLE001 - file đang ghi dở / hỏng: coi như 0, lần sau đo lại
            return None
    keys = {p: key(p) for p in paths}
    todo = [k for k in keys.values() if k not in _DUR]
    if todo:
        with ThreadPoolExecutor(max_workers=8) as ex:
            for k, d in zip(todo, ex.map(one, todo)):
                if d is not None:
                    _DUR[k] = d
        live = set(keys.values())
        for k in [k for k in _DUR if k not in live]:
            _DUR.pop(k, None)
    return {p: _DUR.get(k, 0) for p, k in keys.items()}


def results():
    out = []
    for pid in sorted(os.listdir(RUNS)) if os.path.isdir(RUNS) else []:
        p = load_project(pid)
        for vn in sorted(os.listdir(os.path.join(RUNS, pid))):
            d = os.path.join(RUNS, pid, vn)
            raw, fin = os.path.join(d, "raw.mp4"), os.path.join(d, "final.mp4")
            if not os.path.exists(raw) and not os.path.exists(fin):
                continue
            best = fin if os.path.exists(fin) else raw
            with LOCK:
                posts = [x for x in QUEUE if x["kind"] == "post" and x["project"] == pid and x["variant"] == vn]
            posting = any(x["id"] in ACTIVE for x in posts)
            last = posts[-1] if posts else None
            out.append({"posting": posting, "post_error": (last["error"] if last and last["state"] == "error" and not posting else ""), "project": pid, "project_name": (p or {}).get("name", pid), "variant": vn, "raw": os.path.exists(raw), "final": os.path.exists(fin),
                        "mtime": int(os.path.getmtime(best)), "_best": best, "size": os.path.getsize(best)})
    secs = _durations([x["_best"] for x in out])
    for x in out:
        x["secs"] = secs.get(x.pop("_best"), 0)
    out.sort(key=lambda x: -x["mtime"])
    return out


def poster(pid, vn, which):
    d = os.path.join(RUNS, slug(pid), slug(vn))
    src = os.path.join(d, which + ".mp4")
    dst = os.path.join(d, which + ".jpg")
    if os.path.exists(src) and (not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src)):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", src, "-frames:v", "1", "-vf", "scale=360:-1", dst], capture_output=True)
    return dst if os.path.exists(dst) else None


def redo_only(pid, vname, n):
    """CHỈ làm lại cảnh n: xoá file của đúng cảnh đó và video đã ghép; các cảnh khác giữ nguyên, lần chạy sau thấy đã có file nên bỏ qua.
    Video nhiều phần: chỉ cần xoá scene<n>_* ở thư mục chạy, nhieu_phan tự dọn file của cảnh đó trong phan<k>/ (cảnh nào thiếu scene<N>_cut.mp4 ở thư mục chạy thì gen lại).
    (06/11/2026: "Làm lại từ cảnh 8" xoá cả cảnh 8-25, gồm toàn bộ phần 2 không liên quan.)"""
    d = run_dir(pid, vname)
    for f in os.listdir(d):
        m = re.match(r"scene(\d+)_", f)
        if m and int(m.group(1)) == n or f in ("raw.mp4", "final.mp4", "scenes.json", safe_name(vname) + ".mp4"):
            try:
                os.remove(os.path.join(d, f))
            except OSError:
                pass


def redo_chain_note(pid, vname, n):
    """Cảnh sau cảnh n có nối tiếp từ khung cuối của cảnh n không (làm lại riêng cảnh n thì chỗ nối có thể khựng). Trả về câu cảnh báo hoặc ""."""
    d = run_dir(pid, vname)
    try:
        part_dir, local, count = d, n, 0
        pj = os.path.join(d, "phan.json")
        if os.path.exists(pj):
            marks = json.load(open(pj, encoding="utf-8"))
            m = next((x for x in marks if x.get("scene") == n), None)
            if not m:
                return ""
            part_dir, local, count = os.path.join(d, f"phan{m['phan']}"), m["local"], sum(1 for x in marks if x.get("phan") == m["phan"])
        elif os.path.exists(os.path.join(d, "variant.json")):
            count = len(json.load(open(os.path.join(d, "variant.json"), encoding="utf-8")).get("LUOT", []))
        if count and local >= count:   # cảnh cuối (của phần): không có cảnh sau nối vào
            return ""
        sf = os.path.join(part_dir, "script.txt")
        if not os.path.exists(sf):
            return ""
        text = open(sf, encoding="utf-8").read()
        import split as SP
        if SP.is_split(text):
            cfg, _ = SP.parse(text)
            if cfg["join"][0] == "chain":
                return f"Cảnh {n + 1} ghép 2 lớp nối liền từ khung cuối cảnh {n}: chỗ nối có thể khựng; nên làm lại cả cảnh {n + 1}."
            return ""
        _, scenes = E.G.parse_script(text)
        nxt = next((s for s in scenes if s["n"] == local + 1), None)
        if nxt and "Prompt ảnh" not in nxt["f"] and "Khung đầu từ cảnh" not in nxt["f"]:
            return f"Cảnh {n + 1} nối tiếp từ khung cuối cảnh {n} (không có khung đầu riêng): chỗ nối có thể khựng; nên làm lại cả cảnh {n + 1}."
    except Exception:  # noqa: BLE001 - chỉ là cảnh báo
        return ""
    return ""


def redo_from(pid, vname, n):
    d = run_dir(pid, vname)
    for f in os.listdir(d):
        m = re.match(r"scene(\d+)_", f)
        if m and int(m.group(1)) >= n or f in ("raw.mp4", "final.mp4", safe_name(vname) + ".mp4"):
            try:
                os.remove(os.path.join(d, f))
            except OSError:
                pass


def _pick_file_windows(kind):
    flt = "JSON (*.json)|*.json" if kind == "json" else "Tệp (*.mov;*.webm;*.png;*.jpg;*.mp4;*.json;*.txt)|*.mov;*.webm;*.png;*.jpg;*.mp4;*.json;*.txt|Tất cả|*.*"
    ps = ("Add-Type -AssemblyName System.Windows.Forms; $f = New-Object System.Windows.Forms.Form -Property @{TopMost=$true}; "
          f"$d = New-Object System.Windows.Forms.OpenFileDialog; $d.Filter = '{flt}'; "
          "if ($d.ShowDialog($f) -eq 'OK') { [Console]::OutputEncoding = [Text.Encoding]::UTF8; Write-Output $d.FileName }")
    r = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", ps], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout.strip()


def pick_folder():
    if os.name != "nt" and sys.platform != "darwin" and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return ""
    if os.name == "nt":
        ps = ("Add-Type -AssemblyName System.Windows.Forms; $f = New-Object System.Windows.Forms.Form -Property @{TopMost=$true}; "
              "$d = New-Object System.Windows.Forms.FolderBrowserDialog; "
              "if ($d.ShowDialog($f) -eq 'OK') { [Console]::OutputEncoding = [Text.Encoding]::UTF8; Write-Output $d.SelectedPath }")
        r = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", ps], capture_output=True, text=True, encoding="utf-8", errors="replace")
        return r.stdout.strip()
    code = "import tkinter as tk, tkinter.filedialog as fd; r=tk.Tk(); r.withdraw(); r.attributes('-topmost',True); print(fd.askdirectory() or '')"
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    return r.stdout.strip()


def pick_file(kind):
    if kind == "folder":
        return pick_folder()
    if os.name == "nt":
        try:
            import tkinter  # noqa: F401
        except ImportError:
            return _pick_file_windows(kind)
    if os.name != "nt" and sys.platform != "darwin" and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return ""   # máy chủ không có màn hình: không mở được hộp thoại chọn tệp (dán đường dẫn thủ công)
    code = ("import tkinter as tk, tkinter.filedialog as fd, sys; r=tk.Tk(); r.withdraw(); r.attributes('-topmost',True); "
            "ft=[('Tệp','*.mov *.webm *.png *.jpg *.mp4 *.json *.txt')] if sys.argv[1]!='json' else [('JSON','*.json')]; "
            "print(fd.askopenfilename(filetypes=ft) or '')")
    r = subprocess.run([sys.executable, "-c", code, kind], capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    return r.stdout.strip().replace("/", os.sep)


MUSE_ALLOWED = re.compile(r"^(status|vpn|accounts|accounts/keepalive|accounts/[0-9a-f]{6,}|accounts/[0-9a-f]{6,}/(test|cookies|quota|keepalive|view|vpn)|accounts/login|accounts/login/[0-9a-f]{8,}|accounts/login/[0-9a-f]{8,}/cancel|accounts/login-batch|accounts/login-batch/[0-9a-f]{8,}|accounts/login-batch/[0-9a-f]{8,}/cancel|tasks|tasks/clear|tasks/[A-Za-z0-9_]+|keepalive/status)$")


def muse_admin(method, sub, body=None, query=""):
    """Chuyển yêu cầu từ tab API của app tới /admin/<sub> của LUO-API (kèm khoá API). Chỉ cho các đường dẫn trong danh sách trắng."""
    if not MUSE_ALLOWED.match(sub):
        return 400, {"error": "Đường dẫn không hợp lệ"}
    url = settings()["api_url"].rstrip("/") + "/admin/" + sub + (("?" + query) if query else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method="PATCH" if method == "PUT" else method)
    k = api_key()
    if k:
        req.add_header("Authorization", f"Bearer {k}")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, json.loads(r.read().decode() or "null")
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try:
            d = json.loads(raw)
            msg = d.get("detail") or d.get("error") or raw
        except ValueError:
            msg = raw
        return e.code, {"error": str(msg)[:300]}
    except Exception as e:  # noqa: BLE001
        return 502, {"error": f"Không kết nối được LUO-API: {e}"}


def app_version():
    """Số phiên bản (x.y.z) từ dòng đầu của version.txt ở thư mục gốc; rỗng nếu không đọc được."""
    try:
        first = open(os.path.join(HERE, "..", "..", "version.txt"), encoding="utf-8-sig").readline()
        m = re.search(r"\d+\.\d+\.\d+", first)
        return m.group(0) if m else ""
    except OSError:
        return ""


def app_code():
    """Version code: số nguyên tăng sau mỗi lần commit + push (dòng `code N` trong version.txt); rỗng nếu không có."""
    try:
        m = re.search(r"^code\s+(\d+)", open(os.path.join(HERE, "..", "..", "version.txt"), encoding="utf-8-sig").read(), re.M)
        return int(m.group(1)) if m else 0
    except OSError:
        return 0


_MOUTH = {"t": 0.0, "res": None}
_MOUTH_PROBE = FM.probe_code()


def mouth_status(force=False, _code=None):
    """Tính năng đo miệng (mediapipe) có chạy được trên máy này không? Thử thật (nạp thư viện + chạy nhận diện mặt trên một ảnh trống) trong TIẾN TRÌNH RIÊNG,
    nên thư viện nhị phân hỏng cứng (DLL, crash) chỉ làm chết tiến trình thử. Kết quả được nhớ 15 phút (lỗi: 2 phút). Trả về {"ok": bool, "error": str}."""
    now = time.time()
    res = _MOUTH["res"]
    if not force and res is not None and now - _MOUTH["t"] < (900 if res["ok"] else 120):
        return res
    try:
        r = subprocess.run([sys.executable, "-I", "-W", "ignore", "-c", _code or _MOUTH_PROBE], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        if r.returncode == 0 and "ok" in r.stdout:
            res = {"ok": True, "error": ""}
        else:
            code = r.returncode & 0xFFFFFFFF
            lines = [l for l in (r.stderr or "").strip().splitlines() if l.strip()]
            detail = lines[-1] if lines else f"tiến trình thử bị lỗi hoặc crash (mã thoát 0x{code:08X})"
            res = {"ok": False, "error": E.mouth_unavailable_msg(RuntimeError(detail), True)}
    except subprocess.TimeoutExpired:
        res = {"ok": False, "error": "Kiểm tra quá thời gian (120 giây)."}
    except OSError as ex:
        res = {"ok": False, "error": f"Không chạy được tiến trình kiểm tra: {ex}"}
    _MOUTH["t"], _MOUTH["res"] = now, res
    return res


def disable_mouth_check(reason):
    """Tự tắt tính năng kiểm tra miệng + tự gen lại trong cài đặt và ghi lý do để giao diện hiển thị."""
    s = settings()
    s["check_overlap"] = False
    s["mouth_note"] = reason[:400]
    jwrite(os.path.join(DATA, "settings.json"), s)


def effective_check_overlap(it, s):
    """Giá trị `check_overlap` thực sự dùng cho lần chạy này: nếu cài đặt đang bật mà máy không chạy được đo miệng thì tự tắt (và lưu lại), không để mỗi cảnh báo lỗi."""
    if not bool(s.get("check_overlap", True)):
        return False
    st = mouth_status()
    if st["ok"]:
        return True
    disable_mouth_check(st["error"])
    qlog(it, "Tự tắt kiểm tra miệng người nghe và tự gen lại vì không khả dụng trên máy này: " + st["error"], "warn")
    return False


def health():
    s = settings()
    try:
        req = urllib.request.Request(s["api_url"].rstrip("/") + "/readyz")
        with urllib.request.urlopen(req, timeout=4) as r:
            d = json.loads(r.read().decode())
        ok = d.get("status") == "ready"
        return {"ok": ok, "accounts": d.get("accounts", 0), "status": d.get("status"), "key": bool(api_key()), "version": app_version(), "code": app_code()}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)[:120], "key": bool(api_key()), "version": app_version(), "code": app_code()}


# ------------------------------------------------------------------ HTTP
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n).decode() or "{}") if n else {}

    def send_file(self, path, ctype=None):
        if not path or not os.path.isfile(path):
            return self.send_json({"error": "not found"}, 404)
        size = os.path.getsize(path)
        ctype = ctype or mimetypes.guess_type(path)[0] or "application/octet-stream"
        rng = self.headers.get("Range")
        start, end, code = 0, size - 1, 200
        if rng and (m := re.match(r"bytes=(\d*)-(\d*)", rng)):
            if m.group(1):
                start = int(m.group(1))
            if m.group(2):
                end = min(int(m.group(2)), size - 1)
            if not m.group(1) and m.group(2):
                start, end = max(0, size - int(m.group(2))), size - 1
            code = 206
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Cache-Control", "no-cache")
        if code == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        try:
            with open(path, "rb") as f:
                f.seek(start)
                left = end - start + 1
                while left > 0:
                    chunk = f.read(min(1 << 20, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        path, q = u.path, urllib.parse.parse_qs(u.query)
        try:
            if path.startswith("/api/"):
                return self.api("GET", path, q)
            if path.startswith("/asset/"):
                parts = [urllib.parse.unquote(x) for x in path[7:].split("/")]
                if len(parts) != 2 or any(".." in x for x in parts):
                    return self.send_json({"error": "bad path"}, 400)
                return self.send_file(os.path.join(DATA, "assets", slug(parts[0]), os.path.basename(parts[1])))
            if path.startswith(("/kho/", "/kho-nho/")):   # ảnh của một mã trong kho nhân vật / kho bot (tab Kho nhân vật)
                try:
                    code = kho_code(urllib.parse.unquote(path.split("/", 2)[2]))
                    if not code:
                        return self.send_json({"error": "not found"}, 404)
                    fp = kho_file(code)
                    if path.startswith("/kho-nho/"):   # ảnh thu nhỏ cho lưới (216 ảnh gốc 1120x2240 tải và giải mã rất chậm); không tạo được thì trả ảnh gốc
                        fp = kho_thumb(code, fp)
                    return self.send_file(fp, {".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg"}.get(os.path.splitext(fp)[1].lower()))
                except Exception as e:  # noqa: BLE001 - mã lạ / chưa tải được ảnh
                    return self.send_json({"error": str(e)[:200]}, 404)
            if path.startswith("/media/"):
                parts = [urllib.parse.unquote(x) for x in path[7:].split("/")]
                if len(parts) != 3 or any(".." in x for x in parts):
                    return self.send_json({"error": "bad path"}, 400)
                if parts[2] == "poster-raw.jpg" or parts[2] == "poster-final.jpg":
                    return self.send_file(poster(parts[0], parts[1], parts[2][7:-4]))
                return self.send_file(os.path.join(RUNS, slug(parts[0]), slug(parts[1]), os.path.basename(parts[2])))
            f = "index.html" if path in ("/", "") else path.lstrip("/")
            full = os.path.normpath(os.path.join(UI, f))
            if not full.startswith(UI):
                return self.send_json({"error": "bad path"}, 400)
            return self.send_file(full)
        except Exception as e:  # noqa: BLE001
            return self.send_json({"error": str(e)}, 500)

    def do_POST(self):
        self.route_body("POST")

    def do_PUT(self):
        self.route_body("PUT")

    def do_DELETE(self):
        self.route_body("DELETE")

    def route_body(self, m):
        try:
            u = urllib.parse.urlparse(self.path)
            self.api(m, u.path, urllib.parse.parse_qs(u.query))
        except Exception as e:  # noqa: BLE001
            self.send_json({"error": str(e)}, 500)

    def claude_api(self, m, p, q):
        """Tab "Video mới": giao việc cho Claude CLI (xem claude_bridge.py)."""
        try:
            if p == ["status"]:
                return self.send_json(CB.status())
            if p == ["upload"] and m == "POST":   # thân yêu cầu = byte thô của file; tên file ở ?name=
                name = os.path.basename(urllib.parse.unquote((q.get("name") or [""])[0]))
                ext = os.path.splitext(name)[1].lower()
                if ext not in CB.VIDEO_EXT + CB.IMG_EXT:
                    return self.send_json({"error": "Chỉ nhận video (mp4, mov, mkv, webm) hoặc ảnh (png, jpg, webp)"}, 400)
                dst = os.path.join(CB.uploads_dir(), uuid.uuid4().hex[:8] + "-" + slug(os.path.splitext(name)[0])[:40] + ext)
                left = int(self.headers.get("Content-Length") or 0)
                with open(dst, "wb") as f:
                    while left > 0:
                        chunk = self.rfile.read(min(1 << 20, left))
                        if not chunk:
                            break
                        f.write(chunk)
                        left -= len(chunk)
                return self.send_json({"path": dst, "name": name})
            if p == ["ctx"] and m == "GET":   # trang chi tiết video: dự án này có việc Claude không, và góp ý đã soạn của biến thể
                pid, vname = (q.get("project") or [""])[0], (q.get("variant") or [""])[0]
                proj = load_project(pid) or {}
                jid = proj.get("claude_job") or ""
                j = CB.JOBS.get(jid)
                busy = bool(j and j["state"] in ("running", "queued", "stopping"))
                return self.send_json({"job": jid if j else "", "busy": busy, "step": (j or {}).get("step", ""), "state": (j or {}).get("state", ""), "note": (j or {}).get("note", ""),
                                       "fb": (proj.get("fb") or {}).get(vname) or {"general": "", "scenes": {}}})
            if p == ["img"] and m == "GET":   # ảnh đính kèm góp ý (chỉ trong thư mục _uploads)
                f = os.path.join(CB.uploads_dir(), os.path.basename((q.get("f") or [""])[0]))
                ext = os.path.splitext(f)[1].lower()
                if ext not in CB.IMG_EXT or not os.path.isfile(f):
                    return self.send_json({"error": "not found"}, 404)
                return self.send_file(f, "image/jpeg" if ext in (".jpg", ".jpeg") else "image/" + ext[1:])
            if p == ["fb"] and m == "POST":
                b = self.body()
                proj = load_project(b.get("project", ""))
                if not proj:
                    return self.send_json({"error": "not found"}, 404)
                ud = os.path.realpath(CB.uploads_dir())

                def _imgs(lst):   # chỉ nhận ảnh đã tải lên thư mục _uploads
                    return [x for x in (lst or []) if isinstance(x, str) and os.path.realpath(x).startswith(ud) and os.path.splitext(x)[1].lower() in CB.IMG_EXT]
                proj.setdefault("fb", {})[b.get("variant", "")] = {
                    "general": str(b.get("general", "")), "scenes": {str(k): str(v) for k, v in (b.get("scenes") or {}).items()},
                    "gimgs": _imgs(b.get("gimgs")), "simgs": {str(k): _imgs(v) for k, v in (b.get("simgs") or {}).items()}}
                jwrite(project_path(proj["id"]), proj)
                return self.send_json({"ok": True})
            if p == ["jobs"]:
                if m == "POST":
                    b = self.body()
                    ids = CB.create(b.get("videos") or [], b.get("images") or [], b.get("opts") or {}, b.get("name"), b.get("extra") or [])
                    return self.send_json({"ids": ids})
                return self.send_json([{**x, "gen": gen_info(x)} for x in CB.list_jobs()])
            if len(p) >= 2 and p[0] == "jobs":
                jid = p[1]
                if len(p) == 3 and p[2] == "thumb" and m == "GET":   # ảnh nhỏ của video gốc cho thẻ việc
                    j = CB.JOBS.get(jid)
                    th = os.path.join(CB._jdir(jid), "thumb.jpg")
                    if j and not os.path.exists(th):
                        try:
                            E.sh(["ffmpeg", "-y", "-ss", "1", "-i", j["video"], "-vf", "scale=180:-2", "-frames:v", "1", th])
                        except Exception:  # noqa: BLE001 - không có ảnh thì giao diện hiện biểu tượng thay thế
                            pass
                    return self.send_file(th, "image/jpeg")
                if len(p) == 2 and m == "GET":
                    d = CB.get(jid, int((q.get("since") or ["0"])[0]))
                    return self.send_json(job_view(CB.JOBS[jid], d)) if d else self.send_json({"error": "not found"}, 404)
                if len(p) == 2 and m == "DELETE":
                    CB.delete(jid)
                    return self.send_json({"ok": True})
                if len(p) == 3 and m == "POST" and p[2] in ("groups", "write", "save", "trial", "mkproject"):
                    j, b = CB.JOBS.get(jid), self.body()
                    if not j:
                        return self.send_json({"error": "Không có việc này"}, 404)
                    if p[2] == "groups":   # bản nháp các nhóm biến thể (thể loại biến thể + số lượng)
                        return self.send_json({"groups": CB.set_groups(jid, b.get("groups") or [])})
                    sync_scripts(j)
                    if p[2] == "write":   # giao Claude viết biến thể cho các nhóm
                        if "groups" in b:
                            CB.set_groups(jid, b.get("groups") or [])
                        CB.write_groups(jid, [str(x) for x in b.get("ids") or []])
                        return self.send_json({"ok": True})
                    if p[2] == "save":   # xác nhận kịch bản dùng được: đánh dấu loại dự án là kịch bản đã lưu
                        s = (j.get("scripts") or {}).get(b.get("key", "")) or {}
                        tp = jread(type_path(s["type_id"])) if s.get("type_id") else None
                        if not tp:
                            return self.send_json({"error": "Kịch bản này chưa có loại dự án trong Studio"}, 400)
                        on = b.get("saved", True)
                        tp.update({"saved": int(time.time()) if on else 0, "claude_job": jid, "kind": s["key"]})
                        jwrite(type_path(tp["id"]), tp)
                        CB.save_script(jid, s["key"], on)
                        return self.send_json({"ok": True, "type": tp["id"], "name": tp["name"]})
                    if p[2] == "trial":   # chạy thử biến thể mẫu của một kịch bản
                        s = (j.get("scripts") or {}).get(b.get("key", "")) or {}
                        if not s.get("project_id"):
                            return self.send_json({"error": "Kịch bản này chưa có dự án trong Studio"}, 400)
                        try:
                            s["variant"] = regen_variant(s["project_id"], s.get("variant") or "")
                        except RuntimeError as e:
                            return self.send_json({"error": str(e)}, 400)
                        CB._save(j)
                        return self.send_json({"ok": True, "variant": s["variant"]})
                    # mkproject: thêm dự án từ danh sách biến thể của một nhóm (chạy bao nhiêu biến thể là việc của người dùng)
                    g = next((x for x in j.get("groups") or [] if x["id"] == b.get("id")), None)
                    if not g or g.get("state") != "xong" or not g.get("file"):
                        return self.send_json({"error": "Nhóm này chưa viết xong biến thể"}, 400)
                    old = load_project(g["project_id"]) if g.get("project_id") else None
                    if old:
                        return self.send_json({"id": old["id"], "name": old["name"], "existing": True})
                    s = (j.get("scripts") or {}).get(g["script"]) or {}
                    if not (s.get("type_id") and jread(type_path(s["type_id"]))):
                        return self.send_json({"error": "Không tìm thấy loại dự án của kịch bản này"}, 400)
                    src = os.path.abspath(os.path.join(CB.ROOT, g["file"]))
                    if os.path.commonpath([src, CB.ROOT]) != CB.ROOT or not os.path.isfile(src):
                        return self.send_json({"error": "Không tìm thấy file biến thể: " + g["file"]}, 400)
                    variants = json.load(open(src, encoding="utf-8-sig"))
                    if not isinstance(variants, list) or not variants or not all(isinstance(v, dict) and v.get("name") for v in variants):
                        return self.send_json({"error": "File biến thể không đúng dạng (mảng các biến thể có name)"}, 400)
                    name = (b.get("name") or "").strip() or f"{j['name']} · {'đổi hook' if g['script'] == 'hook' else 'đổi nhân vật'} · {len(variants)} biến thể"
                    proj = new_project(name[:80], s["type_id"], variants)
                    proj["claude_job"] = jid
                    jwrite(project_path(proj["id"]), proj)
                    g["project_id"] = proj["id"]
                    CB._save(j)
                    return self.send_json({"id": proj["id"], "name": proj["name"], "variants": len(variants)})
                if len(p) == 3 and m == "POST":
                    if p[2] == "stop":
                        CB.stop(jid)
                    elif p[2] == "regen":   # nút "Gen lại toàn bộ" trong dự án: gửi mọi góp ý cho Claude sửa, rồi Studio gen lại biến thể test
                        b = self.body()
                        pid, vname = b.get("project", ""), b.get("variant", "")
                        proj, j = load_project(pid), CB.JOBS.get(jid)
                        if not proj or not j:
                            return self.send_json({"error": "Không tìm thấy dự án hoặc việc Claude"}, 404)
                        j["variant"] = vname
                        text = feedback_text(proj, vname)
                        if text:
                            CB.send(jid, "feedback", text, regen=True)
                            fb = (proj.get("fb") or {}).pop(vname, None) or {}
                            proj.setdefault("fb_log", []).append({"t": int(time.time()), "variant": vname, **fb})
                            jwrite(project_path(pid), proj)
                        else:
                            regen_variant(pid, vname)
                        return self.send_json({"ok": True, "claude": bool(text)})
                    else:
                        CB.send(jid, p[2], self.body().get("text", ""))
                    return self.send_json({"ok": True})
            return self.send_json({"error": "unknown endpoint"}, 404)
        except ValueError as e:
            return self.send_json({"error": str(e)}, 400)

    # ---- API
    def api(self, m, path, q):
        parts = path[5:].strip("/").split("/")
        a = parts[0]
        if m == "GET" and a == "boot":
            seed()
            return self.send_json({"settings": {**settings(), "api_key": "", "key_set": bool(settings().get("api_key"))},
                                   "projects": sorted((project_summary(p) for p in (jread(os.path.join(PROJ, f)) for f in os.listdir(PROJ) if f.endswith(".json")) if p),
                                                      key=lambda x: -x["updated"]),
                                   "types": list_types(),
                                   "max_parallel": MAX_PARALLEL,
                                   "post_caps": {"cpu": E._NCPU, "scene": E.ENC_MAX, "asm": E.ASM_MAX, "whisper": E._WH_MAX}})
        if a == "settings":
            if m == "GET":
                return self.send_json({**settings(), "api_key": "", "key_set": bool(settings().get("api_key"))})
            b = self.body()
            s = settings()
            for k in DEFAULT_SETTINGS:
                if k in b and not (k == "api_key" and b[k] == ""):
                    s[k] = b[k]
            if b.get("clear_key"):
                s["api_key"] = ""
            jwrite(os.path.join(DATA, "settings.json"), s)
            if "claude_parallel" in b:
                CB._pump()   # tăng số việc Claude chạy cùng lúc thì cho việc đang chờ chạy ngay
            if "parallel" in b:
                schedule()  # tăng số luồng thì chạy ngay mục đang chờ
            return self.send_json({"ok": True})
        if a == "window":
            if m == "GET":
                return self.send_json({"background": BG["on"], "managed": window_alive()})
            r = window_action((self.body() or {}).get("action", ""))
            return self.send_json(r, 400 if "error" in r else 200)
        if a == "mouthcheck":
            return self.send_json(mouth_status(force=True))
        if a == "health":
            return self.send_json(health())
        if a == "muse":
            code, data = muse_admin(m, "/".join(parts[1:]), self.body() if m in ("POST", "PUT") else None, urllib.parse.urlencode({k: v[0] for k, v in q.items()}))
            return self.send_json(data, code)
        if a == "projects":
            if len(parts) == 1:
                if m == "POST":
                    b = self.body()
                    return self.send_json(new_project(b.get("name") or "Dự án mới", b.get("template") or "talka-phone", b.get("variants")))
                return self.send_json([])
            pid = parts[1]
            if m == "GET":
                p = load_project(pid)
                return self.send_json(p) if p else self.send_json({"error": "not found"}, 404)
            if len(parts) == 3 and parts[2] == "asset" and m == "POST":
                b = self.body()
                ext = os.path.splitext(b.get("name", ""))[1].lower()
                if ext not in (".png", ".jpg", ".jpeg", ".webp", ".mp3", ".wav", ".m4a", ".aac", ".ogg"):
                    return self.send_json({"error": "Chỉ nhận ảnh (png, jpg, webp) hoặc âm thanh (mp3, wav, m4a)"}, 400)
                raw = base64.b64decode(b.get("data", ""))
                if len(raw) > 15 * 1024 * 1024:
                    return self.send_json({"error": "File quá lớn (tối đa 15MB)"}, 400)
                d = os.path.join(DATA, "assets", slug(pid))
                os.makedirs(d, exist_ok=True)
                fn = uuid.uuid4().hex[:10] + ext
                open(os.path.join(d, fn), "wb").write(raw)
                return self.send_json({"file": fn, "type": "audio" if ext in (".mp3", ".wav", ".m4a", ".aac", ".ogg") else "image"})
            if m == "PUT":
                b = self.body()
                p = load_project(pid) or {}
                p.update({k: b[k] for k in ("name", "variants", "refs", "branding") if k in b})  # loại dự án (template) không đổi sau khi tạo
                p["id"] = pid
                save_project(p)
                return self.send_json({"ok": True})
            if m == "DELETE":
                try:
                    os.remove(project_path(pid))
                except OSError:
                    pass
                shutil.rmtree(os.path.join(RUNS, slug(pid)), ignore_errors=True)
                with LOCK:
                    QUEUE[:] = [x for x in QUEUE if x["project"] != pid or x["state"] == "running"]
                qsave()
                shutil.rmtree(os.path.join(DATA, "assets", slug(pid)), ignore_errors=True)
                return self.send_json({"ok": True})
        if a == "types":
            if len(parts) == 2 and parts[1] == "analyze" and m == "POST":
                b = self.body()
                an = E.analyze_script(b.get("script", ""))
                return self.send_json({**an, "fields": E.suggest_fields(an["plain"], "LUOT" in an["series"], b.get("fields"))})
            if m == "GET" and len(parts) == 1:
                return self.send_json(list_types())
            if m == "POST" and len(parts) == 1:
                try:
                    return self.send_json(create_type(self.body()))
                except ValueError as e:
                    return self.send_json({"error": str(e)}, 400)
            tid = parts[1] if len(parts) > 1 else ""
            if m == "GET" and tid:
                tp = jread(type_path(tid))
                return self.send_json({**tp, "script": type_text(tid)}) if tp else self.send_json({"error": "not found"}, 404)
            if m == "PUT":
                try:
                    return self.send_json(update_type(tid, self.body()))
                except ValueError as e:
                    return self.send_json({"error": str(e)}, 400)
            if m == "DELETE":
                used = [q["name"] for q in (jread(os.path.join(PROJ, f)) for f in os.listdir(PROJ) if f.endswith(".json")) if q and q.get("template") == tid]
                if used:
                    return self.send_json({"error": "Đang được dùng bởi: " + ", ".join(used[:3])}, 409)
                for ext in (".json", ".txt"):
                    try:
                        os.remove(os.path.join(TYPES, slug(tid) + ext))
                    except OSError:
                        pass
                return self.send_json({"ok": True})
        if a == "parse-xlsx" and m == "POST":
            import io
            import openpyxl
            b = self.body()
            wb = openpyxl.load_workbook(io.BytesIO(base64.b64decode(b.get("b64", ""))), data_only=True, read_only=True)
            ws = next((w for w in wb.worksheets if (w.max_row or 0) > 1), wb.worksheets[0])
            rows = [["" if c is None else str(c).strip() for c in r] for r in ws.iter_rows(values_only=True)]
            rows = [r for r in rows if any(r)]
            if len(rows) < 2:
                return self.send_json({"error": "Bảng cần ít nhất 2 dòng (dòng đầu là tên cột)"}, 400)
            w = len(rows[0])
            return self.send_json({"cols": rows[0], "rows": [(r + [""] * w)[:w] for r in rows[1:]]})
        if a == "queue":
            sub = parts[1] if len(parts) > 1 else ""
            if m == "GET" and not sub:
                return self.send_json(queue_view())
            if m == "GET" and sub == "trace":   # trace từng bước của một cảnh (bảng "Các bước" trong trang chi tiết video)
                it = qfind((q.get("id") or [""])[0])
                n = int((q.get("n") or ["0"])[0] or 0)
                with LOCK:
                    sc = next((x for x in (it or {}).get("scenes", []) if x["n"] == n), None)
                    if not sc:
                        return self.send_json({"error": "Không tìm thấy cảnh"}, 404)
                    return self.send_json({"n": n, "text": sc.get("text", ""), "state": sc.get("state"), "now": time.time(),
                                           "trace": json.loads(json.dumps(sc.get("trace") or []))})
            b = self.body()
            try:
                if sub == "add":
                    return self.send_json({"ids": queue_add(b["project"], b["variants"])})
                if sub == "start":
                    queue_start(b.get("ids", []), b.get("parallel"))
                    return self.send_json({"ok": True})
                if sub == "remove":
                    queue_remove(b.get("ids", []))
                    return self.send_json({"ok": True})
                if sub == "account":   # chọn tay tài khoản Muse cho một video
                    started = set_item_account(b["id"], str(b.get("account_id") or "").strip(), str(b.get("label") or "").strip())
                    return self.send_json({"ok": True, "started": started})
                if sub == "redo":
                    it = qfind(b["id"])
                    if not it:
                        return self.send_json({"error": "Không làm lại được mục này"}, 409)
                    if not stop_and_wait(it):  # video đang chạy: dừng nó trước rồi làm lại từ cảnh được chọn
                        return self.send_json({"error": "Video đang bận, chưa dừng được. Thử lại sau vài giây."}, 409)
                    frm = int(b.get("from", 1))
                    only = bool(b.get("only"))   # "Chỉ làm lại cảnh này": giữ các cảnh khác
                    warn = redo_chain_note(it["project"], it["variant"], frm) if only else ""
                    (redo_only if only else redo_from)(it["project"], it["variant"], frm)
                    with LOCK:
                        notes = {k: v for k, v in (it.get("notes") or {}).items() if (int(k) != frm if only else int(k) < frm)}  # ghi chú của các cảnh sẽ làm lại cũ đi
                        note = str(b.get("note", "")).strip()
                        if note:
                            notes[str(frm)] = note
                        it["notes"] = notes
                        it.update({"state": "queued", "scenes": [], "raw": "", "final": "", "error": ""})
                    qsave()
                    queue_start([it["id"]])
                    return self.send_json({"ok": True, "warn": warn})
            except RuntimeError as e:
                return self.send_json({"error": str(e)}, 409)
        if a == "post" and m == "POST":
            b = self.body()
            try:
                return self.send_json({"id": start_post(b["project"], b["variant"], b)})
            except RuntimeError as e:
                return self.send_json({"error": str(e)}, 409)
        if a == "stop" and m == "POST":
            b = self.body()
            stop_items([b["id"]] if b.get("id") else (b.get("ids") or None))
            return self.send_json({"ok": True})
        if a == "results":
            return self.send_json(results())
        if a == "kho" and m == "GET":   # danh mục kho nhân vật / kho bot (ô chọn mã trong trình sửa biến thể)
            return self.send_json(KC.the_loai() if parts[1:] == ["loai"] else kho_public())
        if a == "kho":   # người dùng tự thêm / sửa / xoá ảnh và thể loại: kho/loai[/<id>], kho/muc[/<mã>]
            b, what, key = (self.body() if m != "DELETE" else {}), (parts[1:2] or [""])[0], (parts[2:3] or [""])[0]
            try:
                raw = base64.b64decode(b["data"]) if b.get("data") else None
                if what == "loai" and (key or m == "POST"):
                    return self.send_json(KC.xoa_loai(key) if m == "DELETE" else KC.luu_loai(b, key))
                if what == "muc" and not key and m == "POST":
                    if not raw:
                        raise ValueError("Chưa chọn ảnh")
                    return self.send_json(KC.them_muc(b, raw))
                if what == "muc" and key:
                    return self.send_json(KC.xoa_muc(key) if m == "DELETE" else KC.sua_muc(key, b, raw))
            except ValueError as e:
                return self.send_json({"error": str(e)}, 400)
            return self.send_json({"error": "not found"}, 404)
        if a == "claude":
            return self.claude_api(m, parts[1:], q)
        if a in ("extra-preview", "extra-run") and m == "POST":
            p = load_project(self.body().get("project", ""))
            if not p:
                return self.send_json({"error": "Không thấy dự án"}, 404)
            return self.send_json(extra_preview(p) if a == "extra-preview" else extra_run(p))
        if a == "pick" and m == "POST":
            return self.send_json({"path": pick_file(self.body().get("kind", "file"))})
        if a == "open" and m == "POST":
            b = self.body()
            d = os.path.join(RUNS, slug(b["project"]), slug(b["variant"])) if b.get("variant") else RUNS
            named = os.path.join(d, safe_name(b["variant"]) + ".mp4") if b.get("variant") else ""
            if os.name == "nt":
                if named and os.path.exists(named):
                    subprocess.Popen(["explorer", "/select,", os.path.normpath(named)])  # mở thư mục và chọn sẵn video mang tên biến thể
                elif os.path.isdir(d):
                    os.startfile(d)  # noqa: S606
            elif os.path.isdir(d) and (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY") or sys.platform == "darwin"):
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", d], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return self.send_json({"ok": True, "path": d})
        if a == "delete-result" and m == "POST":
            b = self.body()
            shutil.rmtree(os.path.join(RUNS, slug(b["project"]), slug(b["variant"])), ignore_errors=True)
            return self.send_json({"ok": True})
        self.send_json({"error": "unknown endpoint"}, 404)


def regen_variant(pid, vname):
    """GEN LẠI TOÀN BỘ một biến thể: dừng nếu đang chạy, xoá file của mọi cảnh, xếp lại hàng và chạy từ cảnh 1."""
    p = load_project(pid)
    if not p or not p.get("variants"):
        raise RuntimeError("Không tìm thấy dự án")
    v = next((x for x in p["variants"] if x["name"] == vname), None) or p["variants"][0]
    name = v["name"]
    it = next((x for x in QUEUE if x["project"] == pid and x["variant"] == name), None)
    if it:
        if not stop_and_wait(it):
            raise RuntimeError("Video đang bận, chưa dừng được. Thử lại sau vài giây.")
        redo_from(pid, name, 1)
        with LOCK:
            it.update({"state": "queued", "scenes": [], "raw": "", "final": "", "error": "", "notes": {}})
        qsave()
        queue_start([it["id"]])
    else:
        queue_start(queue_add(pid, [name]))
    return name


def gen_info(j):
    """Tiến độ gen của biến thể test (mục hàng đợi) của một việc Claude: để tab Video mới chỉ báo Hoàn tất khi video test đã gen xong."""
    return gen_info_for(j.get("project_id"), j.get("variant") or "")


def gen_info_for(pid, v=""):
    if not pid:
        return None
    items = [x for x in QUEUE if x.get("project") == pid and x.get("kind") == "gen"]
    if not items:
        return None
    # nhiều mục của cùng dự án: ưu tiên mục đang chạy/chờ, rồi mục trùng tên biến thể (Claude có thể ghi kèm chú thích), rồi mục cuối
    it = (next((x for x in items if x.get("state") in ("running", "waiting", "queued") or "_requeue" in x), None)
          or next((x for x in items if x.get("variant") == v), None) or next((x for x in items if v and v.startswith(x.get("variant", "~~"))), None) or items[-1])
    sc = it.get("scenes") or []
    ended = float(it.get("ended") or 0)
    return {"id": it["id"], "variant": it["variant"], "state": it.get("state"), "done": sum(1 for s in sc if s.get("state") == "done"),
            "total": it.get("total") or len(sc), "error": (it.get("error") or "")[:200], "stopping": bool(it.get("stopping")), "user_stop": bool(it.get("user_stop")), "age": round(time.time() - ended) if ended else 9999}


def sync_scripts(j):
    """Hai kịch bản của một việc Claude (goc = giữ nguyên, hook = đổi hook): gắn dự án + loại dự án trong Studio với việc này.
    Việc cũ (trước khi có hai kịch bản) chỉ có project_id: coi là kịch bản `goc`."""
    sc = j.setdefault("scripts", {})
    if "goc" not in sc and j.get("project_id"):
        sc["goc"] = {"key": "goc", "ma": j.get("type_id", ""), "project_id": j["project_id"], "variant": j.get("variant", "")}
    for k, s in sc.items():
        p = load_project(s.get("project_id") or "") if s.get("project_id") else None
        if not p:
            continue
        if p.get("claude_job") != j["id"]:
            p["claude_job"] = j["id"]
            jwrite(project_path(p["id"]), p)
        if not (s.get("type_id") and jread(type_path(s["type_id"]))):
            s["type_id"] = p.get("template", "")
        if not s.get("variant") and p.get("variants"):
            s["variant"] = p["variants"][0]["name"]
        tp = jread(type_path(s["type_id"])) if s.get("type_id") else None
        if tp and s.get("kich_ban") and not tp.get("builtin") and (tp.get("claude_job") != j["id"] or tp.get("kind") != k):
            tp.update({"claude_job": j["id"], "kind": k})   # loại do Claude vừa tạo: trang Loại dự án hiện "Đang thử" tới khi người dùng bấm Lưu kịch bản
            tp.setdefault("saved", 0)
            jwrite(type_path(tp["id"]), tp)
    return sc


def job_view(j, d):
    """Thông tin thêm cho trang chi tiết việc Claude: tên loại/dự án và tiến độ gen video test của từng kịch bản, dự án của từng nhóm biến thể."""
    out = {}
    for k, s in sync_scripts(j).items():
        p = load_project(s.get("project_id") or "") if s.get("project_id") else None
        tp = jread(type_path(s["type_id"])) if s.get("type_id") else None
        out[k] = {**s, "project_name": (p or {}).get("name", ""), "project_ok": bool(p), "type_name": (tp or {}).get("name", ""), "type_ok": bool(tp),
                  "saved": (tp or {}).get("saved") or 0, "gen": gen_info_for(s.get("project_id"), s.get("variant") or "") if p else None}
    d["scripts"] = out
    d["groups"] = [{**g, "project_ok": bool(g.get("project_id") and load_project(g["project_id"]))} for g in j.get("groups") or []]
    d["gen"] = gen_info(j)
    return d


def claude_done(j):
    """Gọi khi một việc Claude kết thúc: gắn dự án test với việc này; nếu là 'gen lại toàn bộ' và Claude báo XONG thì gen lại biến thể test."""
    p = load_project(j.get("project_id") or "") if j.get("project_id") else None
    if not p and j.get("project_name"):
        for f in os.listdir(PROJ):
            q = jread(os.path.join(PROJ, f)) if f.endswith(".json") else None
            if q and q.get("name") == j["project_name"]:
                p = q
                break
    if p:
        j["project_id"] = p["id"]
        if p.get("claude_job") != j["id"]:
            p["claude_job"] = j["id"]
            jwrite(project_path(p["id"]), p)
    sync_scripts(j)
    if (p and j["state"] == "done" and not j.get("regen") and j.get("cur_kind") in ("new", "retry", "restart") and (j.get("opts") or {}).get("trial", True)
            and not any(x["project"] == p["id"] for x in QUEUE)):
        try:   # Claude đã nhập xong nhưng chưa đưa biến thể test vào chạy: Studio tự đưa vào và chạy
            vn = regen_variant(p["id"], j.get("variant") or "")
            j["variant"] = vn
            CB._log(j, "sys", f"Studio tự đưa biến thể test vào chạy: {vn}")
        except RuntimeError as e:
            CB._log(j, "sys", "Không tự chạy được: " + str(e))
    regen, j["regen"] = j.get("regen"), False
    if regen and j["state"] == "done" and p:
        try:
            j["variant"] = regen_variant(p["id"], j.get("variant") or "")
            CB._log(j, "sys", f"Đã gen lại toàn bộ biến thể test: {j['variant']}")
        except RuntimeError as e:
            CB._log(j, "sys", "Không gen lại được: " + str(e))


def feedback_text(p, vname):
    """Gộp góp ý tổng + góp ý từng cảnh của dự án thành một đoạn gửi cho Claude."""
    fb = (p.get("fb") or {}).get(vname) or {}
    v = next((x for x in p["variants"] if x["name"] == vname), None) or p["variants"][0]
    out = []
    gi = [x for x in fb.get("gimgs") or [] if os.path.isfile(x)]
    if (fb.get("general") or "").strip() or gi:
        out.append("GÓP Ý TỔNG:\n" + (fb.get("general") or "").strip()
                   + ("\nẢnh tham chiếu đính kèm (mở bằng Read để xem): " + "; ".join(gi) if gi else ""))
    si = {int(k): [x for x in l if os.path.isfile(x)] for k, l in (fb.get("simgs") or {}).items() if str(k).isdigit()}
    sc = {int(k): t.strip() for k, t in (fb.get("scenes") or {}).items() if str(t).strip() and str(k).isdigit()}
    for n, l in si.items():
        if l:
            sc.setdefault(n, "")
    sc = sorted(sc.items())
    if sc:
        rows = []
        for n, t in sc:
            turn = (v.get("LUOT") or [])[n - 1] if 0 < n <= len(v.get("LUOT") or []) else {}
            said = (turn.get("text") or "")[:80]
            im = si.get(n) or []
            rows.append(f"- Cảnh {n}" + (f" (lời: \"{said}\")" if said else "") + ": " + (t or "(chỉ có ảnh tham chiếu)")
                        + (" | ẢNH THAM CHIẾU cho cảnh này (mở bằng Read, dùng làm nhân vật/nền của cảnh đó, đưa vào refs của lượt): " + "; ".join(im) if im else ""))
        out.append(f"GÓP Ý TỪNG CẢNH (biến thể test \"{v['name']}\"):\n" + "\n".join(rows))
    return "\n\n".join(out)


def make_server(port=0):
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    srv.daemon_threads = True
    CB.init(DATA, settings, lambda: f"http://127.0.0.1:{srv.server_address[1]}", claude_done)
    return srv
