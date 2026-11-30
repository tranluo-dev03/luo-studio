"""Sinh BIEN-THE-BBQ-PHONG-VAN.json. Biến thể đầu bám video gốc.
Thêm ảnh tham chiếu vào REFS (CHỈ ảnh AI do người dùng cung cấp, không cắt từ video mẫu) rồi chạy lại."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "BIEN-THE-BBQ-PHONG-VAN.json")
REFS = {}   # ví dụ {"NGUOI_HOC": ["<link hoặc đường dẫn>"]}
STILL = "keeps the mouth closed and looks where the clip's EYE LINE says, small natural blinks, hands where the clip puts them"
GAZE = "keeps the eyes where the clip's EYE LINE says while speaking, never into the lens"
M = "[KHONG LOI]"


def char(k, ten, nguoi, giong, vai, pos):
    return {f"TEN_{k}": ten, f"NGUOI_{k}": nguoi, f"GIONG_{k}": giong, f"VAI_{k}": vai, f"POS_{k}": pos, f"NGHE_{k}": STILL, f"NHIN_{k}": GAZE}


def L(who, text, emo, phan=1, **kw):
    return dict({"who": who.lower(), "text": text, "emo": emo, "fx": "none", "phan": phan}, **kw)


def K():
    return L("HOC", M, "")


def AI(text, emo, **kw):
    kw.setdefault("c", "yellow")
    return L("DAY", text, emo, 2, **kw)


def ME(text, emo, **kw):
    return L("HOC", text, emo, 2, **kw)


v = {"name": "bbq-goc-lucia"}
v.update(char("HOC", "the young mother", "a Mexican woman of 23, slim, a soft oval face, warm brown eyes, very long straight black hair, light natural makeup",
              "a soft young Mexican woman's voice around 200-220 Hz, gentle and a little unsure", "young mother", "LEFT"))
v["NHIN_HOC@2"] = "looks into the lens, as if talking to the AI tutor on the call"
v.update(char("CHONG", "the husband", "a Mexican man in his late twenties, athletic, short neat dark hair, light stubble, a plain grey t-shirt, beige shorts outdoors and dark jeans indoors",
              "a mid-low young Mexican man's voice around 130-145 Hz, casual and dismissive", "husband", "CENTER"))
v.update(char("BAN", "the friend", "a Mexican man of about thirty, side-parted dark hair, a light grey polo shirt, blue denim shorts, a black wristwatch",
              "a relaxed man's voice", "husband's friend", "RIGHT"))
v.update(char("JEFA", "the interviewer", "a Mexican woman in her forties, shoulder-length dark brown hair, dark-framed glasses, a black blazer over a pale pink blouse",
              "a warm, clear, professional woman's voice around 190 Hz", "interviewer", "RIGHT"))
v.update(char("CHI", "the older woman", "a Mexican woman in her fifties, thick wavy black hair, a dark purple zip jacket over a grey t-shirt",
              "a lower, mature, direct Mexican woman's voice around 180 Hz, slightly husky", "older relative", "RIGHT"))
v.update({
    "TEN_DAY": "the AI tutor",
    "NGUOI_DAY": "a glossy white female humanoid robot with a smooth bald head, bright blue eyes, light-blue ear modules and black mechanical neck parts",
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
    "DAO_DIEN_THOAI": "a smartphone whose screen shows only a white robot portrait on blue, no text",
    "NEN_SAN": "a back garden with green grass, a palm tree and a beige block wall",
    "NEN_BEP": "a modern white kitchen beside a glass sliding door to the garden",
    "NEN_CHO": "a bright office waiting area with tall windows and a row of grey chairs",
    "NEN_PV": "a small plain interview room with beige walls and a wooden floor",
    "NEN_BEP_TOI": "a home kitchen with light wooden cabinets, a granite counter, a steel sink and an open doorway",
    "NEN_BAN_AN": "a cosy dining kitchen with a round stone table, a white fridge and sheer curtains",
    "UNG_VIEN": "four young Mexican job candidates in business clothes: a man in a navy suit and three women in grey, light-blue and black outfits",
    "nguoi_theo_canh": True,
})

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
    L("JEFA", "Tranquila. Tienes una semana para prepararte.", "reassuring"),
    L("JEFA", "En la próxima entrevista, nuestro director general te va a hacer esa pregunta en inglés.", "calm, helpful"),
    K(), K(),
    L("CHONG", "No te contrataron, ¿verdad? Te lo dije.", "skeptical, amused"),
    L("HOC", "Tengo otra entrevista en una semana.", "hesitant"),
    L("CHONG", "¿Y en una semana sí vas a hablar inglés?", "skeptical"),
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
    AI("¿Qué? No necesitas dinero. Con Talka AI puedes practicar inglés gratis.", "upbeat"),
    AI("No es como las otras apps o cursos caros.", "confident"),
    ME("¿Es en serio?", "surprised"),
    AI("Claro, nada de trampas. Solo práctica real de conversación en inglés.", "reassuring"),
    AI("Con tu tutor de inteligencia artificial.", "friendly"),
    ME("¿Como un tutor real?", "curious"),
    AI("Sí. Corrijo tu gramática, pronunciación y te ayudo a hablar con confianza.", "confident"),
    ME("Ok, entonces voy a descargar Talka AI ahorita mismo.", "excited"),
    AI("Muy buena decisión. Vamos a hablar inglés juntos.", "delighted"),
]
v["refs"] = REFS
json.dump([v], open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Đã ghi", os.path.normpath(OUT), len(v["LUOT"]), "lượt")
