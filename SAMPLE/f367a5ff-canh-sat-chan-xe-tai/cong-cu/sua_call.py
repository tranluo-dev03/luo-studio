"""Sửa tại chỗ MỘT video part 2 (video call xe tải) mà không đụng bản gen của Studio (30/11/2026).

Chép thư mục chạy sang "<biến thể>-sua<N>", rồi trong bản chép:
  --lai 7            gen lại clip NÓI của lượt 7 (giữ clip nghe và mọi lượt khác)
  --ghi-chu "..."    yêu cầu sửa gửi kèm prompt của các lượt gen lại
  --cat 12:0-3.78    chỉ giữ đoạn giây này của cảnh đã ghép (cắt lời lặp), không gen
  --nhanh 8:2.6:3    từ giây 2.6 của cảnh 8 tua nhanh x3 và TẮT TIẾNG đoạn đó (rút khoảng lặng / bỏ câu lặp mà không giật hình:
                     cảnh sau đã khớp khung cuối cũ, cắt đuôi sẽ nhảy tư thế)
sau đó nối lại và chạy hậu kỳ -> final.mp4. Chạy ngoài hàng đợi Studio, dùng LUO-API đang chạy.
Kịch bản này nối khung: --lai gen lại clip nói từ khung cuối cảnh trước; xem lại chỗ nối với cảnh sau.

    .venv\\Scripts\\python.exe SAMPLE\\f367a5ff-canh-sat-chan-xe-tai\\cong-cu\\sua_call.py <dự án> <biến thể> --lan 1 [--lai 7] [--cat 12:0-3.78]

Chạy lại cùng --lan: giữ những gì đã xong; --lai gen lại lần nữa; cảnh đã --cat thì không cắt lại lần hai."""
import argparse
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import luong_rieng as L  # noqa: E402 - cùng môi trường (PATH, LUO-API, engine) với luồng riêng

DUOC = ("Video-call-xe-tai-English-003-Talka-AI-e709", "Video-call-xe-tai-English-005-Aiva-AI-c08a")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("du_an", choices=DUOC)
    ap.add_argument("bien_the")
    ap.add_argument("--lan", type=int, default=1)
    ap.add_argument("--lai", default="")
    ap.add_argument("--ghi-chu", default="")
    ap.add_argument("--cat", action="append", default=[], help="N:từ-đến (giây trong cảnh đã ghép)")
    ap.add_argument("--nhanh", action="append", default=[], help="N:từ-giây:hệ-số (tua nhanh đoạn cuối cảnh, giữ liền hình với cảnh sau)")
    a = ap.parse_args()
    import engine as E

    runs = os.path.join(L.DATA, "runs", a.du_an)
    goc, out = os.path.join(runs, a.bien_the), os.path.join(runs, f"{a.bien_the}-sua{a.lan}")
    if not os.path.isfile(os.path.join(goc, "final.mp4")):
        sys.exit("Không thấy bản gen gốc: " + goc)
    if not os.path.isdir(out):
        shutil.copytree(goc, out, ignore=shutil.ignore_patterns("final.mp4", "raw.mp4", a.bien_the + ".mp4"))
    project = L.doc(os.path.join(L.DATA, "projects", a.du_an + ".json"))
    variant = dict(next(v for v in project["variants"] if v["name"] == a.bien_the))
    ttype = L.doc(os.path.join(L.DATA, "types", project["template"] + ".json"))
    template = open(os.path.join(L.DATA, "types", project["template"] + ".txt"), encoding="utf-8").read()
    for k, val in ttype.get("defaults", {}).items():
        variant.setdefault(k, val)

    lai = [int(x) for x in a.lai.split(",") if x.strip()]
    for n in lai:
        for suf in ("spk.mp4", "spk_khop.mp4", "spkcut.mp4", "spklast.png", "cut.mp4", "last.png"):
            p = os.path.join(out, f"scene{n}_{suf}")
            if os.path.exists(p):
                os.remove(p)
    for spec in a.cat:
        n, doan = spec.split(":")
        t0, t1 = (float(x) for x in doan.split("-"))
        cut = os.path.join(out, f"scene{int(n)}_cut.mp4")
        giu = cut + ".truoc-cat.mp4"
        if os.path.exists(giu):
            print(f"Cảnh {n}: đã cắt ở lượt trước, giữ nguyên", flush=True)
            continue
        shutil.copyfile(cut, giu)
        d = t1 - t0
        E.sh(["ffmpeg", "-y", "-v", "error", "-i", giu, "-ss", f"{t0}", "-t", f"{d}", "-af", f"afade=t=out:st={t0 + d - 0.03:.3f}:d=0.03",
              "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", cut])
        E.grab_frame(cut, os.path.join(out, f"scene{int(n)}_last.png"), sseof=-0.06)
        print(f"Cảnh {n}: giữ {t0}-{t1}s ({E.duration(giu):.2f}s -> {E.duration(cut):.2f}s)", flush=True)

    for spec in a.nhanh:
        n, t0, he = spec.split(":")
        n, t0, he = int(n), float(t0), float(he)
        cut = os.path.join(out, f"scene{n}_cut.mp4")
        giu = cut + ".truoc-cat.mp4"
        if os.path.exists(giu):
            print(f"Cảnh {n}: đã sửa nhịp ở lượt trước, giữ nguyên", flush=True)
            continue
        shutil.copyfile(cut, giu)
        loc = (f"[0:v]split[v0][v1];[v0]trim=0:{t0},setpts=PTS-STARTPTS[a];[v1]trim=start={t0},setpts=(PTS-STARTPTS)/{he}[b];[a][b]concat=n=2:v=1:a=0,fps=30[v];"
               f"[0:a]asplit[s0][s1];[s0]atrim=0:{t0},asetpts=PTS-STARTPTS[c];[s1]atrim=start={t0},asetpts=PTS-STARTPTS,atempo={he},volume=0[d];[c][d]concat=n=2:v=0:a=1[s]")
        E.sh(["ffmpeg", "-y", "-v", "error", "-i", giu, "-filter_complex", loc, "-map", "[v]", "-map", "[s]",
              "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", cut])
        E.grab_frame(cut, os.path.join(out, f"scene{n}_last.png"), sseof=-0.06)
        print(f"Cảnh {n}: từ {t0}s tua nhanh x{he} ({E.duration(giu):.2f}s -> {E.duration(cut):.2f}s)", flush=True)

    s = L.doc(os.path.join(L.DATA, "settings.json"))
    key = str(s.get("api_key", "")).strip() or E.G.read_key()
    if not key:
        sys.exit("Không đọc được khoá LUO-API")
    b = lambda k, d: bool(s.get(k, d))
    opts = {"api_url": s.get("api_url") or "http://127.0.0.1:18610", "api_key": key, "timeout": int(s.get("timeout", 900)), "retries": int(s.get("retries", 2)), "cut": b("cut", True),
            "speedfix": b("speedfix", True), "speed_max": float(s.get("speed_max", 1.25)), "chat_every": int(s.get("chat_every", 1)), "normalize": b("normalize", True),
            "color_mode": str(s.get("color_mode", "anchor")), "color_strength": float(s.get("color_strength", 1.0)), "video_char_refs": b("video_char_refs", True),
            "listen_mode": str(s.get("listen_mode", "idle")), "check_overlap": False, "overlap_retries": int(s.get("overlap_retries", 5)),
            "mouth_sens": str(s.get("mouth_sens", "normal")), "precise_cut": b("precise_cut", True), "muse_directive": b("muse_directive", True),
            "check_camera": b("check_camera", True), "voice_split": b("voice_split", True), "listen_parallel": False,
            "cut_margin": float(s.get("cut_margin", 0.5)), "only": None, "scene_notes": {str(n): a.ghi_chu for n in lai} if a.ghi_chu else {},
            "refs": project.get("refs", []),
            "field_labels": {f["key"]: f.get("label", f["key"]) for f in ttype.get("fields", [])},
            "field_groups": {f["key"]: f.get("group", "other") for f in ttype.get("fields", [])},
            "assets_dir": os.path.join(L.DATA, "assets", a.du_an)}
    opts["pin"], opts["pin_prefer"] = f"sua-call-{a.du_an[-4:]}-{a.lan}-{os.getpid()}", None

    def emit(ev, **kw):
        if ev == "log":
            print(("[!] " if kw.get("level") == "warn" else "") + kw["msg"], flush=True)

    avoid = []
    for thu in range(1, 5):
        E.PIN_EXTRA[opts["pin"]] = {"pin_account": None, "pin_avoid": list(avoid)}
        try:
            E.run_variant(variant, template, out, opts, emit, L.Huy())
            break
        except Exception as ex:  # noqa: BLE001 - như Studio: đổi tài khoản rồi chạy tiếp
            bad = getattr(ex, "account", None)
            if bad and bad not in avoid:
                avoid.append(bad)
            print(f"[!] lần {thu}/4 lỗi: {ex}", flush=True)
            if thu == 4:
                raise
        finally:
            E.release_pin(opts, opts["pin"])
            E.PIN_EXTRA.pop(opts["pin"], None)

    raw, final, vfile = os.path.join(out, "raw.mp4"), os.path.join(out, "final.mp4"), os.path.join(out, "variant.json")
    marks = L.studio_funcs("scene_marks", "_pcm", "_match_start")["scene_marks"](out, raw)
    if not marks:
        sys.exit("Không lập được mốc cảnh cho hậu kỳ")
    with open(vfile, "w", encoding="utf-8") as f:
        json.dump(variant, f, ensure_ascii=False, indent=2)
    post = os.path.join(L.PRODUCTION, "types", "xe-tai-call-app", "post.py")
    r = subprocess.run([sys.executable, "-I", post, raw, "--scenes", marks, "--out", final, "--variant", vfile], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("Hậu kỳ lỗi: " + (r.stderr or r.stdout)[-1500:])
    print("Xong: " + final, flush=True)


if __name__ == "__main__":
    main()
