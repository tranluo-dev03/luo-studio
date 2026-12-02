"""Sinh BIEN-THE-BBQ-PHONG-VAN.json. Biến thể đầu bám video gốc.
Nhân vật lấy từ KHO (MA bên dưới, người dùng chọn 30/11/2026): mô tả ngoại hình = phần trước dấu ';' của mô tả kho + trang phục theo vai.
Màn hình điện thoại cảnh CHI giơ app: kỹ năng chung SAMPLE/_chung/man_hinh_dt.py (app 003 Talka AI)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNG_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "_chung"))
sys.path[:0] = [CHUNG_DIR, os.path.join(CHUNG_DIR, "kho-nhan-vat")]
import kho_chung as KC  # noqa: E402
import man_hinh_dt as DT  # noqa: E402

OUT = os.path.join(HERE, "..", "BIEN-THE-BBQ-PHONG-VAN.json")
APP = "003"
MA = {"HOC": "NU-20-30-LAT-06", "CHONG": "NAM-20-30-LAT-08", "BAN": "NAM-20-30-LAT-02",
      "JEFA": "NU-30-45-AUMY-02", "CHI": "NU-30-45-LAT-08", "DAY": "BOT-TALKA-DEF-LATIN-02",
      "GD": "NAM-30-45-AUMY-08"}   # GD = giám đốc phần 3 (Claude chọn, người dùng chưa chỉ định)
KHO = {r["ma"]: r for r in KC.tat_ca()}
GIU_CA_NGUOI = {"DAY"}   # robot giữ trang phục trong ảnh; người thật chỉ gửi ảnh MẶT (cong-cu/cat_mat.py)


def anh(k):
    return MA[k] if k in GIU_CA_NGUOI else f"SAMPLE/bbq-phong-van-gia-su-ai/anh/mat/{MA[k]}.jpg"


def ngoai(k, trang_phuc=""):
    """Ngoại hình theo ảnh kho; trang phục của vai (bỏ trang phục trong ảnh). Không truyền trang phục -> giữ nguyên mô tả kho (robot)."""
    mo_ta = KHO[MA[k]]["mo_ta"]
    if not trang_phuc:
        return mo_ta
    than = mo_ta.split(";")[0].strip()
    return than if trang_phuc == "-" else f"{than}, {trang_phuc}"
STILL = "keeps the mouth closed and looks where the clip's EYE LINE says, small natural blinks, hands where the clip puts them"
GAZE = "keeps the eyes where the clip's EYE LINE says while speaking, never into the lens"
M = "[KHONG LOI]"


def char(k, ten, nguoi, giong, vai, pos):
    return {f"TEN_{k}": ten, f"NGUOI_{k}": nguoi, f"GIONG_{k}": giong, f"VAI_{k}": vai, f"POS_{k}": pos, f"NGHE_{k}": STILL, f"NHIN_{k}": GAZE}


def L(who, text, emo, phan=1, **kw):
    return dict({"who": who.lower(), "text": text, "emo": emo, "fx": "none", "phan": phan}, **kw)


def K(phan=1):
    return L("HOC", M, "", phan)


def AI(text, emo, **kw):
    kw.setdefault("c", "yellow")
    return L("DAY", text, emo, 2, **kw)


def ME(text, emo, **kw):
    return L("HOC", text, emo, 2, **kw)


v = {"name": "bbq-goc-lucia"}
v.update(char("HOC", "the young mother", ngoai("HOC", "-"),
              "a soft young Mexican woman's voice around 200-220 Hz, gentle and a little unsure", "young mother", "LEFT"))
v["NHIN_HOC@2"] = "looks into the lens, as if talking to the AI tutor on the call"
v.update(char("CHONG", "the husband", ngoai("CHONG", "a plain grey t-shirt, beige shorts outdoors and dark jeans indoors"),
              "a mid-low young Mexican man's voice around 130-145 Hz, casual and dismissive", "husband", "CENTER"))
v.update(char("BAN", "the friend", ngoai("BAN", "a light grey polo shirt, blue denim shorts, a black wristwatch"),
              "a relaxed man's voice", "husband's friend", "RIGHT"))
v.update(char("JEFA", "the interviewer", ngoai("JEFA", "a black blazer over a pale pink blouse"),
              "a warm, clear, professional woman's voice around 190 Hz", "interviewer", "RIGHT"))
v.update(char("GD", "the director", ngoai("GD", "a charcoal grey suit over a white shirt and a dark blue tie"),
              "a calm, deep, professional man's voice around 115-125 Hz", "company director", "RIGHT"))
v.update(char("CHI", "the older woman", ngoai("CHI", "a dark purple zip jacket over a grey t-shirt"),
              "a lower, mature, direct Mexican woman's voice around 180 Hz, slightly husky", "older relative", "RIGHT"))
v.update({
    "TEN_DAY": "the AI tutor",
    "NGUOI_DAY": ngoai("DAY"),
    "GIONG_DAY": "a bright, clear, friendly female AI voice, a bit higher and crisper than the young mother",
    "VAI_DAY": "AI tutor", "NHIN_DAY": "looks straight into the lens",
    "NEN_DAY": "a black backdrop with soft concentric white rings of light",
    "NEN_HOC": "a bright home kitchen with white tiles, wooden cabinets and curtains, softly out of focus",
    "DO_NHA": "a soft pink long-sleeved sweater and black leggings",
    "DO_PHONG_VAN": "a navy blue suit jacket over a pale pink blouse and navy trousers",
    "DO_BEP": "a pink hoodie and black leggings",
    "DAO_BE": "a baby a few months old with short dark hair in a light-blue striped romper",
    "DAO_DIA": "a white plate with grilled meat and small sauce cups",
    "DAO_BEP_NUONG": "a round black charcoal grill with burger patties",
    "DAO_XEDAY": "a grey baby stroller",
    "NEN_SAN": "a back garden with green grass, a palm tree and a beige block wall",
    "NEN_BEP": "a modern white kitchen beside a glass sliding door to the garden",
    "NEN_CHO": "a bright office waiting area with tall windows and a row of grey chairs",
    "NEN_PV": "a small plain interview room with beige walls and a wooden floor",
    "NEN_BEP_TOI": "a home kitchen with light wooden cabinets, a granite counter, a steel sink and an open doorway",
    "NEN_BAN_AN": "a cosy dining kitchen with a round stone table, a white fridge and sheer curtains",
    # Phần cuối (cảnh 54-57) ở trong nhà, cả 30 video: bối cảnh mở đầu số lẻ -> phòng khách, số chẵn -> bếp (đề cương 01/12)
    "NEN_CUOI": "a cosy living room with a beige sofa, two wooden chairs, a small low table and an open doorway",
    "UNG_VIEN": "four young Mexican job candidates in business clothes: a man in a navy suit and three women in grey, light-blue and black outfits",
    "nguoi_theo_canh": True,
})

token_dt, ref_dt = DT.bien_the(APP)   # LOGO_DT, DAO_DIENTHOAI, PHAT_AM + ảnh màn hình chuẩn
v.update(token_dt)

v["LUOT"] = [
    K(),
    L("CHONG", "Veintitrés años. Dejó la escuela para tener un bebé.", "skeptical"),
    L("CHONG", "No habla inglés... no gana ni un centavo.", "skeptical, amused"),
    L("CHONG", "De verdad me arrepiento tanto de haberme casado con ella.", "decisive"),
    K(), K(), K(), K(), K(),
    L("JEFA", "No te preocupes. Tu currículum es excelente.", "warm, reassuring"),
    L("JEFA", "Eres justo la persona que estamos buscando. Tener un bebé no cambia eso.", "encouraging"),
    L("JEFA", "One more thing. Tell me in English, what's your greatest strength?", "friendly, interested",
      dich="Una cosa más. Dime en inglés: ¿cuál es tu mayor fortaleza?"),
    L("HOC", "My fortaleza... ay, soy buena para...", "hesitant, embarrassed"),
    L("JEFA", "Tranquila. Tienes tres semanas para prepararte.", "reassuring"),
    L("JEFA", "En la próxima entrevista, nuestro director general te va a hacer esa pregunta en inglés.", "calm, helpful"),
    K(), K(),
    L("CHONG", "No te contrataron, ¿verdad? Te lo dije.", "skeptical, amused"),
    L("HOC", "Tengo otra entrevista en tres semanas.", "hesitant"),
    L("CHONG", "¿Y en tres semanas sí vas a hablar inglés?", "skeptical"),
    L("CHONG", "Por favor, mejor dedícate a lavar bien los platos.", "decisive"),
    K(),
    L("CHI", "¿Y ese papel del refri?", "curious"),
    L("HOC", "Me querían, pero necesitan inglés. Tres semanas.", "worried"),
    L("CHI", "¿Y ya te rendiste?", "doubtful"),
    L("CHI", "Mira, usa Talka AI.", "persuasive"),
    L("HOC", "¿Talka AI?", "confused"),
    L("CHI", "Sí. Practicas inglés con conversaciones reales.", "persuasive, upbeat"),
    L("HOC", "¿En serio?", "surprised, hopeful"),
    L("CHI", "Sí. Llévalo ese día.", "encouraging"),
    AI("¿Hablas inglés?", "friendly"),
    ME("Más o menos.", "unsure"),
    AI("¿De dónde eres? Where are you from?", "friendly"),
    ME("I am Mexico.", "hopeful", fx="wrong", icon="x", c="red", to="I am Mexico"),
    AI("Casi. Mejor di: I am from Mexico.", "encouraging", fx="right", icon="check", to="I am from Mexico"),
    ME("Siempre me confundo con eso.", "embarrassed"),
    AI("Para eso estoy yo, para ayudarte a hablar bien.", "warm"),
    ME("Pero no tengo dinero.", "worried", icon="dollar"),
    AI("¿Qué? No te preocupes. Con Talka AI no necesitas gastar mucho dinero para aprender inglés.", "warm, reassuring"),
    AI("No es como las otras apps o cursos caros.", "confident"),
    ME("¿Es en serio?", "surprised"),
    AI("Claro, nada de trampas. Solo práctica real de conversación en inglés.", "reassuring"),
    AI("Con tu tutor de inteligencia artificial.", "friendly"),
    ME("¿Como un tutor real?", "curious"),
    AI("Sí. Corrijo tu gramática, pronunciación y te ayudo a hablar con confianza.", "confident"),
    ME("Ok, entonces voy a descargar Talka AI ahorita mismo.", "excited"),
    AI("Muy buena decisión. Vamos a hablar inglés juntos.", "delighted"),
    # PHẦN 3: kết quả
    K(3),
    L("GD", "So, tell me. What's your greatest strength?", "friendly, interested", 3, dich="Cuéntame, ¿cuál es tu mayor fortaleza?"),
    L("HOC", "My greatest strength is that I never give up.", "hopeful, enthusiastic", 3, dich="Mi mayor fortaleza es que nunca me rindo."),
    L("HOC", "And I learn fast, even with a baby.", "enthusiastic, hopeful", 3, dich="Y aprendo rápido, incluso con un bebé."),
    L("GD", "Excellent. Welcome to the team.", "warm, relieved", 3, dich="Excelente. Bienvenida al equipo."),
    L("HOC", "Thank you so much.", "relieved", 3, dich="Muchas gracias."),
    L("BAN", "Oye, ¿no decías que ella no hablaba inglés?", "surprised", 3),
    L("HOC", "Yes, Monday at nine. See you there.", "confident", 3, dich="Sí, el lunes a las nueve. Nos vemos allí."),
    L("CHONG", "Me equivoqué contigo.", "embarrassed", 3),
    L("HOC", "Yo empecé a practicar con Talka AI. ¿Y tú?", "warm", 3),
]
v["refs"] = {**{f"NGUOI_{k}": anh(k) for k in MA}, **ref_dt}
json.dump([v], open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Đã ghi", os.path.normpath(OUT), len(v["LUOT"]), "lượt")
