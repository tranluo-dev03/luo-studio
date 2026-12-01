"""Bản "bối cảnh mới" của 30 video cảnh sát chặn xe tải theo app (003 Talka AI / 005 Aiva AI) - người dùng duyệt bảng pick ngày 01/12/2026.
Giữ nguyên thoại, nhân vật, 11 cảnh, màn hình app ở cảnh cuối; mỗi video thay tối đa 3 mục trong danh sách STT người dùng gửi.
    .venv\\Scripts\\python.exe SAMPLE\\f367a5ff-canh-sat-chan-xe-tai\\cong-cu\\tao_boi_canh.py anh [--lai ten,...]   # ảnh ông già Noel + 2 ảnh nữ đồ Noel
    ... tao_boi_canh.py                                                                                              # kịch bản + biến thể + thể loại
Ra: ../bien-the-boi-canh/{KICH-BAN-XE-TAI-BOI-CANH.txt, BIEN-THE-BOI-CANH-003.json, -005.json, anh/},
app/production/types/f367a5ff-canh-sat-chan-xe-tai-boicanh/. Biến thể gốc lấy TỪ dự án Studio đang có (không sửa dự án cũ)."""
import argparse
import json
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DU_AN = os.path.normpath(os.path.join(HERE, ".."))
SAMPLE = os.path.dirname(DU_AN)
ROOT = os.path.dirname(SAMPLE)
DATA = os.path.join(ROOT, "userdata", "studio")
OUT = os.path.join(DU_AN, "bien-the-boi-canh")
ANH = os.path.join(OUT, "anh")
LOAI_CU = "f367a5ff-canh-sat-chan-xe-tai-app"
LOAI = "f367a5ff-canh-sat-chan-xe-tai-boicanh"
GOC = {"003": "Canh-sat-chan-xe-tai-003-Talka-AI-76ae", "005": "Canh-sat-chan-xe-tai-005-Aiva-AI-e5ee"}
sys.path[:0] = [HERE]
import tao_app as A  # noqa: E402
from tao_app import thay  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------- bảng pick đã duyệt: số thứ tự trong dự án -> (STT, ánh sáng)
BANG = {
    1: ((2, 5), "chieu"), 2: ((19, 9), "ngay"), 3: ((10, 12), "dem"), 4: ((26, 30), "dem"), 5: ((9, 12, 22), "ngay"),
    6: ((27, 30), "ngay"), 7: ((4, 28), "ngay"), 8: ((33, 5), "dem"), 9: ((29, 15), "ngay"), 10: ((16, 28), "ngay"),
    11: ((1,), "dem"), 12: ((3, 8), "dem"), 13: ((19, 10, 12), "dem"), 14: ((11, 12, 18), "dem"), 15: ((13, 5), "ngay"),
    16: ((30, 2, 12), "chieu"), 17: ((26, 29), "ngay"), 18: ((5, 22), "ngay"), 19: ((1, 21), "dem"), 20: ((8, 12), "ngay"),
    21: ((19, 13, 2), "chieu"), 22: ((28, 2, 12), "chieu"), 23: ((26, 3), "dem"), 24: ((3, 30), "dem"), 25: ((27, 11), "ngay"),
    26: ((4, 10), "dem"), 27: ((33, 3), "dem"), 28: ((9, 2, 35), "chieu"), 29: ((16, 9), "ngay"), 30: ((29, 12, 18), "ngay"),
}
MAU = {3: "bright yellow", 5: "bright red", 13: "bright green", 14: "clean white", 16: "metallic silver", 20: "bright orange",
       22: "bright green", 30: "bright red"}
ONG_GIA, NU_NOEL = 11, 19

# ---------------------------------------------------------------- bối cảnh
NOI = {  # STT -> (cụm nơi chốn cho STYLE LOCK, tả nền)
    0: ("a large truck-stop parking lot", "a huge empty truck-stop parking lot: tall lamp posts and a few trailers far away standing still"),
    5: ("a roadside inspection area beside an American interstate highway",
        "the shoulder of an American interstate highway at a roadside inspection area: orange traffic cones, a metal guardrail, wide highway lanes with a few small distant vehicles, flat green countryside"),
    8: ("an American truck weigh station",
        "an American truck weigh station: an inspection lane with painted lines, a long flat truck scale, a small inspection booth, orange cones, and far in the background one plain road sign reading WEIGH STATION"),
    9: ("the roadside of a highway across the Texas desert",
        "a straight highway across the Texas desert: dry cracked earth, sparse scrub and cacti, red rocky mesas far away"),
    10: ("an industrial park",
         "an industrial park: factory buildings, a tall metal fence, large pipes and storage tanks, a few parked freight trucks standing still"),
    11: ("a shipping container yard at a port",
         "a shipping container yard: tall stacks of red, blue, green and orange containers with plain unmarked sides, a gantry crane far away"),
    28: ("a highway pull-off in the Rocky Mountains",
         "a highway pull-off in the Rocky Mountains: majestic snow-capped peaks and dense pine forest behind a guardrail"),
    29: ("an inspection area beside a long sea bridge",
         "an inspection area at the shore beside a long sea bridge: a calm blue sea and the long bridge stretching into the distance"),
    30: ("a kerbside in the centre of an American city",
         "a wide street in the centre of an American city: tall skyscrapers, a few yellow taxis and light traffic far away, shop fronts without readable signs"),
}
NOEL_NOI = ("a snowy truck-stop lot decorated for Christmas",
            "a truck-stop lot dressed for Christmas: thick snow on the ground, tall decorated Christmas trees, strings of warm golden lights on the lamp posts, a few trailers far away")

DEN_BAT = "a compact black flashlight with a warm white beam"
DEN_TAT = "a compact black flashlight, switched off"
THAN_TRON = "smooth bare body panels with no badge, nameplate or writing"
CUA_TRON = "The truck doors and panels are smooth bare paint with no badge or nameplate."
THAN_VE = "the paintwork carries only the decoration described, as pictures, shapes and lights, with no letters, numbers, badge or nameplate"
CUA_VE = "The truck carries only the decoration described, with no letters, numbers, badge or nameplate."
KHONG_CHU = "There is no other writing anywhere in the picture."
CHU_TRAM = "The one exception is the single road sign far in the background reading WEIGH STATION, spelled exactly like that; there is no other writing anywhere in the picture."
GUONG = "a tall side mirror on a metal arm"

# ---------------------------------------------------------------- góc máy
MAY_GOC = "One fixed camera at chest height beside the truck"
CAM_1 = "CAMERA ANGLE: a fixed camera at chest height on the lot beside the truck, a little behind and to the right of the officer, looking along the side of the truck."
XE_1 = ("fills the left 60% of the frame, seen from its front-left corner at a slightly low angle: the windshield edge at the top-left, the open driver's window "
        "in the upper-left third and a big side mirror on a metal arm just right of that window.")
CS_1 = "seen from slightly behind the left side, body from the knees up, head at about 40% of the frame height, the face in left profile turned up toward the driver's window"
GOC_MAY = {
    0: (MAY_GOC, CAM_1, XE_1.replace("seen from its front-left corner at a slightly low angle",
                                     "its long left SIDE facing the camera at a shallow angle (only a narrow slice of the front visible), seen from a slightly low angle"), CS_1),
    18: ("One fixed camera at chest height standing diagonally in front of the truck",
         "CAMERA ANGLE: a fixed camera at chest height standing diagonally in front of the truck's front-left corner and looking back toward the driver's door, a three-quarter front view.",
         "fills the left two thirds of the frame: the big front grille and one headlight in the lower left, the windshield at the top-left, the open driver's window in the "
         "upper middle-left with a big side mirror on a metal arm beside it, the side of the truck running back into the distance.",
         "seen from the front side in three-quarter view, body from the knees up, head at about 40% of the frame height, the face turned up toward the driver's window with the lips clearly visible"),
    35: ("One fixed camera at the officer's shoulder height just behind the officer, tilted slightly up toward the driver",
         "CAMERA ANGLE: a fixed over-the-shoulder shot from just behind the officer's shoulder, tilted slightly up toward the driver's window.",
         "fills most of the frame, seen from below at a low angle: the windshield at the top, the open driver's window in the upper-left third with a big side mirror on a metal arm beside it.",
         "large in the lower right foreground, seen from behind at a three-quarter angle, head and upper body, the head at about 52% of the frame height, "
         "the cheek, jaw and lips clearly visible in profile, turned up toward the driver's window"),
}

# ---------------------------------------------------------------- trang phục
DP_DONG = ("a dark navy police winter jacket with a plain silver badge and the same small round gold-and-navy shoulder emblem on each sleeve with no words on it, "
           "a warm navy knit watch cap, a body camera on the chest, a black duty belt with radio, dark navy uniform trousers, black boots")
DP_MUA = ("American police rain gear: a glossy high-visibility lime-yellow police rain jacket with silver reflective bands and no words or letters on it, beaded with raindrops, "
          "worn over the dark navy uniform shirt, a plain silver badge on the chest, a dark navy police cap under a clear rain cover, a black duty belt with radio, "
          "dark navy uniform trousers, black boots")
AO_DONG = ", all of it now worn under a thick zipped dark-green winter parka with a fur-trimmed hood hanging down, and a warm knit scarf"
SANTA = ("Santa Claus himself: a jolly, stout old man around seventy with rosy cheeks, kind blue eyes, small round gold spectacles and a long thick snow-white beard "
         "and moustache; the classic red velvet Santa suit with white fur trim, a wide black belt with a gold buckle, and a red Santa hat with a white pom-pom")
GIONG_SANTA = "a deep, warm, jolly old man's voice around 95–115 Hz, hearty and friendly, clear and brisk; a real person, not an actor"
TOC_NOEL = "long golden-blonde hair worn loose in big glossy beauty-pageant waves flowing over the shoulders"
VAY_NOEL = ("an elegant floor-length strapless Christmas evening gown in deep-red velvet, a sleeveless design, with a neat white faux-fur trim along the neckline, "
            "a wide black belt with a gold buckle, a red Santa hat with a white pom-pom, small sparkling earrings, soft glamorous make-up with red lips; "
            "beautiful, graceful and festive, in a tasteful holiday fashion-catalogue style")


def xe(so, stt):
    mau = MAU.get(so)
    s = set(stt)
    if 12 in s:
        assert mau, so
    m = mau or "dark-blue"
    co = " painted with an American flag design: red and white stripes along the body and a blue panel with white stars on the door," if 13 in s else ""
    if so == ONG_GIA:
        t = ("a very big American semi-truck decked out as Santa's reindeer sleigh: glossy deep-red paint with gold scrollwork, two large golden reindeer figures mounted at the front bumper, "
             "antlers on the cab roof, a curved sleigh runner along the side steps, strings of warm white fairy lights and a huge sack of wrapped presents behind the cab, " + GUONG)
    elif so == NU_NOEL:
        t = ("a big glossy white-and-red American semi-truck decorated all over for Christmas: strings of warm coloured fairy lights across the grille and cab roof, a large green wreath "
             "with a red bow on the grille, red ribbon bows, painted snowflakes, small reindeer decorations, golden bells and a cheerful red Santa hat ornament on the roof, " + GUONG)
    elif 19 in s:
        t = (f"a monster-truck version of a big glossy {'' if co else m + ' '}American semi-truck cab,{co} with an aggressive massive front end, enormous oversized off-road tyres almost as tall as "
             f"the officer's chest and a lifted chassis, {GUONG}; the truck towers over the officer, while the open driver's window sill stays just within reach of the officer's raised hand")
    elif 26 in s:
        t = ("a futuristic electric American semi-truck cab: a smooth minimalist white-silver aerodynamic body, a huge wraparound windshield, thin steadily glowing LED edge lines, "
             "covered wheels and a slim camera-mirror on an arm beside the open driver's window")
    elif 27 in s:
        t = ("a big American semi-truck cab covered all over in colourful street-art graffiti: bold abstract shapes, cartoon characters and splashes in strongly contrasting colours "
             "without any readable letters, " + GUONG)
    elif 33 in s:
        t = ("a big glossy black American semi-truck cab decorated with many strips of white and amber LED lights along the body, the cab roof and the front grille, "
             "all glowing steadily without blinking, chrome steps, " + GUONG)
    elif 16 in s:
        t = (f"a big glossy {m} American semi-truck cab airbrushed with a large soaring bald eagle, orange-red flames and sporty racing stripes, chrome steps and tanks, {GUONG}")
    elif 15 in s:
        t = (f"a modern premium metallic {m} American semi-truck cab with a rounded aerodynamic nose, slim LED headlights, a large high-roof sleeper cabin and sleek side fairings, {GUONG}")
    elif co:
        t = f"a big glossy American semi-truck cab{co} with chrome steps and tanks, {GUONG}"
    else:
        t = f"a big glossy {m} American semi-truck cab with chrome steps and tanks, {GUONG}"
    if 22 in s:
        t += ", caked in road dust and dried mud after a very long journey, the wheels mud-splashed"
    if 3 in s:
        t += ", beaded with raindrops and glossy with water"
    if 4 in s:
        t += ", with a light layer of snow on the cab roof and hood"
    return t


def bien_doi(so, v):
    """Biến thể mới từ biến thể gốc v (số thứ tự so trong dự án)."""
    stt, sang = BANG[so]
    s = set(stt)
    noel, mua, tuyet = 1 in s, 3 in s, 4 in s
    assert len(stt) <= 3 and (2 in s) == (sang == "chieu"), so
    noi_stt = next((x for x in stt if x in NOI), 0)
    noi, nen = NOEL_NOI if noel else NOI[noi_stt]
    v = dict(v)
    if tuyet:
        nen += ", thick fresh snow covering the ground"
    if mua:
        nen += ", the ground wet with puddles reflecting the lights"
    if sang == "chieu":
        troi = "under a glowing orange-red sunset sky"
        anh_sang = "at sunset, low golden-orange evening light on the faces and reflecting on the truck body and windows"
    elif sang == "ngay":
        troi = "under a bright pale winter sky" if tuyet else "under a clear blue sky"
        anh_sang = ("on a bright winter day, soft even light on the faces" if tuyet else
                    "under a strong midday sun, bright light with crisp shadows, the faces clearly lit" if 9 in s else
                    "in bright clear daylight, soft natural sunlight on the faces")
    else:
        troi = "under a dark rainy night sky, the lamps glowing warm" if mua else "under a dark navy night sky, the lamps glowing warm orange"
        anh_sang = ("on a snowy Christmas night lit by warm golden fairy lights and lamps, the faces lit warmly and softly" if noel else
                    "on a rainy night under warm lamp light, wet surfaces reflecting the lights, the faces lit softly by the lamps and the flashlight glow" if mua else
                    "on a snowy winter night under warm lamp light, the faces lit softly by the lamps and the flashlight glow" if tuyet else
                    "at night under warm orange lamp light, the faces lit softly by the lamps and the flashlight glow")
    v["NOI"] = noi
    v["NEN_DUONG"] = f"{nen}, {troi}, with no police lights and no red or blue flashing lights"
    v["SANG"] = anh_sang
    v["DAO_DEN"] = DEN_BAT if sang == "dem" else DEN_TAT
    v["XE"] = xe(so, stt)
    ve = bool(s & {1, 13, 16, 21, 27})
    v["THAN_XE"], v["CUA_XE"] = (THAN_VE, CUA_VE) if ve else (THAN_TRON, CUA_TRON)
    xe_chay = bool(s & {5, 30})
    if noel:
        v["NEN_DONG"] = "The fairy lights glow steadily with only a very gentle twinkle; nothing else moves in the background and the sky does not change."
    elif mua:
        v["NEN_DONG"] = ("Light rain falls steadily and evenly in every clip" + (" and a few small vehicles move slowly far in the background" if xe_chay else "")
                         + "; everything else stands still and the scenery and the sky do not change.")
    elif xe_chay:
        v["NEN_DONG"] = "A few small vehicles move slowly far in the background; everything near the two people stands still and the scenery and the sky do not change."
    else:
        v["NEN_DONG"] = "Nothing moves in the background: the far scenery stands still, the lamps and the sky do not move."
    v["CAM_NEN"] = "vehicles driving close to the two people, moving clouds" if xe_chay else "passing cars, moving clouds"
    v["CHU_THEM"] = CHU_TRAM if 8 in s else KHONG_CHU
    cam = next((x for x in stt if x in (18, 35)), 0)
    v["MAY"], v["GOC_1"], v["GOC_XE"], v["GOC_CS"] = GOC_MAY[cam]
    if mua or tuyet or noel:
        v["NGUOI_CANHSAT"] = thay(v["NGUOI_CANHSAT"], A.DONG_PHUC, DP_MUA if mua else DP_DONG)
    if tuyet:
        v["NGUOI_HOC"] += AO_DONG
    return v


def doc(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def ref_codes(refs):
    """Ảnh đính kèm của dự án Studio -> mã kho / đường dẫn để nhập dự án mới."""
    out = {}
    for k, items in refs.items():
        out[k] = [it.get("kho") or it["url"] for it in items]
    return out


def goc(app):
    return doc(os.path.join(DATA, "projects", GOC[app] + ".json"))["variants"]


def rel(path):
    return os.path.relpath(path, ROOT).replace("\\", "/")


def anh_noel(app):
    return os.path.join(ANH, f"nu-noel-{app}.png")


ANH_SANTA = os.path.join(ANH, "ong-gia-noel.png")


# Cảnh sát: TẤT CẢ là người Âu Mỹ da trắng (người dùng, 01/12). Chỉ các ảnh kho AUMY 06-10 đã xem là da trắng rõ ràng (không dùng người đang là tài xế),
# nên cảnh sát lặp lại giữa các video. Người cảnh sát cũ đã thuộc nhóm này thì giữ nguyên.
CS_TRANG = {"NAM": ["NAM-20-30-AUMY-06", "NAM-20-30-AUMY-07", "NAM-20-30-AUMY-08", "NAM-20-30-AUMY-10", "NAM-30-45-AUMY-09"],
            "NU": ["NU-20-30-AUMY-06", "NU-20-30-AUMY-08", "NU-20-30-AUMY-10", "NU-30-45-AUMY-06", "NU-30-45-AUMY-08", "NU-30-45-AUMY-10"]}


def canh_sat():
    """{(app, số thứ tự): mã cảnh sát}: giữ người cũ nếu đã đúng nhóm, còn lại chia đều (người ít được dùng nhất)."""
    chon, dem, cho = {}, {m: 0 for ds in CS_TRANG.values() for m in ds}, []
    for app in GOC:
        for so, v in enumerate(goc(app), 1):
            cu = v["refs"]["NGUOI_CANHSAT"][0]["kho"]
            if cu in dem:
                chon[app, so] = cu
                dem[cu] += 1
            else:
                cho.append((app, so, cu.split("-")[0]))
    for app, so, gioi in cho:
        m = min(CS_TRANG[gioi], key=lambda x: dem[x])
        chon[app, so] = m
        dem[m] += 1
    return chon


def ta_canh_sat(ma):
    kho = {r["ma"]: r for r in doc(os.path.join(SAMPLE, "_chung", "kho-nhan-vat", "danh-muc.json"))["nguoi"]}
    ta = A.ta_ngoai(kho[ma]["mo_ta"])
    buoc = " and tied back" if ma.startswith("NU") and not re.search(r"pixie|tied back|bun\b", ta) else ""
    return f"{ta}, a white European-American police officer, the hair neat{buoc}; {A.DONG_PHUC}"


XE_NU_NOEL_MUI_DAI = ("a big glossy white-and-red long-nose conventional American semi-truck decorated all over for Christmas, with a long engine hood and the front wheel ahead of "
                      "the cab: strings of warm coloured fairy lights along the cab roof and the hood, a green wreath with a red bow on the side of the hood, red ribbon bows, painted "
                      "snowflakes on the side panels, small reindeer decorations, golden bells and a cheerful red Santa hat ornament on the roof, " + GUONG)
GOC_XE_BEN = ("fills the left 60% of the frame, photographed square-on from the SIDE so that the whole side of the cab is one continuous flat surface: the engine hood and front wheel at "
              "the left edge, then the driver's door, closed, drawn only as a thin seam line in that same flat surface (no edge of the door stands out from the body, no gap, no "
              "cab interior visible around it; never on the front of the truck, never above a grille), the lowered driver's window in the upper-left third and a big side mirror "
              "on a metal arm just beside it.")
PHU_HIEU = "the same small round gold-and-navy shoulder emblem on each sleeve with no words on it"


def bien_the(app):
    out = []
    cs = canh_sat()
    for so, cu in enumerate(goc(app), 1):
        ma = cs[app, so]
        v = bien_doi(so, dict({k: x for k, x in cu.items() if k != "refs"}, NGUOI_CANHSAT=ta_canh_sat(ma)))
        if 35 in BANG[so][0]:   # góc sau lưng: phù hiệu to ở tiền cảnh bị Muse vẽ chữ -> tay áo trơn
            v["NGUOI_CANHSAT"] = thay(v["NGUOI_CANHSAT"], PHU_HIEU, "completely plain sleeves with no shoulder patch, no emblem and no lettering")
        if so == NU_NOEL and app == "003":   # bản đầu vẽ xe đầu bằng, cửa lái nằm ở mặt trước (người dùng cho gen lại, 01/12); 005 đã đúng nên giữ nguyên
            v["XE"] = XE_NU_NOEL_MUI_DAI
            v["GOC_XE"] = GOC_XE_BEN
        v["refs"] = ref_codes(cu["refs"])
        v["refs"]["NGUOI_CANHSAT"] = [ma]
        duoi = "-".join(f"{x:02d}" for x in BANG[so][0])
        if so == ONG_GIA:
            assert cu["name"].startswith("English_NAM"), cu["name"]
            v["name"] = f"English_ONG-GIA-NOEL_{cu['name'].split('_')[2]}_{duoi}"
            v["NGUOI_HOC"], v["GIONG_HOC"] = SANTA, GIONG_SANTA
            v["refs"]["NGUOI_HOC"] = [rel(ANH_SANTA)]
        else:
            v["name"] = f"{cu['name']}_{duoi}"
        if so == NU_NOEL:
            assert cu["name"].startswith("English_NU-20-30"), cu["name"]
            nguoi, so_toc = re.subn(r"\s+and [^;]*\bhair\b.*$", "", A.ta_ngoai(cu["NGUOI_HOC"]))   # bỏ kiểu tóc cũ
            assert so_toc == 1, cu["NGUOI_HOC"]
            v["NGUOI_HOC"] = f"{nguoi}, with {TOC_NOEL}; {VAY_NOEL}"
            v["refs"]["NGUOI_HOC"] = [rel(anh_noel(app))]
        out.append(v)
    assert len(out) == 30 == len({v["name"] for v in out})
    return out


def kich_ban():
    t = A.kich_ban()
    t = thay(t, f"loai: {A.LOAI}\n", f"loai: {LOAI}\n")
    t = thay(t, "Không có phần demo app trong hình; end card / logo do Thương hiệu của dự án.",
             "Không có phần demo app trong hình; end card / logo do Thương hiệu của dự án.\n  BẢN BỐI CẢNH (tao_boi_canh.py): nơi chốn, giờ, thời tiết, xe, góc máy lấy theo token của từng biến thể.")
    t = thay(t, "in a large truck-stop parking lot {{SANG}}", "in {{NOI}} {{SANG}}")
    t = thay(t, "One fixed camera at chest height beside the truck, the same framing", "{{MAY}}, the same framing")
    t = thay(t, "the only app name is on the phone screen in the clip that describes it.",
             "the only app name is on the phone screen in the clip that describes it. {{CHU_THEM}}")
    t = thay(t, "The phone appears ONLY in the clip that names it.", "The phone appears ONLY in the clip that names it; only the driver ever holds it, never the officer.")
    t = thay(t, "smooth bare body panels with no badge, nameplate or writing. Nothing moves in the background: the far scenery stands still, the lamps and the sky do not move.",
             "{{THAN_XE}}. {{NEN_DONG}}")
    t = thay(t, "extra people; passing cars, moving clouds;", "extra people; {{CAM_NEN}}; the officer holding a phone;")
    t = thay(t, "một góc máy cố định ban đêm: xe tải chiếm 60% bên trái", "một góc máy cố định: xe tải bên trái", 10)
    t = thay(t, "rọi đèn pin lên ô cửa cabin, ", "cầm đèn pin thấp bên hông, ")
    t = thay(t, CAM_1, "{{GOC_1}}")
    t = thay(t, "{{XE}} " + XE_1, "{{XE}} {{GOC_XE}}")
    t = thay(t, CS_1, "{{GOC_CS}}")
    t = thay(t, CUA_TRON, "{{CUA_XE}}")
    # người dùng 01/12: MỌI video tài xế thò ra ngoài cửa sổ bên (bản nữ Noel đầu tiên bị vẽ ngồi sau kính trước)
    t = thay(t, "In the window: {{TEN_HOC}} ({{NGUOI_HOC}}), leaning out on folded forearms on the window sill,",
             "The driver's door is SHUT and latched: the whole side of the cab is one continuous surface and the door shows only as a thin even seam line in it, its lower edge "
             "in line with the body above the step, no edge of the door standing out from the body, no gap and no cab interior visible around it; only the glass of its SIDE "
             "window is lowered. In that window opening, never behind the windshield: {{TEN_HOC}} ({{NGUOI_HOC}}), leaning OUT "
             "through the window of the closed door, the head, shoulders and both folded forearms outside the truck in the open air, the forearms resting on top of the closed "
             "door along the window sill,")
    t = thay(t, "The driver's hands rest on the window sill unless a clip says otherwise.",
             "The driver's hands rest on the window sill unless a clip says otherwise. In every clip the truck door stays shut, flush with the cab, and the driver leans out "
             "through its rolled-down side window, head and shoulders outside the truck; the driver is never behind the windshield or any glass.")
    t = thay(t, "driver facing the lens;", "driver facing the lens; an open truck door; the door swung open; the driver behind the windshield or behind glass; "
             "the driver sitting back inside the cab;")
    return t


def tao():
    assert all(os.path.isfile(p) for p in (ANH_SANTA, anh_noel("003"), anh_noel("005"))), "thiếu ảnh Noel: chạy lệnh 'anh' trước"
    os.makedirs(OUT, exist_ok=True)
    body = kich_ban()
    p = os.path.join(OUT, "KICH-BAN-XE-TAI-BOI-CANH.txt")
    open(p, "w", encoding="utf-8", newline="\n").write(body)
    print("Đã ghi", p, len(body), "ký tự")
    for app in GOC:
        f = os.path.join(OUT, f"BIEN-THE-BOI-CANH-{app}.json")
        json.dump(bien_the(app), open(f, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
        print("Đã ghi", f)
    types = os.path.join(ROOT, "app", "production", "types")
    dich = os.path.join(types, LOAI)
    os.makedirs(dich, exist_ok=True)
    for n in ("gen.py", "post.py", "config.json"):
        shutil.copyfile(os.path.join(types, LOAI_CU, n), os.path.join(dich, n))
    print("Đã ghi thể loại", dich)


# ---------------------------------------------------------------- ảnh Noel
CHUNG_ANH = (" Full-length studio portrait, vertical 9:16, photorealistic, a real person photographed: standing straight and facing the camera, a warm natural smile, "
             "the whole body from head to shoes inside the frame, plain seamless light-grey studio background, soft even light. Only this one person. "
             "No text, no logos, no watermark, no props. Output only the image.")


def tao_anh(lai):
    os.environ["PATH"] = os.path.join(ROOT, "bin") + os.pathsep + os.environ.get("PATH", "")
    os.environ.setdefault("MUSE2API_HOME", os.path.join(ROOT, "userdata", "api"))
    os.environ.setdefault("MUSE2API_ENV_FILE", os.path.join(ROOT, "userdata", "api", ".env"))
    os.environ["LUO_STUDIO_DATA"] = DATA
    sys.path[:0] = [os.path.join(ROOT, "app", "luo-studio"), os.path.join(ROOT, "app", "production"), os.path.join(ROOT, "app")]
    import engine as E
    s = doc(os.path.join(DATA, "settings.json"))
    key = str(s.get("api_key", "")).strip() or E.G.read_key()
    url = s.get("api_url") or "http://127.0.0.1:18610"
    os.makedirs(ANH, exist_ok=True)
    viec = [("ong-gia-noel", ANH_SANTA, "Generate exactly one still image of " + SANTA + "." + CHUNG_ANH, [])]
    for app in GOC:
        v = goc(app)[NU_NOEL - 1]
        kho = os.path.join(DATA, "assets", GOC[app], v["refs"]["NGUOI_HOC"][0]["file"])
        assert os.path.isfile(kho), kho
        viec.append((f"nu-noel-{app}", anh_noel(app),
                     "Generate exactly one still image of the SAME woman as in the reference photo: copy her face, skin tone, age and build exactly. "
                     "Ignore the hairstyle, hair colour and clothes in the reference photo; she now has " + TOC_NOEL + ", and she wears " + VAY_NOEL + "." + CHUNG_ANH, [kho]))
    loi = 0
    for ten, dich, prompt, refs in viec:
        if os.path.exists(dich) and ten not in lai:
            print(ten, "đã có", flush=True)
            continue
        E.set_prompt_prefix({"muse_directive": s.get("muse_directive", True)})
        api = E.Api(url, key)
        for lan in range(1, 4):
            try:
                b = api.generate("image", prompt, [E.G.data_url(p) for p in refs] or None, None, timeout=600, aspect="9:16")
                if E.G.kind_of(b) == "video":
                    raise RuntimeError("Muse trả video thay vì ảnh")
                if os.path.exists(dich):
                    shutil.move(dich, dich[:-4] + f".cu{int(time.time())}.png")
                open(dich, "wb").write(b)
                print(ten, "xong", flush=True)
                break
            except Exception as ex:  # noqa: BLE001
                print(f"{ten}: lần {lan} lỗi: {str(ex)[:200]}", flush=True)
                time.sleep(20)
        else:
            loi += 1
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lenh", nargs="?", choices=["anh"])
    ap.add_argument("--lai", default="")
    a = ap.parse_args()
    if a.lenh == "anh":
        tao_anh([x for x in a.lai.split(",") if x])
    else:
        tao()
