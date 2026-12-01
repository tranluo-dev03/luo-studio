"""Sinh dự án theo APP của thể loại cảnh sát chặn xe tải: 003 Talka AI và 005 Aiva AI, mỗi app 30 biến thể nhân vật kho (29/11/2026).
    .venv\\Scripts\\python.exe SAMPLE\\f367a5ff-canh-sat-chan-xe-tai\\cong-cu\\tao_app.py
Ra: ../app/KICH-BAN-XE-TAI-APP.txt (chung hai app), ../app/BIEN-THE-XE-TAI-003.json, ../app/BIEN-THE-XE-TAI-005.json
Kịch bản sinh TỪ bản A (tao_kich_ban.py), chỉ đổi: tên app trong lời, cảnh 11 thành góc cận giơ điện thoại có màn hình app (kỹ năng dùng chung
SAMPLE/_chung/man_hinh_dt.py), đèn pin không rọi lên ở cảnh 1, quần áo lấy theo lời tả (ảnh kho chỉ giữ mặt / tóc / dáng).
Nhân vật: 60 tài xế + 60 cảnh sát = 120 người lớn trong kho, KHÔNG ai lặp. Cặp luôn khác giới; cảnh sát nữ được gọi "ma'am", nam "sir".
Tên biến thể theo speaker: <HINDI|Spanish|English>_<mã tài xế>_<mã BOT> (English chưa có quy ước BOT: dùng như Spanish)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, os.path.join(SAMPLE, "_chung")]
import man_hinh_dt as DT  # noqa: E402
import tao_bien_the as BT  # noqa: E402
import tao_kich_ban as K  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "app"))
LOAI = "f367a5ff-canh-sat-chan-xe-tai-app"
CHI_ANH_MAT = " The reference photos give only the face, hair, skin tone and build; the clothes are exactly as written here."


def thay(t, cu, moi, so=1):
    n = t.count(cu)
    assert n == so, (cu[:80], n)
    return t.replace(cu, moi)


CANH_11 = '''CẢNH 11 (0:20–0:22): Lượt 11
Bối cảnh: góc máy MỚI, cận vừa ngang tầm cửa sổ: tài xế nhoài ra cửa cabin, một tay cầm điện thoại DỌC ngay ngoài cửa, màn hình quay về máy quay; cảnh sát chỉ thấy vai và gáy ở góc phải dưới, đang ngẩng nhìn tài xế.
Voice: (English, chỉ một người nói trong clip này) {{LUOT_11}}
Khung đầu: ảnh mới theo Prompt ảnh (đổi góc máy).
Khung cuối: điện thoại đưa gần hơn một chút, màn hình vẫn rõ; tài xế nhìn xuống cảnh sát; hai người miệng khép, đứng im.
Hướng nhìn: the driver looks down at the officer at the lower right; the officer looks up at the driver.
Diễn biến: Tài xế nói liền một hơi, mắt nhìn cảnh sát; đúng chữ "Here" đưa điện thoại gần về phía trước một chút và giữ tới hết. Màn hình điện thoại hiện đúng {{LOGO_DT}}. Nói xong cả hai đứng im đến hết clip.
Ảnh bố cục: 1
Prompt ảnh: Generate exactly one still image now, vertical 9:16, photorealistic, {{SANG}}. NEW CAMERA ANGLE, much closer than the layout reference: a medium close shot at the height of the driver's window, from just behind the officer's shoulder. {{TEN_HOC}} ({{NGUOI_HOC}}) leans out of the open window of {{XE}}, head and shoulders filling the upper left and middle of the frame, the top of the head at about 14% from the top edge, looking down toward the lower right at the officer, a proud smile, mouth closed. The driver's hand holds {{DAO_DIENTHOAI}} upright just outside the window, to the right of the face and not covering it, near the camera: the phone is about one third of the frame width, its top at about 30% and its bottom no lower than 64% from the top edge, fully visible, the fingers only on its sides. ''' + DT.MAN_HINH + ''' At the lower right corner, out of focus: the back of the head and one shoulder of {{TEN_CANHSAT}} ({{NGUOI_CANHSAT}}), lower than 68% from the top edge. Behind: {{NEN_DUONG}}.''' + CHI_ANH_MAT + ''' No other text, no logos or lettering anywhere except on the phone screen. Only these two people. Output only the image.
Prompt video: STYLE LOCK, SET LOCK. Start exactly from the start-frame image and keep its camera framing. CHAR LOCK. In this clip: {{LUOT_11}} Only the driver speaks, with lip-sync, at ''' + K.TOC_DO + ''', the whole line in one breath with no pause after "Here". EYE LINE for the whole clip: the driver looks down at the officer at the lower right, never into the lens. The officer stays still, back to the camera, silent. DELIVERY: enthusiastic; on the word "Here" the driver brings the phone a little closer, keeping it upright with the screen facing the camera, and holds it there until the end. ''' + DT.MAN_HINH + " " + DT.GIU_NGUYEN + ''' After the line both stay still until the end. Same voices as always, clean dry sound, no music. VIDEO SUFFIX.
Audio: Chỉ giọng của một nhân vật, rõ, gần; phần còn lại im lặng. Không nhạc, không tiếng động cơ, không tiếng xe, không tiếng gió.
Negative prompt: two voices; captions; camera movement; zoom; no speech; ''' + DT.NEGATIVE + '''.
'''


def kich_ban():
    t = K.build(False)
    t = thay(t, "loai: f367a5ff-canh-sat-chan-xe-tai\n", f"loai: {LOAI}\n")
    t = thay(t, "Không có phần demo app trong hình; end card / logo do Thương hiệu của dự án.",
             "Không có phần demo app trong hình; end card / logo do Thương hiệu của dự án.\n  BẢN THEO APP (tao_app.py): cảnh 11 góc cận, điện thoại hiện màn hình app (token LOGO_DT, kỹ năng SAMPLE/_chung/man_hinh_dt.py).")
    t = thay(t, "No text, no letters, no logos, no captions, no icons, no lettering on the uniform, vest, badge, truck or number plate anywhere in the frame.",
             "No captions, text, logos or icons anywhere in the frame and no lettering on the uniform, vest, badge, truck or number plate; the only app name is on the phone screen in the clip that describes it.")
    t = thay(t, "INTERACTION:", CHI_ANH_MAT.strip() + "\nINTERACTION:")
    t = thay(t, "{{DAO_DT}} appears ONLY in the clip that names it.", "The phone appears ONLY in the clip that names it.")
    t = thay(t, "text, captions, subtitles, logos, icons, emoji, lettering on uniform, vest, badge, phone screen or truck;",
             "captions, subtitles, emoji, text laid over the video, lettering on uniform, vest, badge or truck;")
    t = thay(t, " phone held up to the camera or beside the face;", "")
    t = thay(t, "The truck doors and panels are smooth bare paint with no badge or nameplate. ", "The truck doors and panels are smooth bare paint with no badge or nameplate." + CHI_ANH_MAT + " ")
    t = thay(t, K.HOOK_CS_A, "a firm businesslike face, chin up, the flashlight stays low and still")
    cu10 = "DELIVERY: speech starts at the very first frame;"
    t = thay(t, cu10, "DELIVERY: pronouncing the app name in this line as {{PHAT_AM}}, exactly once; speech starts at the very first frame;")
    t = t[:t.index("CẢNH 11 (")] + CANH_11
    assert "DAO_DT}}" not in t
    return t


def ta_ngoai(mo_ta):
    return mo_ta.split(";")[0].strip()


AO = ["a faded dark-gray baseball cap worn backwards; a maroon long-sleeved henley work shirt, dark work jeans, tan work boots",
      "a plain orange high-visibility work vest with reflective strips over a dark-gray T-shirt, black work trousers, work boots",
      "a red-and-black plaid flannel shirt over a plain white T-shirt, blue work jeans, brown work boots",
      "a dark-blue denim work jacket over a gray T-shirt, black work trousers, work boots",
      "a plain olive-green canvas work shirt with rolled sleeves, khaki cargo trousers, work boots",
      "a plain black hooded sweatshirt under a yellow high-visibility vest, dark jeans, work boots",
      "a charcoal quilted work vest over a blue long-sleeved work shirt, dark jeans, work boots",
      "a plain navy work coverall with a zip front, sleeves rolled, work boots",
      "a gray short-sleeved work polo under an open brown canvas work jacket, work jeans, boots",
      "a plain dark-green fleece work jacket over a black T-shirt, work trousers, boots"]
THU_MUC = {"AUMY": "Âu Mỹ", "LAT": "Latinh", "IND": "India"}
NGON_NGU = {"LAT": "Spanish", "AUMY": "English", "IND": "HINDI"}
GIONG_TX = {"LAT": "with a light Spanish accent", "AUMY": "with a light European accent", "IND": "with a light Indian English accent"}
DONG_PHUC = ("a dark navy police uniform shirt with a plain silver badge and the same small round gold-and-navy shoulder emblem on each sleeve with no words on it, "
             "a body camera on the chest, a black duty belt with radio, dark navy uniform trousers, black boots")
CS_CHO = {"LAT": "AUMY", "IND": "LAT", "AUMY": "IND"}   # thị trường của cảnh sát cho tài xế mỗi thị trường: mỗi người trong kho dùng đúng một lần


def ma_bot(app, lang, ma):
    """Như dự án speaker (speaker-tang-4/cong-cu/tao_bien_the.py, speaker-tang-4-aiva/cong-cu/tao_du_an.py); English dùng như Spanish."""
    nam, so = ma.startswith("NAM"), int(ma.rsplit("-", 1)[1])
    if app == "003":
        if lang == "HINDI":
            return "BOT-TALKA-DEF-INDIA-01" if nam else "BOT-TALKA-DEF-INDIA-02"
        if so <= 5:
            return "BOT-TALKA-AVA-LATIN-03" if nam else "BOT-TALKA-AVA-LATIN-02"
        return "BOT-TALKA-DEF-LATIN-02" if nam else "BOT-TALKA-DEF-LATIN-03"
    if lang == "HINDI":
        return "BOT-AIVA-DEF-INDIA-03" if nam else "BOT-AIVA-DEF-INDIA-02"
    if nam:
        return "BOT-AIVA-DEF-LATIN-02" if so <= 5 else "BOT-AIVA-AVA-LATIN-03"
    return "BOT-AIVA-AVA-LATIN-01" if so <= 5 else "BOT-AIVA-AVA-LATIN-02"


def chon():
    """{app: [(thị trường, giới, mã tài xế, mã cảnh sát)]}: mỗi app mỗi thị trường 5 nam 5 nữ; không ai lặp giữa hai app, giữa tài xế và cảnh sát."""
    kho = {r["ma"]: r for r in json.load(open(os.path.join(SAMPLE, "_chung", "kho-nhan-vat", "danh-muc.json"), encoding="utf-8"))["nguoi"]}

    def ma(gioi, tuoi, tt, so):
        return f"{gioi}-{tuoi}-{tt}-{so:02d}"
    tai_xe, canh_sat = {}, {}
    for tt in ("LAT", "AUMY", "IND"):
        for g in ("NAM", "NU"):
            # tài xế: 003 lấy 3 người 30-45 (01-03) + 2 người 20-30 (01-02); 005 lấy 2 người 30-45 (04-05) + 3 người 20-30 (03-05)
            tai_xe["003", tt, g] = [ma(g, "30-45", tt, i) for i in (1, 2, 3)] + [ma(g, "20-30", tt, i) for i in (1, 2)]
            tai_xe["005", tt, g] = [ma(g, "30-45", tt, i) for i in (4, 5)] + [ma(g, "20-30", tt, i) for i in (3, 4, 5)]
            con = [ma(g, tuoi, tt, i) for i in range(6, 11) for tuoi in ("30-45", "20-30")]
            canh_sat[tt, g] = con
    out = {}
    for app in ("003", "005"):
        out[app] = []
        for tt in ("LAT", "AUMY", "IND"):
            for g in ("NAM", "NU"):
                khac = "NU" if g == "NAM" else "NAM"
                nhom = canh_sat[CS_CHO[tt], khac]
                phan = nhom[:5] if app == "003" else nhom[5:]
                for tx, cs in zip(tai_xe[app, tt, g], phan):
                    out[app].append((tt, g, kho[tx], kho[cs]))
    dung = [r[k]["ma"] for ds in out.values() for r in ({"a": x[2], "b": x[3]} for x in ds) for k in ("a", "b")]
    assert len(dung) == 120 == len(set(dung)), (len(dung), len(set(dung)))
    return out


def bien_the(app, ds):
    out = []
    token_dt, ref_dt = DT.bien_the(app)
    ten_app = DT.APPS[app]["ten"]
    for i, (tt, g, tx, cs) in enumerate(ds):
        nam_tx = g == "NAM"
        xung = "ma'am" if nam_tx else "sir"   # cảnh sát khác giới tài xế
        gioi_tx, gioi_cs = ("man", "woman") if nam_tx else ("woman", "man")
        lang = NGON_NGU[tt]
        v = {"name": f"{lang}_{tx['ma']}_{ma_bot(app, lang, tx['ma'])}", **BT.CHUNG}
        v["NGUOI_HOC"] = f"{ta_ngoai(tx['mo_ta'])}; {AO[(i + (5 if app == '005' else 0)) % len(AO)]}"
        v["NGUOI_CANHSAT"] = f"{ta_ngoai(cs['mo_ta'])}, a police officer, the hair neat" + (" and tied back" if gioi_cs == "woman" else "") + f"; {DONG_PHUC}"
        v["GIONG_HOC"] = (f"a warm, friendly {gioi_tx}'s voice around {'120–150' if nam_tx else '190–230'} Hz {GIONG_TX[tt]}, relaxed, livelier and prouder when talking about learning English; "
                          "a real person, not an actor")
        v["GIONG_CANHSAT"] = f"a clear, firm American {gioi_cs}'s voice around {'190–220' if gioi_cs == 'woman' else '110–135'} Hz, businesslike, softening into surprise at the end"
        v.pop("DAO_DT", None)
        v.update(token_dt)
        v["refs"] = {"NGUOI_HOC": tx["ma"], "NGUOI_CANHSAT": cs["ma"], **ref_dt}
        luot = BT.luot("Are you loaded or empty?", f"I'm loaded, {xung}.")
        for l in luot:
            l["text"] = l["text"].replace("ma'am", xung).replace("Talka AI", ten_app)
        v["LUOT"] = luot
        out.append(v)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    body = kich_ban()
    p = os.path.join(OUT, "KICH-BAN-XE-TAI-APP.txt")
    open(p, "w", encoding="utf-8", newline="\n").write(body)
    print("Đã ghi", p, len(body), "ký tự")
    for app, ds in chon().items():
        vs = bien_the(app, ds)
        assert len({v["name"] for v in vs}) == 30
        f = os.path.join(OUT, f"BIEN-THE-XE-TAI-{app}.json")
        json.dump(vs, open(f, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
        print("Đã ghi", f, len(vs), "biến thể")


if __name__ == "__main__":
    main()
