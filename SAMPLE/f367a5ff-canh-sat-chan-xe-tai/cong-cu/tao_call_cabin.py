"""Phần 2 (video call) cho các bản English của dự án xe tải 003 Talka AI / 005 Aiva AI (30/11/2026, theo yêu cầu):
đúng nhân vật + BOT theo tên biến thể phần 1, mặc đúng đồ phần 1, ngồi trong cabin xe tải ĐANG ĐỖ (không chạy).
    .venv\\Scripts\\python.exe SAMPLE\\f367a5ff-canh-sat-chan-xe-tai\\cong-cu\\tao_call_cabin.py                 # kịch bản + biến thể + thể loại
    ... tao_call_cabin.py anh [--chi <chuỗi trong tên>,...] [--lai]        # gen ảnh gốc người lái (LUO-API) từ khung thật phần 1 + ảnh kho
    ... tao_call_cabin.py dat <id dự án Studio> [...]                      # chép ảnh gốc vào thư mục chạy (base_HOC.png) TRƯỚC khi xếp hàng
Ra: ../phan-2-call/{KICH-BAN-CALL-XE-TAI.txt, BIEN-THE-CALL-XE-TAI-003.json, ...-005.json, anh/}, app/production/types/xe-tai-call-app/.
Người học KHÔNG gửi ảnh tham chiếu trong biến thể (như bản video call sân khấu 29/11): ảnh gốc base_HOC.png đã mang mặt, đồ và cabin.
Lời và BOT: đơn "FORM TÊN: English_..." người dùng gửi (SAMPLE/speaker-tang-4-aiva/don-hang-aiva.txt), chỉ đổi tên app. Bản English CHỈ dùng
nhân vật thị trường Âu Mỹ, kể cả BOT (người dùng, 30/11): tên biến thể part 2 vì vậy khác part 1 ở mã BOT, ghép theo MÃ TÀI XẾ."""
import concurrent.futures as cf
import json
import os
import shutil
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
DU_AN = os.path.normpath(os.path.join(HERE, ".."))
SAMPLE = os.path.dirname(DU_AN)
ROOT = os.path.dirname(SAMPLE)
OUT = os.path.join(DU_AN, "phan-2-call")
ANH = os.path.join(OUT, "anh")
LOAI = "xe-tai-call-app"
TYPE_DIR = os.path.join(ROOT, "app", "production", "types", LOAI)
DATA = os.path.join(ROOT, "userdata", "studio")
PART1 = {"003": "Canh-sat-chan-xe-tai-003-Talka-AI-76ae", "005": "Canh-sat-chan-xe-tai-005-Aiva-AI-e5ee"}
APP = {"003": "Talka AI", "005": "Aiva AI"}
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SCRIPT = '''[HAU KY]:
loai: xe-tai-call-app

[GHI CHU]:
Part 2 của video xe tải (bản English): video call với gia sư AI. Ô trên = gia sư AI (nền đen), toàn khung = tài xế ngồi trong cabin xe tải ĐANG ĐỖ.
13 lượt, mỗi lượt một cảnh. Ghép sau part 1 bằng branding.py --extra. Ảnh gốc tài xế (base_HOC.png) đặt sẵn: tao_call_cabin.py dat <dự án>.

[GHEP HAI LOP]:
nen: HOC
khung DAY: 0.02, 0.01, 0.96, 0.32
bo goc: 0.05
vien: #FFFFFF, 3
nghe: moi canh
khoa cam: co

[STYLE LOCK]:
Vertical 9:16 short-form social video look shot like real smartphone footage, the same lighting as in the start frame, crisp focus on the face, photorealistic live-action look: natural textures, real camera footage, NOT animated, NOT cartoon, NOT 3D-render. No text, captions or watermarks anywhere in the frame.

[NHAN VAT DAY]:
{{TEN_DAY}}: {{NGUOI_DAY}}. Framed for a wide call-window: head and shoulders centred in the middle of the frame, empty black space on both sides, in front of {{NEN_DAY}}. The camera is locked off and never moves: the head and shoulders keep exactly the same size and position in the frame in every clip, no push-in, no zoom. The lips and jaw move naturally with every word. {{TEN_DAY}} looks identical in every clip: the same face, hair, eyes, neck joints and clothes, exactly as in the start frame; the only markings are the small built-in emblems of the reference photo. VOICE: {{GIONG_DAY}}, the exact same voice in every clip (same timbre, pitch, speed and loudness; never a different voice).

[NGHE DAY]:
{{TEN_DAY}} waits calmly facing the camera: eyes on the lens, head steady, a faint friendly look. Lips stay sealed.

[NHAN VAT HOC]:
{{TEN_HOC}}: {{NGUOI_HOC}}. Fixed camera, exactly the framing of the start frame: chest-up, facing the camera, the face in the LOWER half of the frame (the upper part is covered later by a call window and subtitles), sitting in {{NEN_HOC}}. The truck is PARKED with the engine off and stays completely still for the whole clip: nothing outside the window moves, the lamps and the parked trailers stay exactly where they are, no road, no passing lights, no vibration, no rocking. The clothes, hair, seat, cab and view stay exactly as in the start frame from the first frame to the last; {{TEN_HOC}} is the only person. {{DONG_HOC}} Between lines the head position, posture and hands return to the same relaxed rest pose, so every clip starts and ends in the same pose. The camera never moves. VOICE: {{GIONG_HOC}}, the same timbre, pitch and loudness in every clip.

[NGHE HOC]:
{{TEN_HOC}} listens: the face stays turned to the camera and the eyes stay OPEN, bright and alert, looking straight into the lens for the whole clip, only brief quick natural blinks, the head upright and level, friendly attentive expression, sitting completely still in the parked truck in the same resting pose as every other clip, hands resting low. The view outside the window stays frozen. Lips stay sealed.

[VIDEO SUFFIX]:
Natural spontaneous conversational delivery, not text-to-speech, brisk and clear (about 3 words per second, short lines a little faster), light natural breaths, a smile audible in the voice when the line is positive. Clean voice only, no music, no engine sound, no traffic, no background sound effects, no echo.

[NEGATIVE]:
text, letters, captions, subtitles, logos, icons, watermark, another background, change of clothes, sound-wave graphics; the truck driving or moving, scenery sliding past the window, a road in motion, motion blur outside, passing headlights, flashing lights; the driver holding the steering wheel, a phone in the driver's hand; a second person, a police officer; camera cuts, zoom, push-in, pan, shake; cartoon, animation, 3D render, illustration, painting, face morphing, outfit change, age or style drift; distorted face; extra or missing fingers; jerky or exaggerated gestures; slow, dragged or stretched speech; flat monotone voice; background music; engine noise; echo or reverb
'''

NEN_HOC = ("the driver's seat of a parked semi-truck cab at night, exactly as in the start frame: the tall dark seat back, the dim cab ceiling and sleeper curtain, a soft warm cab light, "
           "and through the side window the still, empty truck-stop lot with a few steady orange lamps and parked trailers, softly out of focus")
LOI = [("day", "Where are you from?", "curious", {}),
       ("hoc", "I am Mexico.", "cheerful", {"fx": "wrong", "c": "red", "icon": "x"}),
       ("day", 'Almost! But the correct way to say it is, "I am from Mexico."', "warm", {"fx": "right", "c": "green", "icon": "check", "to": "I am from Mexico"}),
       ("hoc", "Oh, I always make that same mistake.", "embarrassed", {}),
       ("day", "That's why I'm here! To help you improve your English.", "warm", {}),
       ("hoc", "But I don't have any money.", "worried", {}),
       ("day", "Money? You don't have to pay anything! Forget about expensive apps and courses. With {APP}, you can practice English completely for free.", "reassuring", {}),
       ("hoc", "Really?", "surprised", {}),
       ("day", "Of course! No tricks. Just real English conversations with your AI tutor.", "friendly", {}),
       ("hoc", "Like having a real tutor?", "curious", {}),
       ("day", "Exactly! {APP} helps you improve your grammar, pronunciation, and speak English with more confidence.", "encouraging", {}),
       ("hoc", "Perfect! Then I'm going to download {APP} right now.", "confident", {}),
       ("day", "Great decision! Let's practice English together!", "upbeat", {})]
GIONG_BOT = {"nu": "a calm, clear, warm female voice around 205-225 Hz, native American English, patient and encouraging",
             "nam": "a calm, clear, warm young man's voice, a baritone around 125-145 Hz, native American English, patient and encouraging"}

GEN_PY = '''"""Gen thể loại xe-tai-call-app (sinh bằng SAMPLE/f367a5ff-canh-sat-chan-xe-tai/cong-cu/tao_call_cabin.py): ghép 2 lớp như video call speaker,
dùng nguyên phần kiểm lời của speaker-tang-4-call (003 Talka AI) / speaker-tang-4-aiva-call (005 Aiva AI) theo HAU_KY.app của biến thể."""
import importlib.util
import os


def run(vdata, template, out_dir, opts, emit, cancel):
    app = str((vdata.get("HAU_KY") or {}).get("app") or "003")
    loai = "speaker-tang-4-aiva-call" if app == "005" else "speaker-tang-4-call"
    if not os.path.exists(os.path.join(out_dir, "base_HOC.png")):
        raise RuntimeError("Thiếu ảnh gốc người lái (base_HOC.png): chạy tao_call_cabin.py dat <dự án> trước khi xếp hàng, "
                           "nếu không Muse tự dựng người và trang phục khác phần 1")
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", loai, "gen.py")
    s = importlib.util.spec_from_file_location("gen_xtcall_" + app, p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m.run(vdata, template, out_dir, opts, emit, cancel)
'''

POST_PY = '''"""Hậu kỳ xe-tai-call-app (sinh bằng tao_call_cabin.py): phụ đề như video call speaker, tiếng Anh (Whisper small.en)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_chung"))
import hau_ky  # noqa: E402
import phu_de as PD  # noqa: E402

_goc = PD.align


def _align(*a, **k):
    out = []   # dấu ngoặc kép cuối câu bị tách thành ô phụ đề riêng: gộp vào ô liền trước
    for u in _goc(*a, **k):
        if out and not re.search(r"\\w", str(u.get("t", ""))) and u.get("lid") == out[-1].get("lid"):
            out[-1]["t"] = str(out[-1]["t"]) + str(u["t"]).strip()
            out[-1]["e"] = max(out[-1]["e"], u["e"])
            continue
        out.append(u)
    return out


PD.align = _align

if __name__ == "__main__":
    hau_ky.main(HERE, sys.argv[1:])
'''


def doc(p):
    with open(p, encoding="utf-8-sig") as f:
        return json.load(f)


def ghi(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def part1(app):
    return [v for v in doc(os.path.join(DATA, "projects", PART1[app] + ".json"))["variants"] if v["name"].startswith("English_")]


def ta_nguoi(s):
    """Lời tả người + đồ của phần 1; mũ trong video phần 1 thực tế đội xuôi (Muse không đội ngược) nên tả đúng như đã hiện."""
    return s.replace("baseball cap worn backwards", "baseball cap worn forward with the brim to the front")


def ma_tx(ten):
    """Mã tài xế trong tên biến thể (English_<mã>_<BOT>): khoá của ảnh gốc và khoá để ghép với part 1."""
    return ten.split("_")[1]


def ma_bot(app, ma):
    """BOT thị trường Âu Mỹ theo đơn "FORM TÊN: English_..." (don-hang-aiva.txt, cả Talka và Aiva): số 01-05 và 06-10 mỗi giới một BOT."""
    nam, dau = ma.startswith("NAM"), int(ma.rsplit("-", 1)[1]) <= 5
    bang = {"003": ("TALKA-DEF-AUMY-02", "TALKA-AVA-AUMY-03", "TALKA-AVA-AUMY-01", "TALKA-DEF-AUMY-01"),
            "005": ("AIVA-DEF-AUMY-01", "AIVA-AVA-AUMY-01", "AIVA-DEF-AUMY-03", "AIVA-AVA-AUMY-02")}
    return "BOT-" + bang[app][(0 if nam else 2) + (0 if dau else 1)]


def bien_the(app):
    bots = {r["ma"]: r for r in doc(os.path.join(SAMPLE, "_chung", "kho-nhan-vat", "danh-muc.json"))["bot"]}
    out = []
    for a in part1(app):
        ma = ma_tx(a["name"])
        bot = bots[ma_bot(app, ma)]
        gioi_bot = "nam" if bot["mo_ta"].startswith("a male") else "nu"
        nam = ma.startswith("NAM")
        luot = [{"who": w, "text": t.replace("{APP}", APP[app]), "emo": e, **(x or {"fx": "none"})} for w, t, e, x in LOI]
        out.append({
            "name": f"English_{ma}_{bot['ma']}",
            "TEN_DAY": "the AI tutor", "NGUOI_DAY": bot["mo_ta"].rstrip(". "), "GIONG_DAY": GIONG_BOT[gioi_bot], "NEN_DAY": "a plain pure black background",
            "TEN_HOC": "the driver",
            "NGUOI_HOC": ta_nguoi(a["NGUOI_HOC"]) + ", with the face, hair, skin tone, build and clothes exactly as in the start frame (a real person filmed on camera)",
            "GIONG_HOC": a["GIONG_HOC"].split(", relaxed")[0] + ", speaking English, a little hesitant at first, brighter and more confident later; a real person, not an actor",
            "NEN_HOC": NEN_HOC,
            "DONG_HOC": f"{'He' if nam else 'She'} sits relaxed in the seat, both hands resting low in the lap and away from the steering wheel, with only tiny natural movements.",
            "POS_DAY": "TOP", "POS_HOC": "BOTTOM", "LUOT": luot, "HAU_KY": {"ngon_ngu": "en", "app": app},
            "refs": {"NGUOI_DAY": bot["ma"]}})
    assert len(out) == 10, (app, len(out))
    return out


def kich_ban():
    ghi(os.path.join(OUT, "KICH-BAN-CALL-XE-TAI.txt"), SCRIPT)
    for app in PART1:
        ghi(os.path.join(OUT, f"BIEN-THE-CALL-XE-TAI-{app}.json"), json.dumps(bien_the(app), ensure_ascii=False, indent=2))
    ghi(os.path.join(TYPE_DIR, "gen.py"), GEN_PY)
    ghi(os.path.join(TYPE_DIR, "post.py"), POST_PY)
    cfg = doc(os.path.join(ROOT, "app", "production", "types", "speaker-tang-4-call", "config.json"))
    cfg.pop("phu_de_theo_ngon_ngu", None)
    cfg["phu_de"]["whisper"] = "small.en"
    ghi(os.path.join(TYPE_DIR, "config.json"), json.dumps(cfg, ensure_ascii=False, indent=1))
    print("ok: kịch bản, 2 tệp biến thể, thể loại", LOAI)


# ---------------------------------------------------------------- ảnh gốc người lái
PROMPT = ('''Create exactly one still image (not a video), vertical 9:16, a photorealistic real smartphone video-call picture.
WHO: {nguoi}.
SCENE: this person sits in the driver's seat of a semi-truck cab at night. The truck is parked with the engine off in a truck-stop lot. The phone camera is fixed in front of them at chest height, inside the cab, looking back at the driver.
FRAMING (important): chest-up, centred, facing the lens. The person is placed LOW in the frame: the top of the head (hair or cap included) is at about 44% of the frame height measured from the top, the chin at about 63%, the shoulders and chest fill the bottom of the frame. The whole upper 40% of the frame shows only the cab: the dim ceiling, the top of the tall seat back and a sleeper curtain.
BACKGROUND: {nen}.
LIGHT: soft warm cab light on the face, natural skin texture, the face clearly visible and well exposed.
POSE: looking into the lens, mouth gently closed, calm friendly expression, both hands resting low in the lap (out of frame or barely visible), not touching the steering wheel, holding nothing.
REFERENCE #1 is a photo of THIS SAME PERSON taken a few minutes earlier tonight: copy the face, hair, skin tone and EVERY piece of clothing exactly (same garments, same colours, same layers, any cap worn the same way). Do NOT copy its pose, framing, truck exterior, window frame, mirror or phone.
REFERENCE #2 is the same person in a studio: use it only to confirm the face and hair; IGNORE its clothes and its green background completely.
Exactly one person. No phone visible, no text, no letters, no logos, no captions anywhere. Output only the image.''')


def khung_part1(app, ten):
    """Cắt người lái (đầu + thân trên) từ khung cận cảnh 11 của video phần 1."""
    import cv2
    import numpy as np
    sys.path.insert(0, os.path.join(ROOT, "app", "luo-studio"))
    import face_mesh as FM
    p = os.path.join(DATA, "runs", PART1[app], ten, "scene11_start.png")
    im = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
    h, w = im.shape[:2]
    lm = FM.landmarker()
    try:
        box = None
        for fx, fy, fw, fh in ((0, 0, 0.8, 0.65), (0, 0.1, 0.6, 0.45)):   # tìm mặt trong vùng trên-trái (chỗ cửa cabin)
            x0, y0 = int(fx * w), int(fy * h)
            sub = cv2.resize(im[y0:y0 + int(fh * h), x0:x0 + int(fw * w)], None, fx=2, fy=2)
            pts = lm.find(cv2.cvtColor(sub, cv2.COLOR_BGR2RGB))
            if pts:
                xs = [x0 + q.x * sub.shape[1] / 2 for q in pts]
                ys = [y0 + q.y * sub.shape[0] / 2 for q in pts]
                box = (min(xs), min(ys), max(xs), max(ys))
                break
    finally:
        lm.close()
    if box:
        a, b, c, d = box
        fw, fh, mx = c - a, d - b, (a + c) / 2
        cat = im[int(max(0, b - 0.8 * fh)):int(min(h, d + 2.6 * fh)), int(max(0, mx - 2.0 * fw)):int(min(w, mx + 2.0 * fw))]
    else:
        cat = im[int(0.1 * h):int(0.62 * h), 0:int(0.72 * w)]
    k = 900 / max(cat.shape[:2])
    cat = cv2.resize(cat, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4)
    out = os.path.join(ANH, "khung-part1", ma_tx(ten) + ".png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cv2.imencode(".png", cat)[1].tofile(out)
    return out, bool(box)


def anh(chi, lai):
    import time
    os.environ["PATH"] = os.path.join(ROOT, "bin") + os.pathsep + os.environ.get("PATH", "")
    os.environ.setdefault("MUSE2API_HOME", os.path.join(ROOT, "userdata", "api"))
    os.environ.setdefault("MUSE2API_ENV_FILE", os.path.join(ROOT, "userdata", "api", ".env"))
    os.environ["LUO_STUDIO_DATA"] = DATA
    sys.path[:0] = [os.path.join(ROOT, "app", "luo-studio"), os.path.join(ROOT, "app", "production"), os.path.join(ROOT, "app")]
    import engine as E
    import split as SP
    s = doc(os.path.join(DATA, "settings.json"))
    key = str(s.get("api_key", "")).strip() or E.G.read_key()
    url = s.get("api_url") or "http://127.0.0.1:18610"
    cfg = SP.parse(SCRIPT)[0]
    viec = []
    for app in PART1:
        for v, a in zip(bien_the(app), part1(app)):
            ten = ma_tx(v["name"])
            dich = os.path.join(ANH, ten + ".png")
            if chi and not any(c in v["name"] for c in chi):
                continue
            if os.path.exists(dich) and not lai:
                continue
            crop, co_mat = khung_part1(app, a["name"])   # dò mặt tuần tự (mediapipe), phần gen mới chạy song song
            kho = os.path.join(DATA, "assets", PART1[app], a["refs"]["NGUOI_HOC"][0]["file"])
            assert os.path.isfile(kho), kho
            viec.append((ten, dich, crop, kho, ta_nguoi(a["NGUOI_HOC"]), co_mat))
    print("cần gen", len(viec), "ảnh", flush=True)
    khoa = threading.Lock()

    def mot(x):
        ten, dich, crop, kho, nguoi, co_mat = x
        E.set_prompt_prefix({"muse_directive": s.get("muse_directive", True)})
        api = E.Api(url, key)
        for lan in range(1, 4):
            try:
                b = api.generate("image", PROMPT.format(nguoi=nguoi, nen=NEN_HOC), [E.G.data_url(crop), E.G.data_url(kho)], None, timeout=600, aspect="9:16")
                if E.G.kind_of(b) == "video":
                    raise RuntimeError("Muse trả video thay vì ảnh")
                with khoa:
                    if os.path.exists(dich):
                        shutil.move(dich, dich[:-4] + f".cu{int(time.time())}.png")
                    open(dich, "wb").write(b)
                    span = SP.head_span(dich)
                    need = SP.panel_clear_y(cfg, span)
                    note = f"đỉnh đầu {span[0] * 100:.0f}% cằm {span[1] * 100:.0f}%" if span else "KHÔNG dò được mặt"
                    if need:
                        dy = min(0.35, need + 0.03 - span[0])
                        shutil.copy(dich, dich[:-4] + ".truoc-dich.png")
                        SP.shift_down(dich, dy)
                        note += f" -> dịch xuống {dy * 100:.0f}%"
                print(f"{ten}: xong | {'cắt theo mặt' if co_mat else 'cắt khung cố định'} | {note}", flush=True)
                return True
            except Exception as ex:  # noqa: BLE001
                print(f"{ten}: lần {lan} lỗi: {str(ex)[:200]}", flush=True)
                time.sleep(20)
        return False

    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        kq = list(ex.map(mot, viec))
    print(f"xong {sum(kq)}/{len(kq)}")


def dat(pids):
    for pid in pids:
        p = doc(os.path.join(DATA, "projects", pid + ".json"))
        for v in p["variants"]:
            src = os.path.join(ANH, ma_tx(v["name"]) + ".png")
            assert os.path.isfile(src), "thiếu ảnh gốc " + v["name"]
            d = os.path.join(DATA, "runs", pid, v["name"])
            os.makedirs(d, exist_ok=True)
            dst = os.path.join(d, "base_HOC.png")
            if os.path.exists(dst) and any(f.startswith("scene") for f in os.listdir(d)):
                print("giữ nguyên (đã gen cảnh):", v["name"])
                continue
            shutil.copyfile(src, dst)
        print(pid, "đã đặt ảnh gốc cho", len(p["variants"]), "biến thể")


if __name__ == "__main__":
    lenh = sys.argv[1] if len(sys.argv) > 1 else ""
    if lenh == "anh":
        chi = sys.argv[sys.argv.index("--chi") + 1].split(",") if "--chi" in sys.argv else []
        anh(chi, "--lai" in sys.argv)
    elif lenh == "dat":
        dat(sys.argv[2:])
    else:
        kich_ban()
