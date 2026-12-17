"""Sinh 3 kịch bản + 3 file biến thể (Spanish / English / Hindi, mỗi file 10 biến thể) vào bien-the-30/.
  .venv\\Scripts\\python.exe SAMPLE\\bbq-phong-van-gia-su-ai\\cong-cu\\tao_30.py
Kịch bản lấy từ tao_kich_ban.py (bản gốc KHÔNG bị ghi đè); chỉ cảnh 1-6, vài góc máy nhắc trang phục và câu chỉ ngôn ngữ được đổi thành token.
Phân vai: phan_vai.py; lời thoại: loi_thoai_3ngu.py + biến thể gốc; mở đầu và trang phục: du_lieu_mo_dau.py."""
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.normpath(os.path.join(HERE, ".."))
CHUNG = os.path.normpath(os.path.join(GOC, "..", "_chung"))
sys.path[:0] = [HERE, CHUNG, os.path.join(CHUNG, "kho-nhan-vat")]
import cat_mat as CM  # noqa: E402
import du_lieu_mo_dau as DL  # noqa: E402
import kho_chung as KC  # noqa: E402
import loi_thoai_3ngu as LT  # noqa: E402
import man_hinh_dt as DT  # noqa: E402
import phan_vai as PV  # noqa: E402
import tao_kich_ban as TK  # noqa: E402

OUT = os.path.join(GOC, "bien-the-30")
KHO = {r["ma"]: r for r in KC.tat_ca()}
GIAM_DOC = [8, 10, 1, 3, 6, 7]   # NAM-30-45-AUMY-xx làm giám đốc (không trùng bạn chồng 02, 04, 05, 09)
ANH_ME = {1: None, 2: "English (clear American-accented English)", 3: "English (clear English with a soft Indian accent)"}   # lời tiếng Anh của mẹ ở phần 3
NHOM = {   # nhóm phân vai -> mã ngôn ngữ, tên trong dự án, loại hậu kỳ, câu chỉ ngôn ngữ
 1: dict(ma="ES", ten="Spanish", loai="bbq-mo-dau-gia-su-ai", loi="Mexican Spanish",
         vap="halting Spanish, starting with the English word 'My'", duoi="Natural conversational Mexican Spanish (English phrases in clear English)", noi="speaking Mexican Spanish"),
 2: dict(ma="EN", ten="English", loai="bbq-mo-dau-gia-su-ai", loi="American English",
         vap="halting, hesitant English", duoi="Natural conversational American English", noi="speaking American English"),
 3: dict(ma="HI", ten="Hindi", loai="bbq-mo-dau-gia-su-ai-hindi", loi="Hindi (natural conversational Hindi; any English words in clear English)",
         vap="halting Hindi, starting with the English word 'My'", duoi="Natural conversational Hindi (English phrases in clear English)", noi="speaking Hindi"),
}


# Phòng phỏng vấn của bộ 30 (góp ý 02/12/2026: phòng cũ chỉ có cái bàn, thiếu chuyên nghiệp)
PV_MOI = "bright soft daylight from tall office windows in a modern professional corporate meeting room"
NEN_PV = ("a modern professional corporate meeting room on a high floor: a wide dark-walnut meeting desk with a closed laptop and a clipboard on it, "
          "black leather high-back office chairs, floor-to-ceiling windows with a softly blurred city skyline along one side, a light grey acoustic wall panel "
          "with a framed abstract print, a tall green potted plant in the corner and a glass wall to the corridor with frosted stripes; no text or logos anywhere")
CHO_NGOI = ("SEATING, the same in every shot of this room: the young mother always sits on the LEFT side of the desk facing right, the interviewer always sits "
            "on the RIGHT side of the desk facing left; they face each other across the desk; the baby is always in the young mother's arms against her chest and "
            "is visible in the frame.")


def thay(s, cu, moi):
    assert s.count(cu) == 1, ("không khớp bản gốc", cu[:90], s.count(cu))
    return s.replace(cu, moi)


def goc_may(k, cu, moi):
    vn, light, body, people = TK.ANG[k]
    TK.ANG[k] = (vn, light, thay(body, cu, moi), people)


def kich_ban(g, goc):
    """Ghi bien-the-30/KICH-BAN-30-<ngôn ngữ>.txt. goc = bản sao các bảng gốc của tao_kich_ban."""
    n = NHOM[g]
    TK.ANG, TK.SC, TK.HEAD, TK.PART2 = copy.deepcopy(goc[0]), copy.deepcopy(goc[1]), goc[2], goc[3]
    TK.SC3, TK.HEAD3 = copy.deepcopy(goc[4]), goc[5]
    # Cảnh 1 (góp ý 02/12): mẹ đứng CÁCH XA hai người đàn ông 5-8 m, góc điện ảnh chéo từ sau vai mẹ nhìn về phía họ; mặt bình thường (chưa nghe thấy gì).
    TK.ANG["A"] = ("góc A: góc điện ảnh chéo sau vai mẹ, mẹ bế con đứng xa 5-8 m nhìn hai người đàn ông", "{{MD_ANH_SANG}}",
                   "CAMERA ANGLE A, cinematic vertical shot from slightly behind and to the right of the young mother, looking past her toward the two men: "
                   "{{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_MO_DAU}}, stands in the left foreground {{MD_CHO_ME}}, from the waist up, seen from behind her right shoulder "
                   "at a diagonal: her shoulder, the back and side of her head and the side of her face are visible, her face calm and neutral, with no emotion yet. "
                   "She holds {{DAO_BE}} against her chest with one arm, the baby's head clearly visible past her arm, and {{DAO_CAM}} in the other hand. "
                   "FAR AWAY from her, about six to eight metres away across open space, in the middle distance on the right of the frame, {{MD_XA}}: "
                   "{{TEN_CHONG}} ({{NGUOI_CHONG}}), wearing {{DO_CHONG_MD}}, and {{TEN_BAN}} ({{NGUOI_BAN}}), wearing {{DO_BAN_MD}}; they are {{MD_HAI_ONG_LAM}}, "
                   "turned toward each other as if chatting, paying no attention to her; they look small in the frame, their whole bodies visible, and a wide empty gap "
                   "separates them from her. The place: {{NEN_SAN}}.", ["HOC", "CHONG", "BAN"])
    TK.ANG["B"] = ("góc B: hai người đàn ông đang làm, chồng trái, bạn phải", "{{MD_ANH_SANG}}",
                   "CAMERA ANGLE B, medium shot in {{NEN_SAN}}: {{TEN_CHONG}} ({{NGUOI_CHONG}}), wearing {{DO_CHONG_MD}}, on the left {{MD_B_TRAI}}; "
                   "{{TEN_BAN}} ({{NGUOI_BAN}}), wearing {{DO_BAN_MD}}, on the right {{MD_B_PHAI}}. The two men are turned slightly toward each other, three-quarters to the camera.",
                   ["CHONG", "BAN"])
    # Cảnh 5-6 (góp ý 02/12): khóc, hôn con và bỏ đi NGAY TẠI chỗ đứng ở cảnh 1 (không phải trong bếp); khóc suốt hai cảnh.
    TK.ANG["C"] = ("góc C: cận mặt mẹ bế con tại đúng chỗ đứng ở cảnh 1 (ngược hướng máy), mắt đỏ, đang khóc", "{{MD_ANH_SANG}}",
                   "NEW CAMERA ANGLE, much closer than the layout reference, in the same place, the same light, the same clothes and the same baby as the layout reference: "
                   "a close medium shot of {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_MO_DAU}}, standing on the same spot {{MD_CHO_ME}}, from the waist up, centred, facing the camera; "
                   "the camera now faces her from the direction of the two men, who are NOT in this shot. One arm cradles {{DAO_BE}} against her chest, the baby clearly visible, "
                   "{{DAO_CAM}} held low in the other hand. Her eyes are red and wet, tears on her cheeks. Behind her, softly out of focus, the part of {{NEN_SAN}} where she stands.",
                   ["HOC"])
    # Phòng phỏng vấn (góp ý 02/12): văn phòng / phòng họp chuyên nghiệp; vị trí ngồi cố định khi đổi góc; em bé luôn trong tay mẹ.
    for k in ("H", "I", "J", "W", "X", "Y"):
        vn, light, body, people = TK.ANG[k]
        assert light == TK.PV, k
        for cu, moi in (("light wooden desk with metal legs", "wide dark-walnut meeting desk"), ("light wooden desk", "dark-walnut meeting desk"),
                        ("the beige wall behind her", "the softly blurred meeting room behind her"), ("sits on a chair on the left", "sits in a black office chair on the left"),
                        ("the back of her head with the ponytail", "the back of her head"), ("in the navy blue jacket of {{DO_PHONG_VAN}}", "wearing {{DO_PHONG_VAN}}")):
            body = body.replace(cu, moi)
        TK.ANG[k] = (vn, PV_MOI, body + ("" if k == "Y" else " " + CHO_NGOI), people)
    goc_may("I", "black blazer sleeve", "{{MD_TAY_PV}}")
    goc_may("J", "at the left edge only the blurred shoulder of {{TEN_HOC}} wearing {{DO_PHONG_VAN}}.",
            "at the left edge, out of focus, the shoulder and the back of the head of {{TEN_HOC}} wearing {{DO_PHONG_VAN}}, with {{DAO_BE}} in her arms: "
            "the baby's head resting on her shoulder is clearly visible at the left edge.")
    goc_may("N", "{{TEN_CHONG}} ({{NGUOI_CHONG}}) stands just behind her", "{{TEN_CHONG}} ({{NGUOI_CHONG}}), wearing {{DO_CHONG_TOI}}, stands just behind her")
    # phần 3: NGUOI_CHONG / NGUOI_BAN của bộ 30 không có áo, nên góc S ghi áo ở nhà riêng
    goc_may("S", "{{TEN_CHONG}} ({{NGUOI_CHONG}}) sits on a chair", "{{TEN_CHONG}} ({{NGUOI_CHONG}}), wearing {{DO_CHONG_TOI}}, sits on a chair")
    goc_may("S", "{{TEN_BAN}} ({{NGUOI_BAN}}) sits on another chair", "{{TEN_BAN}} ({{NGUOI_BAN}}), wearing {{DO_BAN_TOI}}, sits on another chair")
    s = TK.SC
    assert [x["g"] for x in s[:6]] == ["A", "B", "B", "B", "C", "C"], "cảnh 1-6 của bản gốc đã đổi bố trí"
    s[0].update(eye="the young mother looks at the two men far away with a calm, neutral face",
                dien="Mẹ bế con đứng xa 5-8 m, bình thản nhìn hai người đàn ông đang làm và trò chuyện (chưa nghe thấy gì).",
                cuoi="Mẹ vẫn đứng chỗ cũ nhìn về phía hai người đàn ông, mặt bình thường.",
                act="she stands still on the same spot holding the baby and calmly watches the two men far away, her face neutral because she has not heard anything yet; "
                    "the two men keep {{MD_HAI_ONG_LAM}} far away, turned toward each other as if chatting, too far away to see their mouths")
    s[4].update(eye="the young mother looks just past the camera toward the two men with a hurt look, then down at the baby, never into the lens",
                dien="Cận mẹ tại chỗ đứng cảnh 1: mắt ngấn nước, khóc, cúi hôn con; vẫn khóc sau khi hôn.",
                cuoi="Mẹ áp môi lên đầu con, vẫn khóc, nước mắt trên má.", layout=1,
                act="she keeps looking toward the two men with a hurt look, tears fill her eyes and run down her cheeks, her chin trembles, then she lowers her face and "
                    "presses her lips to the baby's head and stays like that, still crying quietly, tears on her cheeks; restrained and natural, no loud sobbing, "
                    "her face never turns calm or blank")
    s[5].update(eye="the young mother looks down at the baby, tearful", dien="Mẹ vẫn khóc, ôm con quay lưng rời khỏi chỗ đứng ở cảnh 1.",
                cuoi="Mẹ vẫn khóc, ôm con đi khỏi chỗ đứng.",
                act="from exactly this pose, still crying quietly the whole clip, with red wet eyes, tears on her cheeks and trembling lips, restrained and natural, "
                    "no loud sobbing and never a calm or blank face, she lifts her face from the baby's head, turns away and walks slowly {{MD_DI}}, holding the baby close, "
                    "leaving the spot where she stood")
    for x in s[9:16]:   # cảnh 10-16 phòng phỏng vấn: em bé luôn trong tay mẹ
        x["who"] = "Only {{TEN_HOC}}, holding the baby in her arms the whole clip, and {{TEN_JEFA}} are in this clip; nobody else appears."
    assert [x["g"] for x in s[9:16]] == ["H", "H", "H", "I", "J", "J", "I"], "cảnh 10-16 của bản gốc đã đổi bố trí"
    s[13]["layout"] = 10   # cảnh 14 (góc J): cùng phòng, cùng chỗ ngồi với cảnh 10
    for x in TK.SC3:
        if x["g"] in ("W", "X", "Y"):
            x["who"] = ("Only {{TEN_HOC}}, holding the baby in her arms the whole clip, and {{TEN_GD}} are in this clip; nobody else appears." if x["g"] != "Y"
                        else "Only {{TEN_HOC}}, holding the baby in her arms the whole clip, is in this clip; nobody else appears.")
    for i, dien in enumerate(("Chồng vừa làm vừa kể xấu vợ với bạn.", "Chồng tiếp tục chê, bạn cười mỉm.", "Chồng buông câu hối hận, bạn cười."), 1):
        s[i].update(dien=dien, cuoi="Chồng và bạn giữ nguyên chỗ, miệng khép.", act="{{MD_DONG_%s}}" % ("MOT", "HAI", "BA")[i - 1])   # tên token không được có chữ số (Studio không thay)
    for x in s:
        if x["lang"] == "Mexican Spanish":
            x["lang"] = n["loi"]
        elif x["lang"].startswith("halting Spanish"):
            x["lang"] = n["vap"]
    TK.HEAD = thay(thay(TK.HEAD, "loai: bbq-phong-van-gia-su-ai", "loai: " + n["loai"]),
                   "===== PHAN 1: BBQ - PHONG VAN - BEP - BAN AN =====", "===== PHAN 1: MO DAU - PHONG VAN - BEP - BAN AN =====")
    TK.HEAD = re.sub(r"Thể loại \"BBQ[^\n]*\n", f"30 biến thể mở đầu của thể loại BBQ nói xấu vợ, bản {n['ten']}. Sinh bằng cong-cu/tao_30.py.\n", TK.HEAD)
    TK.PART2 = thay(TK.PART2, "Natural conversational Mexican Spanish (English phrases in clear English)", n["duoi"])
    for x in TK.SC3:   # phần 3: ngôn ngữ theo nhóm; lời tiếng Anh của mẹ giữ giọng theo nhóm
        if x["lang"] == "Mexican Spanish":
            x["lang"] = n["loi"]
        elif x["lang"] == TK.EN_MX and ANH_ME[g]:
            x["lang"] = ANH_ME[g]
    TK.OUT = os.path.join(OUT, f"KICH-BAN-30-{n['ma']}.txt")
    TK.main()
    return TK.OUT


def mo_ta(ma):
    return KHO[ma]["mo_ta"].split(";")[0].strip()


def anh_mat(ma):
    p = os.path.join(CM.OUT, ma + ".jpg")
    if not os.path.exists(p):
        CM.cat(ma)
    return f"SAMPLE/bbq-phong-van-gia-su-ai/anh/mat/{ma}.jpg"


def trang_phuc(g, i):
    """(phỏng vấn mẹ, rửa bát mẹ, ở nhà mẹ, đưa app, người phỏng vấn, tay áo người phỏng vấn)."""
    if g == 3:
        kurta, khoac, rua, nha = DL.ME_AN[i]
        pv = "an elegant " + DL.PHONG_VAN_AN[i]
        return (f"a {kurta} kurta under a {khoac} blazer with straight trousers", f"a {rua} cotton kurti and straight trousers",
                f"a {nha} salwar kameez", f"an elegant {DL.DUA_APP_AN[i]} saree", pv, "the sleeve of her saree blouse")
    vest, somi, rua, nha = DL.ME[i]
    pv_vest, pv_somi = DL.PHONG_VAN[i]
    return (f"a {vest} suit jacket over a {somi} blouse and {vest} trousers", f"{rua} and black leggings", f"{nha} and black leggings",
            DL.DUA_APP[i], f"a {pv_vest} blazer over a {pv_somi} blouse", f"{pv_vest} blazer sleeve")


def bien_the(g, i, code, base, token_dt, ref_dt):
    n, so, ban_chu = NHOM[g], int(code[:-1]), code[-1]
    viec = DL.VIEC[so]
    gio, sang, canh, mau_me = DL.BAN[code]
    vai = PV.phan_vai(g, i)
    ma = {"HOC": vai["Mẹ (Lucia)"], "CHONG": vai["Chồng"], "BAN": vai["Bạn chồng"], "JEFA": vai["Phỏng vấn"], "CHI": vai["Đưa app"],
          "GD": f"NAM-30-45-AUMY-{GIAM_DOC[(i + g) % len(GIAM_DOC)]:02d}"}
    do_pv_me, do_rua, do_nha, do_app, do_pv, tay_pv = trang_phuc(g, i)
    mau_c = DL.MAU_CHONG[ban_chu] if DL.MAU_CHONG[ban_chu].split()[-1] != mau_me.split()[-1] else "charcoal grey"
    mau_b = DL.MAU_BAN[ban_chu] if DL.MAU_BAN[ban_chu] != mau_me else "light blue"
    v = {k: copy.deepcopy(x) for k, x in base.items() if k not in ("name", "LUOT", "refs", "DAO_DIA", "DAO_BEP_NUONG", "NEN_CUOI")}
    v = dict({"name": f"{n['ten']}_Nói xấu vợ_003_{so:02d}"}, **v)
    me = re.sub(r"(in her (early|mid|late) (twenties|thirties|forties)|about (thirty|forty))", "in her early twenties", mo_ta(ma["HOC"]))   # lời thoại: 23 tuổi
    bao = ", well-groomed with a neat haircut and healthy skin, looking successful and comfortable"
    v.update({
        "NGUOI_HOC": me,
        "NGUOI_CHONG": mo_ta(ma["CHONG"]).replace(" weathered", "") + bao,
        "NGUOI_BAN": mo_ta(ma["BAN"]).replace(" weathered", "") + bao,
        "NGUOI_JEFA": f"{mo_ta(ma['JEFA'])}, wearing {do_pv}",
        "NGUOI_GD": f"{mo_ta(ma['GD']).replace(' weathered', '')}, wearing a charcoal grey suit over a white shirt and a dark blue tie",
        "DO_BAN_TOI": f"a clean well-fitted {DL.CHONG_TOI[(i + 5) % 10]} and dark jeans",
        # phần cuối (cảnh 54-57) trong nhà: bối cảnh mở đầu số lẻ -> phòng khách, số chẵn -> bếp (người dùng chốt 01/12)
        "NEN_CUOI": base["NEN_CUOI"] if so % 2 else "a cosy home kitchen with a small round wooden table, two wooden chairs, a window and an open doorway",
        "NGUOI_CHI": f"{mo_ta(ma['CHI'])}, wearing {do_app}",
        "GIONG_HOC": f"a soft young woman's voice around 200-220 Hz, gentle and a little unsure, {n['noi']}",
        "GIONG_CHONG": f"a mid-low young man's voice around 130-145 Hz, casual and dismissive, {n['noi']}",
        "GIONG_BAN": "a relaxed man's voice",
        "GIONG_JEFA": f"a warm, clear, professional woman's voice around 190 Hz, {n['noi']}",
        "GIONG_CHI": f"a lower, mature, direct woman's voice around 180 Hz, slightly husky, {n['noi']}",
        "GIONG_DAY": f"{base['GIONG_DAY']}, {n['noi']}",
        "DO_MO_DAU": f"a {mau_me} cotton kurti and straight trousers" if g == 3 else f"a plain {mau_me} fitted knit top and black leggings",
        "DO_PHONG_VAN": do_pv_me, "DO_BEP": do_rua, "DO_NHA": do_nha,
        "DO_CHONG_MD": viec["chong"].format(c=mau_c), "DO_BAN_MD": viec["ban"].format(c=mau_b),
        "DO_CHONG_TOI": f"a clean well-fitted {DL.CHONG_TOI[i]} and dark jeans",
        "MD_TAY_PV": tay_pv, "MD_ANH_SANG": sang, "NEN_SAN": canh,
        "MD_SANG_BEP": DL.BEP[gio][0], "NEN_BEP": DL.BEP[gio][1],
        "MD_CHO_ME": viec["cho"], "MD_XA": viec["xa"], "MD_DI": viec["di"], "NEN_PV": NEN_PV, "MD_HAI_ONG_LAM": viec["lam"], "MD_B_TRAI": viec["trai"], "MD_B_PHAI": viec["phai"],
        "MD_DONG_MOT": viec["d"][0], "MD_DONG_HAI": viec["d"][1], "MD_DONG_BA": viec["d"][2], "DAO_CAM": viec["cam"],
        "UNG_VIEN": "four young job candidates in business clothes: a man in a navy suit and three women in grey, light-blue and black outfits",
    })
    v.update(token_dt)
    luot = [copy.deepcopy(t) for t in base["LUOT"] if t.get("phan", 1) in (1, 2, 3)]
    for so_luot, t in enumerate(luot, 1):
        if so_luot not in LT.DICH or g == 1:
            continue
        t["text"] = LT.DICH[so_luot][0 if g == 2 else 1]
        if so_luot == 12 or t.get("dich"):   # dòng dịch tiếng Tây Ban Nha của bản gốc không dùng cho bản English / Hindi
            t.pop("dich", None)
            if g == 3:
                t["dich"] = LT.HI_PHU_12 if so_luot == 12 else LT.HI_PHU.get(so_luot)
                if not t["dich"]:
                    t.pop("dich")
        if g == 3 and "to" in t:
            t["to"] = t["to"].replace("Mexico", "India")
    v["LUOT"] = luot
    v["refs"] = {**{f"NGUOI_{k}": anh_mat(m) for k, m in ma.items()}, "NGUOI_DAY": base["refs"]["NGUOI_DAY"], **ref_dt}
    return v


def main():
    os.makedirs(OUT, exist_ok=True)
    base = json.load(open(os.path.join(GOC, "BIEN-THE-BBQ-PHONG-VAN.json"), encoding="utf-8"))[0]
    token_dt, ref_dt = DT.bien_the("003")
    goc = (copy.deepcopy(TK.ANG), copy.deepcopy(TK.SC), TK.HEAD, TK.PART2, copy.deepcopy(TK.SC3), TK.HEAD3)
    for g, ds in PV.NHOM_CANH.items():
        kich_ban(g, goc)
        ban = [bien_the(g, i, code, base, token_dt, ref_dt) for i, code in enumerate(ds.split())]
        ban.sort(key=lambda v: v["name"])
        p = os.path.join(OUT, f"BIEN-THE-30-{NHOM[g]['ma']}.json")
        json.dump(ban, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Đã ghi", p, len(ban), "biến thể")


if __name__ == "__main__":
    main()
