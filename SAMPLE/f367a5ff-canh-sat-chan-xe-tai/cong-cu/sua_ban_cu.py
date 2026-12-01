"""Sửa VIDEO CŨ của dự án "Cảnh sát chặn xe tải ban đêm" từ CHÍNH các clip đã gen (không gọi Muse lần nào): cắt lại + ghép + phụ đề.
    .venv\\Scripts\\python.exe SAMPLE\\f367a5ff-canh-sat-chan-xe-tai\\cong-cu\\sua_ban_cu.py <thư mục cũ> <thư mục mới>
Sửa được: đoạn mở đầu chèn sai, cắt mất màn trao giấy, im lặng đầu cảnh / tiếng thừa, quãng ngắt giữa câu, phụ đề lệch.
Không sửa được (nằm trong hình / tiếng của clip): lời thoại, đạo cụ, tay, ánh mắt, chữ trên xe. Giữ nguyên lời của lượt cũ (variant.json cũ)."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("luong_rieng", os.path.join(HERE, "luong_rieng.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)   # đặt PATH, HF_HOME, sys.path như luồng riêng

import engine as E  # noqa: E402

PID = L.DU_AN["goc"]


def cam_gen(*a, **k):
    raise RuntimeError("Công cụ sửa bản cũ KHÔNG được gen: thiếu clip trong thư mục")


def main():
    cu, moi = (os.path.abspath(x) for x in sys.argv[1:3])
    variant = L.doc(os.path.join(cu, "variant.json"))
    n = len(variant["LUOT"])
    thieu = [i for i in range(1, n + 1) if not os.path.exists(os.path.join(cu, f"scene{i}_clip.mp4"))]
    if thieu:
        sys.exit(f"Thư mục cũ thiếu clip cảnh {thieu}")
    if os.path.exists(moi):
        sys.exit(f"Đã có {moi}: chọn tên khác")
    os.makedirs(moi)
    for f in [f"scene{i}_clip.mp4" for i in range(1, n + 1)] + ["scene1_start.png"]:
        shutil.copy(os.path.join(cu, f), os.path.join(moi, f))

    project = L.doc(os.path.join(L.DATA, "projects", PID + ".json"))
    ttype = L.doc(os.path.join(L.DATA, "types", project["template"] + ".json"))
    template = open(os.path.join(L.DATA, "types", project["template"] + ".txt"), encoding="utf-8").read()
    s = L.doc(os.path.join(L.DATA, "settings.json"))
    E.Api.generate = cam_gen
    E.start_jump = lambda *a, **k: None   # đèn pin rọi lên bị nhận nhầm là "nhảy hình" -> đứng hình 1,5 s đầu cảnh 1 trong lúc đang nói
    opts = {"api_url": s.get("api_url") or "http://127.0.0.1:18610", "api_key": "khong-gen", "timeout": 30, "retries": 0, "cut": True, "speedfix": bool(s.get("speedfix", True)),
            "speed_max": float(s.get("speed_max", 1.25)), "chat_every": 0, "normalize": bool(s.get("normalize", True)), "color_mode": str(s.get("color_mode", "anchor")),
            "color_strength": float(s.get("color_strength", 1.0)), "video_char_refs": True, "listen_mode": "idle", "check_overlap": False, "precise_cut": True,
            "muse_directive": True, "check_camera": False, "check_speech": True, "voice_split": True, "cut_margin": float(s.get("cut_margin", 0.5)), "only": None,
            "scene_notes": {}, "refs": project.get("refs", []), "field_labels": {}, "field_groups": {f["key"]: f.get("group", "other") for f in ttype.get("fields", [])},
            "assets_dir": os.path.join(L.DATA, "assets", PID), "pin": "sua-ban-cu", "pin_prefer": None}

    def emit(ev, **kw):
        if ev == "log":
            print(("[!] " if kw.get("level") == "warn" else "") + kw["msg"], flush=True)

    E.run_variant(variant, template, moi, opts, emit, L.Huy())
    raw, final, vfile = (os.path.join(moi, x) for x in ("raw.mp4", "final.mp4", "variant.json"))
    marks = L.studio_funcs("scene_marks", "_pcm", "_match_start")["scene_marks"](moi, raw)
    with open(vfile, "w", encoding="utf-8") as f:
        json.dump(variant, f, ensure_ascii=False, indent=2)
    r = subprocess.run([sys.executable, "-I", L.POST, raw, "--scenes", marks, "--out", final, "--variant", vfile], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout[-2500:])
    if r.returncode:
        sys.exit("Hậu kỳ lỗi: " + r.stderr[-1500:])
    print("Xong:", final)


if __name__ == "__main__":
    main()
