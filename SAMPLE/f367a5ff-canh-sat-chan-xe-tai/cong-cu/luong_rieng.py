"""LUỒNG RIÊNG của dự án "Cảnh sát chặn xe tải ban đêm" (f367a5ff): luồng thứ 7, chỉ dùng để gen / sửa dự án này (29/11/2026).
Chạy NGOÀI hàng đợi Studio (không chiếm luồng của Studio, không ghi queue.json), dùng chung LUO-API đang chạy và code engine mới nhất
trên đĩa (không cần khởi động lại Studio). Mỗi lúc chỉ một lượt (khoá file).

    .venv\\Scripts\\python.exe SAMPLE\\f367a5ff-canh-sat-chan-xe-tai\\cong-cu\\luong_rieng.py goc            # kịch bản A, lượt mới
    .venv\\Scripts\\python.exe ...\\luong_rieng.py hook                                                       # kịch bản B (hook mới)
    .venv\\Scripts\\python.exe ...\\luong_rieng.py goc --lan 1                                                # chạy tiếp lượt 1 (giữ cảnh đã xong)
    .venv\\Scripts\\python.exe ...\\luong_rieng.py goc --lan 1 --lai 8,9                                      # lượt 1: gen lại cảnh 8, 9
    thêm --thu: chỉ kiểm tra, không gen.

Kết quả: userdata\\studio\\runs\\<dự án>\\<biến thể>-sua<N>\\final.mp4 (+ luong-rieng.log). Bản gen cũ của Studio giữ nguyên.
Lưu ý: cảnh 2-11 nối khung cuối cảnh trước, gen lại cảnh N thì nên gen lại cả các cảnh sau nếu tư thế đổi."""
import argparse
import ast
import json
import msvcrt
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
USER = os.path.join(ROOT, "userdata")
DATA = os.path.join(USER, "studio")
STUDIO = os.path.join(ROOT, "app", "luo-studio")
PRODUCTION = os.path.join(ROOT, "app", "production")
DU_AN = {"goc": "Canh-sat-chan-xe-tai-ban-dem-8943", "hook": "Canh-sat-chan-xe-tai-ban-dem-doi-hook-d14b"}   # CHỈ hai dự án này
POST = os.path.join(PRODUCTION, "types", "f367a5ff-canh-sat-chan-xe-tai", "post.py")

os.environ["PATH"] = os.path.join(ROOT, "bin") + os.pathsep + os.environ.get("PATH", "")
os.environ.setdefault("HF_HOME", os.path.join(USER, "hf"))
os.environ.setdefault("MUSE2API_HOME", os.path.join(USER, "api"))
os.environ.setdefault("MUSE2API_ENV_FILE", os.path.join(USER, "api", ".env"))
os.environ["LUO_STUDIO_DATA"] = DATA
sys.path[:0] = [STUDIO, PRODUCTION, os.path.join(ROOT, "app")]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def doc(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def studio_funcs(*names):
    """Lấy đúng vài hàm của server.py (không import cả server: tránh đụng hàng đợi đang chạy)."""
    import engine as E
    src = open(os.path.join(STUDIO, "server.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    ns = {"os": os, "re": re, "json": json, "time": time, "shutil": shutil, "subprocess": subprocess, "threading": threading, "E": E, "sys": sys,
          "jwrite": lambda p, o: open(p, "w", encoding="utf-8").write(json.dumps(o, ensure_ascii=False, indent=2))}
    exec(compile(ast.Module(body=body, type_ignores=[]), "server.py", "exec"), ns)
    return ns


class Huy:
    def __init__(self):
        self.ev = threading.Event()

    def is_set(self):
        return self.ev.is_set()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kich_ban", choices=sorted(DU_AN))
    ap.add_argument("--lan", type=int, help="số lượt sửa (mặc định: lượt mới)")
    ap.add_argument("--lai", default="", help="gen lại các cảnh này trong lượt --lan (vd. 8,9)")
    ap.add_argument("--thu", action="store_true")
    a = ap.parse_args()

    import engine as E

    pid = DU_AN[a.kich_ban]
    project = doc(os.path.join(DATA, "projects", pid + ".json"))
    variant = dict(project["variants"][0])
    ttype = doc(os.path.join(DATA, "types", project["template"] + ".json"))
    template = open(os.path.join(DATA, "types", project["template"] + ".txt"), encoding="utf-8").read()
    for k, val in ttype.get("defaults", {}).items():
        variant.setdefault(k, val)
    runs = os.path.join(DATA, "runs", pid)
    os.makedirs(runs, exist_ok=True)
    pre = variant["name"] + "-sua"
    cu = [int(x[len(pre):]) for x in os.listdir(runs) if x.startswith(pre) and x[len(pre):].isdigit()]
    lan = a.lan or (max(cu, default=0) + 1)
    out = os.path.join(runs, f"{pre}{lan}")
    lai = [int(x) for x in re.findall(r"\d+", a.lai)]
    if lai and not (a.lan and os.path.isdir(out)):
        sys.exit("--lai cần --lan của một lượt đã có")

    s = doc(os.path.join(DATA, "settings.json"))
    key = str(s.get("api_key", "")).strip() or E.G.read_key()
    if not key:
        sys.exit("Không đọc được khoá LUO-API (Studio chưa cài đặt?)")
    api_url = s.get("api_url") or "http://127.0.0.1:18610"
    try:
        urllib.request.urlopen(api_url + "/health", timeout=5).read()
    except urllib.error.HTTPError:
        pass   # API trả lời là đang chạy
    except Exception as ex:  # noqa: BLE001
        sys.exit(f"LUO-API không chạy ở {api_url} ({ex}): mở LUO Studio trước")
    if "[CAT LOI]" not in template:
        sys.exit("Loại dự án trong Studio chưa phải bản đã sửa (thiếu [CAT LOI])")
    print(f"Luồng riêng f367a5ff: dự án {pid}, biến thể {variant['name']}, lượt {lan} → {out}", flush=True)
    if a.thu:
        print(f"(--thu) {len(variant['LUOT'])} lượt thoại, LUO-API OK, không gen.")
        return

    lock = open(os.path.join(DATA, "luong-rieng-f367a5ff.lock"), "a+")
    try:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        sys.exit("Luồng riêng đang bận (một lượt khác của dự án này đang chạy)")

    os.makedirs(out, exist_ok=True)
    for n in lai:
        for suf in ("clip.mp4", "cut.mp4", "last.png", "cut.mp4.pre", "pre_clip.mp4", "pre_end.png"):
            p = os.path.join(out, f"scene{n}_{suf}")
            if os.path.exists(p):
                os.remove(p)
    logf = open(os.path.join(out, "luong-rieng.log"), "a", encoding="utf-8")
    trang = {}

    def ghi(msg):
        line = time.strftime("%H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    def emit(ev, **kw):
        if ev == "log":
            ghi(("[!] " if kw.get("level") == "warn" else "") + kw["msg"])
        elif ev == "scene" and kw.get("state") and trang.get(kw.get("n")) != (kw["state"], kw.get("note", "")):
            trang[kw["n"]] = (kw["state"], kw.get("note", ""))
            ghi(f"cảnh {kw['n']}: {kw['state']} {kw.get('note', '')}".rstrip())

    b = lambda k, d: bool(s.get(k, d))
    opts = {"api_url": api_url, "api_key": key, "timeout": int(s.get("timeout", 900)), "retries": int(s.get("retries", 2)), "cut": b("cut", True),
            "speedfix": b("speedfix", True), "speed_max": float(s.get("speed_max", 1.25)), "chat_every": int(s.get("chat_every", 1)), "normalize": b("normalize", True),
            "color_mode": str(s.get("color_mode", "anchor")), "color_strength": float(s.get("color_strength", 1.0)), "video_char_refs": b("video_char_refs", True),
            "listen_mode": str(s.get("listen_mode", "idle")), "check_overlap": False, "overlap_retries": int(s.get("overlap_retries", 5)),
            "mouth_sens": str(s.get("mouth_sens", "normal")), "precise_cut": b("precise_cut", True), "muse_directive": b("muse_directive", True),
            "check_camera": b("check_camera", True), "voice_split": b("voice_split", True), "listen_parallel": b("listen_parallel", False),
            "cut_margin": float(s.get("cut_margin", 0.5)), "only": None, "scene_notes": {}, "refs": project.get("refs", []),
            "field_labels": {f["key"]: f.get("label", f["key"]) for f in ttype.get("fields", [])},
            "field_groups": {f["key"]: f.get("group", "other") for f in ttype.get("fields", [])},
            "assets_dir": os.path.join(DATA, "assets", pid)}
    opts["pin"], opts["pin_prefer"] = f"luong-rieng-f367a5ff-{a.kich_ban}-{lan}", None
    avoid = []
    for thu in range(1, 5):
        E.PIN_EXTRA[opts["pin"]] = {"pin_account": None, "pin_avoid": list(avoid)}
        try:
            E.run_variant(variant, template, out, opts, emit, Huy())
            break
        except Exception as ex:  # noqa: BLE001 - như Studio: bỏ clip dở, đổi tài khoản / chờ rồi chạy tiếp từ cảnh đang dở
            bad = getattr(ex, "account", None)
            if bad and bad not in avoid:
                avoid.append(bad)
            for n in range(1, len(variant["LUOT"]) + 1):
                if not os.path.exists(os.path.join(out, f"scene{n}_cut.mp4")):
                    for suf in ("clip.mp4", "last.png"):
                        p = os.path.join(out, f"scene{n}_{suf}")
                        if os.path.exists(p):
                            os.remove(p)
                    break
            ghi(f"[!] lần {thu}/4 lỗi: {ex}")
            if thu == 4:
                raise
            time.sleep(5 if bad else 120)
        finally:
            E.release_pin(opts, opts["pin"])
            E.PIN_EXTRA.pop(opts["pin"], None)

    raw, final, vfile = os.path.join(out, "raw.mp4"), os.path.join(out, "final.mp4"), os.path.join(out, "variant.json")
    ns = studio_funcs("scene_marks", "_pcm", "_match_start")
    marks = ns["scene_marks"](out, raw)
    if not marks:
        sys.exit("Không lập được mốc cảnh cho hậu kỳ")
    with open(vfile, "w", encoding="utf-8") as f:
        json.dump(variant, f, ensure_ascii=False, indent=2)
    ghi("Hậu kỳ…")
    r = subprocess.run([sys.executable, "-I", POST, raw, "--scenes", marks, "--out", final, "--variant", vfile], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        ghi("[!] hậu kỳ lỗi: " + (r.stderr or r.stdout)[-1500:])
        sys.exit(1)
    ghi(f"Xong: {final}")


if __name__ == "__main__":
    main()
