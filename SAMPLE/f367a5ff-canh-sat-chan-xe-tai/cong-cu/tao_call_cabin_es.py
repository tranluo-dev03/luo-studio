"""Phần 2 (video call) bản TÂY BAN NHA cho xe tải 005 Aiva AI, CHỈ 6 tài xế chưa có clip call (01/12/2026, người dùng bảo "Gen 6 bản"):
dựng như bản English (tài xế trong cabin xe tải ĐANG ĐỖ, đúng đồ phần 1), lời theo đơn "FORM TÊN: Spanish_..." (don-hang-aiva.txt),
BOT Latin trùng tên biến thể phần 1. Dùng lại hàm của tao_call_cabin.py; thể loại riêng xe-tai-call-es (gen/hậu kỳ của speaker-tang-4-aiva-call).
    .venv\\Scripts\\python.exe SAMPLE\\f367a5ff-canh-sat-chan-xe-tai\\cong-cu\\tao_call_cabin_es.py          # kịch bản + biến thể + thể loại
    ... tao_call_cabin_es.py anh [--chi <mã>,...] [--lai]      # ảnh gốc tài xế
    ... tao_call_cabin_es.py dat <id dự án Studio>             # chép base_HOC.png vào thư mục chạy TRƯỚC khi xếp hàng"""
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tao_call_cabin as M  # noqa: E402

THIEU = ("NAM-30-45-LAT-04", "NAM-30-45-LAT-05", "NAM-20-30-LAT-03", "NAM-20-30-LAT-04", "NU-30-45-LAT-04", "NU-20-30-LAT-03")
LOAI = "xe-tai-call-es"
TYPE_DIR = os.path.join(M.ROOT, "app", "production", "types", LOAI)
KICH_BAN = os.path.join(M.OUT, "KICH-BAN-CALL-XE-TAI-ES.txt")
BIEN_THE = os.path.join(M.OUT, "BIEN-THE-CALL-XE-TAI-005-ES.json")
# người bản ngữ Mexico đã dùng cho BOT ở bản video call sân khấu Spanish 29/11
GIONG_BOT = "a calm, clear, warm female-leaning voice around 205-225 Hz, speaking Spanish with the English words kept in English, patient and encouraging"
LOI = [  # đơn "FORM TÊN: Spanish_..." Aiva AI, nguyên văn
    "Where are you from?", "I am Mexico.", '¡Casi! Pero la forma correcta de decirlo es: "I am from Mexico."', "Ay, siempre cometo ese mismo error.",
    "¡Para eso estoy aquí! Para ayudarte a mejorar tu inglés.", "Pero no tengo dinero.",
    "¿Dinero? ¡No tienes que pagar nada! Olvídate de las apps y los cursos caros. Con Aiva AI puedes practicar inglés totalmente gratis.", "¿En serio?",
    "¡Claro! Sin condiciones ocultas. Solo conversaciones reales en inglés con tu tutor de inteligencia artificial.", "¿Como si fuera un tutor de verdad?",
    "¡Exacto! Aiva AI te ayuda a mejorar tu gramática, tu pronunciación y a hablar inglés con más confianza.",
    "¡Perfecto! Entonces voy a descargar Aiva AI ahora mismo.", "¡Excelente decisión! ¡Vamos a practicar inglés juntos!"]

SCRIPT = M.SCRIPT.replace("loai: xe-tai-call-app", "loai: " + LOAI).replace("(bản English)", "(bản Tây Ban Nha)")

GEN_PY = '''"""Gen thể loại xe-tai-call-es (sinh bằng SAMPLE/f367a5ff-canh-sat-chan-xe-tai/cong-cu/tao_call_cabin_es.py): đòi ảnh gốc người lái đặt sẵn,
còn lại dùng nguyên speaker-tang-4-aiva-call (kiểm lời tiếng Tây Ban Nha, câu tiếng Anh kiểm bằng tiếng Anh)."""
import importlib.util
import os


def run(vdata, template, out_dir, opts, emit, cancel):
    if not os.path.exists(os.path.join(out_dir, "base_HOC.png")):
        raise RuntimeError("Thiếu ảnh gốc người lái (base_HOC.png): chạy tao_call_cabin_es.py dat <dự án> trước khi xếp hàng, "
                           "nếu không Muse tự dựng người và trang phục khác phần 1")
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "speaker-tang-4-aiva-call", "gen.py")
    s = importlib.util.spec_from_file_location("gen_xtcall_es", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m.run(vdata, template, out_dir, opts, emit, cancel)
'''

POST_PY = '''"""Hậu kỳ xe-tai-call-es (sinh bằng tao_call_cabin_es.py): chạy nguyên hậu kỳ speaker-tang-4-aiva-call (phụ đề Tây Ban Nha, Whisper small)."""
import os
import runpy

runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "speaker-tang-4-aiva-call", "post.py"), run_name="__main__")
'''


def part1(app):
    ds = {v["name"]: v for v in M.doc(os.path.join(M.DATA, "projects", M.PART1[app] + ".json"))["variants"] if v["name"].startswith("Spanish_")}
    return [next(v for n, v in ds.items() if M.ma_tx(n) == ma) for ma in THIEU]


def bien_the(app):
    bots = {r["ma"]: r for r in M.doc(os.path.join(M.SAMPLE, "_chung", "kho-nhan-vat", "danh-muc.json"))["bot"]}
    en = M.doc(os.path.join(M.OUT, "BIEN-THE-CALL-XE-TAI-005.json"))[0]["LUOT"]   # who / emo / fx từng lượt như bản English
    assert len(en) == len(LOI) == 13
    out = []
    for a in part1(app):
        ma = M.ma_tx(a["name"])
        nam = ma.startswith("NAM")
        bot = bots["BOT-AIVA-DEF-LATIN-02" if nam else "BOT-AIVA-AVA-LATIN-01"]   # đơn: LAT 01-05 nam -> DEF-LATIN-02, nữ -> AVA-LATIN-01
        assert a["name"] == f"Spanish_{ma}_{bot['ma']}", a["name"]
        cao = re.search(r"around ([\d–-]+) Hz", a["GIONG_HOC"]).group(1)
        out.append({
            "name": a["name"],
            "TEN_DAY": "the AI tutor", "NGUOI_DAY": bot["mo_ta"].rstrip(". "), "GIONG_DAY": GIONG_BOT, "NEN_DAY": "a plain pure black background",
            "TEN_HOC": "the driver",
            "NGUOI_HOC": M.ta_nguoi(a["NGUOI_HOC"]) + ", with the face, hair, skin tone, build and clothes exactly as in the start frame (a real person filmed on camera)",
            "GIONG_HOC": f"a real adult {'man' if nam else 'woman'}'s voice, around {cao} Hz, native Mexican Spanish with the English words kept in English, "
                         "a little hesitant at first, brighter and more confident later",
            "NEN_HOC": M.NEN_HOC,
            "DONG_HOC": f"{'He' if nam else 'She'} sits relaxed in the seat, both hands resting low in the lap and away from the steering wheel, with only tiny natural movements.",
            "POS_DAY": "TOP", "POS_HOC": "BOTTOM", "LUOT": [dict(l, text=t) for l, t in zip(en, LOI)], "HAU_KY": {"ngon_ngu": "es", "app": app},
            "refs": {"NGUOI_DAY": bot["ma"]}})
    return out


def kich_ban():
    M.ghi(KICH_BAN, SCRIPT)
    M.ghi(BIEN_THE, json.dumps(bien_the("005"), ensure_ascii=False, indent=2))
    M.ghi(os.path.join(TYPE_DIR, "gen.py"), GEN_PY)
    M.ghi(os.path.join(TYPE_DIR, "post.py"), POST_PY)
    shutil.copyfile(os.path.join(M.ROOT, "app", "production", "types", "speaker-tang-4-aiva-call", "config.json"), os.path.join(TYPE_DIR, "config.json"))
    print("ok: kịch bản, biến thể 005 ES, thể loại", LOAI)


# hàm gen ảnh / đặt ảnh của tao_call_cabin chạy trên dữ liệu Spanish
M.PART1 = {"005": M.PART1["005"]}
M.part1, M.bien_the, M.SCRIPT = part1, bien_the, SCRIPT

if __name__ == "__main__":
    lenh = sys.argv[1] if len(sys.argv) > 1 else ""
    if lenh == "anh":
        chi = sys.argv[sys.argv.index("--chi") + 1].split(",") if "--chi" in sys.argv else []
        M.anh(chi, "--lai" in sys.argv)
    elif lenh == "dat":
        M.dat(sys.argv[2:])
    else:
        kich_ban()
