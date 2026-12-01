"""Sinh BIEN-THE-F367A5FF-CANH-SAT-CHAN-XE-TAI.json (kịch bản A, goc) và BIEN-THE-F367A5FF-CANH-SAT-CHAN-XE-TAI-HOOK.json (kịch bản B, hook), mỗi file 1 biến thể mẫu.
    .venv\\Scripts\\python.exe SAMPLE\\f367a5ff-canh-sat-chan-xe-tai\\cong-cu\\tao_bien_the.py
Xưng hô theo giới của người NGHE: cảnh sát nữ thì tài xế gọi "ma'am" (video gốc hai nam nói "sir"). Đổi giới nhân vật phải đổi "ma'am" / "sir".
Bám sát video gốc (tài xế nam Latin ~45 tuổi mũ lưỡi trai ngược, áo henley đỏ rượu, xe tải xanh, bãi đỗ ban đêm), nhưng cảnh sát đổi thành NỮ (cặp khác giới, sổ tay 3.2).
Ảnh nhân vật lấy từ KHO: tài xế NAM-30-45-LAT-01, cảnh sát NU-30-45-AUMY-01.
Kịch bản B: hook = lượt 1-2. Đổi hook = đổi lời lượt 1-2 + HOOK_CS / HOOK_TV; lượt 3-11 không đụng.
Lượt <-> lượt trong video gốc: 1=1, 2=2, 3=3, 4=4, 5=5, 6=6, 7=7, 8=8, 9=9+10+11 (Okay / Wow ... / Your English is really good), 10=12+13, 11=14+15."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

CHUNG = {
    "TEN_CANHSAT": "the officer",
    "NGUOI_CANHSAT": ("a woman police officer in her mid forties, fair skin, light-brown hair pulled back in a low bun under no hat, a calm focused face with a firm jaw; "
                      "a dark navy police uniform shirt with a plain silver badge and the same small round gold-and-navy shoulder emblem on each sleeve with no words on it, a body camera on the chest, a black duty belt with radio"),
    "GIONG_CANHSAT": "a clear, firm American woman's voice around 190–220 Hz, businesslike, softening into surprise at the end",
    "VAI_CANHSAT": "police officer",
    "POS_CANHSAT": "RIGHT",
    "NGHE_CANHSAT": "stands still on the ground looking up at the driver with a calm attentive face, mouth closed, flashlight held low",
    "NHIN_CANHSAT": "keeps looking up at the driver in the cab window, never into the lens",
    "TEN_HOC": "the truck driver",
    "NGUOI_HOC": ("a sturdy Latino man in his mid forties, tan skin, a gray-flecked short beard and moustache, dark eyes, a faded dark-gray baseball cap worn backwards; "
                  "a maroon long-sleeved henley shirt"),
    "GIONG_HOC": ("a low, warm Latino-American man's baritone around 125–145 Hz with a light Spanish accent, relaxed and friendly, "
                  "livelier and prouder when talking about learning English; a real person, not an actor"),
    "VAI_HOC": "truck driver",
    "POS_HOC": "LEFT",
    "NGHE_HOC": "stays leaning on the window sill looking down at the officer with a friendly attentive face, mouth closed",
    "NHIN_HOC": "keeps looking down at the officer standing below the window, never into the lens",
    "XE": "a big glossy dark-blue American semi-truck cab with chrome steps and tanks, a tall side mirror on a metal arm",
    "NEN_DUONG": ("a huge empty truck-stop parking lot at night: tall lamp posts glowing warm orange, a few trailers far away standing still, a dark navy sky, "
                  "only steady warm lamp light with no police lights and no red or blue lights"),
    "SANG": "at night under warm orange lamp light, the faces lit softly by the lamps and the flashlight glow",
    "DAO_DEN": "a compact black flashlight with a warm white beam",
    "DAO_GIAY": "a plain light-colored driver's license card and a folded paper, no printing or letters on them",
    "DAO_DT": "a modern smartphone whose screen glows soft blue with only a plain white robot face, no text or letters on the screen",
}

REFS = {"NGUOI_HOC": "NAM-30-45-LAT-01", "NGUOI_CANHSAT": "NU-30-45-AUMY-01"}

SAU = [  # lượt 3..11 (tình huống, giữ nguyên ở cả A và B)
    ("canhsat", "When was your last inspection?", "calm, decisive"),
    ("hoc", "Two weeks ago, ma'am.", "calm, factual"),
    ("canhsat", "Where's your company located?", "calm, decisive"),
    ("hoc", "Dallas, Texas.", "calm, relaxed"),
    ("canhsat", "Give me your license and registration.", "decisive, helpful"),
    ("hoc", "Here they are, ma'am.", "helpful, calm"),
    ("canhsat", "Okay. Wow, you're not from the United States. Your English is really good.", "impressed, surprised"),
    ("hoc", "Thank you. Honestly, I just practiced 10 minutes a day with Talka AI.", "proud, warm"),
    ("hoc", "Real conversations exactly like this one. Here, let me show you.", "enthusiastic, proud"),
]


def luot(cs, tv):
    out = [{"who": "canhsat", "text": cs, "emo": "decisive, confident", "fx": "none"},
           {"who": "hoc", "text": tv, "emo": "calm, confident", "fx": "none"}]
    out += [{"who": w, "text": t, "emo": e, "fx": "none"} for w, t, e in SAU]
    return out


def main():
    a = {"name": "bien-the-01-goc", **CHUNG, "refs": REFS,
         "LUOT": luot("Are you loaded or empty?", "I'm loaded, ma'am.")}
    b = {"name": "bien-the-01-hook-moi", **CHUNG, "refs": REFS,
         "HOOK_CS": "the officer lowers the flashlight beam toward the ground and asks with a relaxed, friendly half-smile",
         "HOOK_TV": "the driver shrugs lightly and answers with an easy friendly grin",
         "LUOT": luot("Evening, sir. What are you hauling?", "Just fresh oranges, ma'am.")}
    for fn, v in (("BIEN-THE-F367A5FF-CANH-SAT-CHAN-XE-TAI.json", a), ("BIEN-THE-F367A5FF-CANH-SAT-CHAN-XE-TAI-HOOK.json", b)):
        p = os.path.join(HERE, "..", fn)
        json.dump([v], open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
        print("Đã ghi", os.path.normpath(p), f"({len(v['LUOT'])} lượt)")


if __name__ == "__main__":
    main()
