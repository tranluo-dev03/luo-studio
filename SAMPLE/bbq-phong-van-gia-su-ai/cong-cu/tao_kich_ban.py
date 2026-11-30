"""Sinh KICH-BAN-BBQ-PHONG-VAN.txt từ bảng góc máy + bảng cảnh (sửa một chỗ, chạy lại).
  .venv\\Scripts\\python.exe SAMPLE\\bbq-phong-van-gia-su-ai\\cong-cu\\tao_kich_ban.py"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "KICH-BAN-BBQ-PHONG-VAN.txt")

SAN = "soft overcast daylight in a back garden"
BEP = "soft cool daylight inside a modern open kitchen by a glass sliding door"
VP = "bright diffuse daylight from floor-to-ceiling office windows"
PV = "even soft office light in a small plain interview room"
TOI = "warm ceiling light in a home kitchen in the evening"
SANG = "soft morning daylight through sheer curtains in a home dining kitchen"

# góc: (mô tả tiếng Việt, ánh sáng, khung hình tiếng Anh, người có mặt)
ANG = {
 "A": ("góc A: vợ bế con, cầm đĩa thức ăn ở cửa kính trượt tiền cảnh trái; xa phía sau hai người đàn ông bên bếp nướng", SAN,
   "CAMERA ANGLE A, medium-wide vertical shot from just inside an open glass sliding door: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_NHA}}, stands in the left foreground from the thighs up, holding {{DAO_BE}} against the chest with one arm and {{DAO_DIA}} in the other hand; far behind on the lawn at the upper right, small, {{TEN_CHONG}} ({{NGUOI_CHONG}}) and {{TEN_BAN}} ({{NGUOI_BAN}}) stand beside {{DAO_BEP_NUONG}}.", ["HOC", "CHONG", "BAN"]),
 "B": ("góc B: hai người đàn ông bên bếp nướng, chồng trái cầm xẻng lật, bạn phải cầm chai", SAN,
   "CAMERA ANGLE B, medium shot in {{NEN_SAN}}: {{TEN_CHONG}} ({{NGUOI_CHONG}}) stands on the left from the knees up, a metal spatula in one hand over {{DAO_BEP_NUONG}} in the bottom foreground and a brown bottle in the other; {{TEN_BAN}} ({{NGUOI_BAN}}) stands on the right holding a brown bottle. The two men are turned slightly toward each other, three-quarters to the camera.", ["CHONG", "BAN"]),
 "C": ("góc C: cận vợ bế con trong bếp, mắt đỏ", BEP,
   "CAMERA ANGLE C, close medium shot in {{NEN_BEP}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_NHA}}, from the waist up, centred, cradling {{DAO_BE}} against the chest with both arms, eyes wet and red.", ["HOC"]),
 "D": ("góc D: vợ nghiêng người, quay lưng đi vào trong bếp", BEP,
   "CAMERA ANGLE D, medium shot from behind and slightly to the side in {{NEN_BEP}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_NHA}}, holds {{DAO_BE}} against the shoulder, long hair down the back, about to walk away from the glass door into the kitchen.", ["HOC"]),
 "E": ("góc E: phòng chờ, vợ mặc vest ngồi ghế bế con trên đùi", VP,
   "CAMERA ANGLE E, medium-wide shot in {{NEN_CHO}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}}, sits on a grey chair at the centre-left, torso and knees visible, {{DAO_BE}} sitting on the lap held with both hands.", ["HOC"]),
 "F": ("góc F: hàng ứng viên ngồi nhìn sang, cười mỉm", VP,
   "CAMERA ANGLE F, medium shot along a row of chairs in {{NEN_CHO}}: {{UNG_VIEN}}, sitting side by side, holding paper folders with blank covers, turning their eyes toward the left edge of the frame with small smirks.", []),
 "G": ("góc G: cận vợ ở ghế chờ, bế con, chỉnh vạt áo", VP,
   "CAMERA ANGLE G, close medium shot in {{NEN_CHO}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}}, from the waist up, holding {{DAO_BE}} on one arm, the free hand on the front edge of the jacket.", ["HOC"]),
 "H": ("góc H: phòng phỏng vấn nhìn ngang: vợ ngồi trái quay lưng, nhà tuyển dụng ngồi sau bàn bên phải", PV,
   "CAMERA ANGLE H, wide shot in {{NEN_PV}}: {{TEN_HOC}}, wearing {{DO_PHONG_VAN}}, sits on a chair on the left seen from behind, long hair down the back, face not visible; {{TEN_JEFA}} ({{NGUOI_JEFA}}) sits behind a light desk on the right facing the applicant, a clipboard with a blank page and a closed laptop on the desk.", ["HOC", "JEFA"]),
 "I": ("góc I: cận vợ qua vai nhà tuyển dụng, bế con", PV,
   "CAMERA ANGLE I, medium close shot over the interviewer's shoulder in {{NEN_PV}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}}, sits facing the camera, holding {{DAO_BE}} against the chest; at the bottom right edge only a dark sleeve, a hand and a clipboard of {{TEN_JEFA}}, out of focus.", ["HOC", "JEFA"]),
 "J": ("góc J: cận nhà tuyển dụng qua vai vợ", PV,
   "CAMERA ANGLE J, medium close shot over the applicant's shoulder in {{NEN_PV}}: {{TEN_JEFA}} ({{NGUOI_JEFA}}) sits behind the desk facing the camera, a clipboard under her hands; at the left edge only the dark blurred shoulder of {{TEN_HOC}}.", ["JEFA", "HOC"]),
 "K": ("góc K: cận hai tay rửa đĩa dưới vòi nước", TOI,
   "CAMERA ANGLE K, close-up looking down into a steel kitchen sink in {{NEN_BEP_TOI}}: the two hands of {{TEN_HOC}}, in {{DO_BEP}} sleeves, hold a white plate and a yellow-green sponge under running water, a stack of plates below. No face in the frame.", ["HOC"]),
 "L": ("góc L: chồng đứng ở khung cửa cầm cốc nước, vai vợ mép phải", TOI,
   "CAMERA ANGLE L, medium shot in {{NEN_BEP_TOI}}: {{TEN_CHONG}} ({{NGUOI_CHONG}}) stands in the doorway at the centre from the thighs up, a clear glass of water in one hand, the other hand in the pocket; at the right edge only the blurred shoulder and hair of {{TEN_HOC}} in {{DO_BEP}}.", ["CHONG", "HOC"]),
 "M": ("góc M: vợ rửa bát tiền cảnh, chồng mờ phía sau ở cửa", TOI,
   "CAMERA ANGLE M, medium shot in {{NEN_BEP_TOI}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_BEP}}, stands at the sink in side view facing left, washing a plate, eyes down; behind on the right, in soft focus, {{TEN_CHONG}} stands in the doorway.", ["HOC", "CHONG"]),
 "N": ("góc N: toàn cảnh bếp: vợ ở bồn rửa, chồng gần cửa, em bé trong xe đẩy tiền cảnh", TOI,
   "CAMERA ANGLE N, wide shot in {{NEN_BEP_TOI}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_BEP}}, stands at the sink on the left washing a plate; {{TEN_CHONG}} ({{NGUOI_CHONG}}) stands just behind, near the open doorway on the right, holding a glass of water; in the foreground {{DAO_XEDAY}} with {{DAO_BE}} sitting in it.", ["HOC", "CHONG"]),
 "O": ("góc O: bàn ăn tròn: vợ bế con bên trái, người phụ nữ lớn tuổi bên phải cầm cốc", SANG,
   "CAMERA ANGLE O, medium-wide shot in {{NEN_BAN_AN}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_NHA}}, sits on the left of a round table holding {{DAO_BE}}; {{TEN_CHI}} ({{NGUOI_CHI}}) sits on the right holding a white mug; a blank sheet of paper held by a magnet on the fridge behind them.", ["HOC", "CHI"]),
 "P": ("góc P: cận vợ bế con ở bàn, tay người kia mép phải", SANG,
   "CAMERA ANGLE P, medium close shot over the older woman's shoulder in {{NEN_BAN_AN}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_NHA}}, sits facing the camera holding {{DAO_BE}} on the chest; a white mug and the blurred hand of {{TEN_CHI}} in the bottom right corner.", ["HOC", "CHI"]),
 "Q": ("góc Q: cận người phụ nữ lớn tuổi qua vai vợ", SANG,
   "CAMERA ANGLE Q, medium close shot over the young mother's shoulder in {{NEN_BAN_AN}}: {{TEN_CHI}} ({{NGUOI_CHI}}) sits at the table facing the camera, both hands near a white mug; at the left edge only the blurred hair of {{TEN_HOC}} and the baby's head.", ["CHI", "HOC"]),
 "R": ("góc R: như góc Q, người phụ nữ lớn tuổi giơ điện thoại", SANG,
   "CAMERA ANGLE R, medium close shot over the young mother's shoulder in {{NEN_BAN_AN}}: {{TEN_CHI}} ({{NGUOI_CHI}}) sits at the table facing the camera, holding {{DAO_DIEN_THOAI}} at chest height with the screen toward the camera, a white mug in front; at the left edge only the blurred hair of {{TEN_HOC}} and the baby's head.", ["CHI", "HOC"]),
}


def S(g, w, start, eye, vn, cuoi, act, lang="Mexican Spanish", **kw):
    """góc, người nói (None = không lời), "moi" | "noi" | số cảnh (Khung đầu từ cảnh), hướng nhìn EN, diễn biến VN, khung cuối VN, hành động EN."""
    return dict(g=g, w=w, start=start, eye=eye, dien=vn, cuoi=cuoi, act=act, lang=lang, **kw)


HUSB = "the husband looks at his friend on the right; the friend looks back at him; never into the lens"
DOOR = "the husband looks at his wife toward the right edge, never into the lens"
TOWIFE = "the older woman looks at the young mother toward the left edge, never into the lens"
TOCHI = "the young mother looks at the older woman off to the right, never into the lens"
TOJEFA = "the applicant looks at the interviewer just past the camera to the right, never into the lens"
TOHOC = "the interviewer looks at the applicant, never into the lens"
JCAN = "the interviewer looks at the applicant just past the camera to the left, never into the lens"

SC = [
 S("A", None, "moi", "the young mother looks out at the two men on the lawn, then down at the baby", "Vợ bế con, cầm đĩa ra cửa, hôn đầu con.", "Vợ hôn đầu con, đứng ở cửa.", "she bends her head and kisses the baby's head while the two men far behind keep grilling", keep=1.5),
 S("B", "CHONG", "moi", HUSB, "Chồng vừa lật thịt vừa kể xấu vợ với bạn.", "Chồng cầm xẻng trên bếp, bạn cầm chai.", "he flips one patty with the spatula while his friend raises the bottle to drink"),
 S("B", "CHONG", "noi", HUSB, "Chồng tiếp tục chê, bạn mỉm cười.", "Chồng cầm xẻng, bạn cười mỉm.", "he shrugs very slightly while his friend lowers the bottle and smirks"),
 S("B", "CHONG", "noi", HUSB, "Chồng buông câu hối hận, bạn cười.", "Chồng nhìn bạn, bạn cười; miệng khép.", "he points the spatula down at the grill and shakes his head once"),
 S("C", None, "moi", "the young mother looks off to the right with a hurt look, then down at the baby", "Cận vợ mắt ngấn nước, cúi hôn con.", "Vợ áp môi lên đầu con, mắt nhắm.", "her eyes fill with tears, her chin trembles, then she lowers her face and presses her lips to the baby's head", keep=3),
 S("D", None, "moi", "the young mother looks down at the baby", "Vợ ôm con quay đi vào trong.", "Vợ quay lưng, đi vào bếp.", "she turns away from the glass door and takes two slow steps into the kitchen, holding the baby close", keep=2.5),
 S("E", None, "moi", "the young mother glances sideways toward the right edge, uneasy", "Vợ ngồi chờ phỏng vấn, liếc sang bên, lo lắng.", "Vợ ngồi yên, bế con, mắt lo.", "she shifts the baby gently on her lap and glances sideways", keep=2.5, trans="chớp đen 0.4"),
 S("F", None, "moi", "the candidates look toward the left edge, never into the lens", "Các ứng viên liếc sang, cười mỉm kín đáo.", "Các ứng viên cười mỉm nhìn sang trái.", "the woman in grey leans toward her neighbour and hides a smirk behind one raised finger; the man looks across and smirks", keep=2.5),
 S("G", None, "moi", "the young mother looks down, then closes her eyes", "Vợ chỉnh áo, nhắm mắt hít thở lấy bình tĩnh.", "Vợ mở mắt nhìn xuống, bế con.", "she straightens the front of her jacket, closes her eyes and takes one slow deep breath", keep=2.5),
 S("H", "JEFA", "moi", TOHOC, "Nhà tuyển dụng trấn an, khen hồ sơ.", "Nhà tuyển dụng đặt tay trên bàn, cười.", "she touches the side of her glasses once and smiles", trans="chớp trắng 0.3"),
 S("H", "JEFA", "noi", TOHOC, "Nhà tuyển dụng khẳng định đúng người cần tìm.", "Nhà tuyển dụng cười ấm áp.", "she nods once with a warm smile, hands folded over the clipboard"),
 S("H", "JEFA", "noi", TOHOC, "Nhà tuyển dụng đổi sang tiếng Anh hỏi điểm mạnh.", "Nhà tuyển dụng nhìn vợ chờ trả lời.", "she picks up the pen over the clipboard and looks up expectantly", lang="English (clear American-accented English)"),
 S("I", "HOC", "moi", TOJEFA, "Vợ ấp úng, đặt tay lên lưng con, tắc giữa câu.", "Vợ tay đặt trên lưng con, mặt bối rối.", "she lays her free hand on the baby's back, hesitates, her eyes drop, and she breaks off mid-sentence", lang="halting Spanish, starting with the English word 'My'"),
 S("J", "JEFA", "moi", JCAN, "Nhà tuyển dụng giơ tay trấn an.", "Tay trên bảng kẹp, mặt thân thiện.", "she raises one open palm calmingly, then rests it on the clipboard"),
 S("J", "JEFA", "noi", JCAN, "Nhà tuyển dụng hẹn vòng sau với tổng giám đốc.", "Nhà tuyển dụng mỉm cười, tay trên bàn.", "she makes one small explaining gesture with her hand, then rests it"),
 S("I", None, 13, "the applicant looks at the interviewer just past the camera to the right", "Vợ mỉm cười gượng, mắt ngấn nước.", "Vợ cười gượng, bế con.", "she presses her lips into a shaky hopeful smile while her eyes glisten", keep=2),
 S("K", None, "moi", "no face in the frame", "Hai tay cọ đĩa dưới vòi nước.", "Hai tay giữ đĩa dưới nước.", "the hands scrub the plate in slow circles under the running water", keep=2, trans="chớp đen 0.4"),
 S("L", "CHONG", "moi", DOOR, "Chồng đứng cửa hỏi mỉa.", "Chồng cầm cốc, nhếch mép.", "he leans a little against the door frame, the glass in his hand, and smirks"),
 S("M", "HOC", "moi", "the young mother looks down at the plate while speaking, never into the lens", "Vợ vẫn rửa bát, đáp nhỏ.", "Vợ cúi nhìn đĩa, tay cầm miếng rửa.", "she keeps scrubbing the plate without turning round"),
 S("L", "CHONG", 18, DOOR, "Chồng hỏi vặn đầy chế giễu.", "Chồng nghiêng người tới, cười khẩy.", "he leans forward a little with a mocking smile, the glass in his hand"),
 S("N", "CHONG", "moi", "the husband looks at his wife; the wife looks down at the sink; never into the lens", "Chồng bảo vợ lo rửa bát, vợ cúi mặt.", "Chồng đứng sau, vợ cúi rửa bát.", "he waves the glass dismissively toward the sink while she keeps washing, head bowed"),
 S("N", None, "noi", "the young mother looks down at the sink", "Chồng quay lưng đi ra cửa, vợ vẫn rửa bát.", "Cửa trống phía sau, vợ cúi rửa bát, em bé trong xe đẩy.", "the husband turns and walks out through the doorway; the wife keeps washing the same plate slowly", keep=2.5),
 S("O", "CHI", "moi", TOWIFE, "Người phụ nữ hỏi tờ giấy trên tủ lạnh, hất cằm về phía tủ.", "Hai người ngồi ở bàn, chị cầm cốc.", "she tips her chin toward the fridge behind them, both hands on the mug", trans="chớp trắng 0.3"),
 S("P", "HOC", "moi", TOCHI, "Vợ buồn bã giải thích.", "Vợ bế con, mắt buồn.", "her eyebrows pull together and she gives a small helpless shake of the head"),
 S("Q", "CHI", "moi", TOWIFE, "Chị hỏi thẳng: bỏ cuộc rồi sao.", "Chị nhìn vợ, nhướng mày.", "she tilts her head and raises her eyebrows"),
 S("Q", "CHI", "noi", TOWIFE, "Chị lấy điện thoại giơ ra giới thiệu app.", "Chị giơ điện thoại trước ngực.", "she takes {{DAO_DIEN_THOAI}} from beside the mug and holds it up at chest height, the screen toward the camera"),
 S("P", "HOC", 24, TOCHI, "Vợ ngơ ngác hỏi lại tên app.", "Vợ nhíu mày nhìn sang phải.", "she frowns, puzzled"),
 S("R", "CHI", "moi", TOWIFE, "Chị giải thích: luyện bằng hội thoại thật.", "Chị cầm điện thoại, cười.", "she holds {{DAO_DIEN_THOAI}} at chest height and taps its edge once"),
 S("P", "HOC", 24, TOCHI, "Vợ hỏi lại, bắt đầu hi vọng.", "Vợ mở to mắt hi vọng.", "her eyes widen a little with hope"),
 S("R", "CHI", 28, TOWIFE, "Chị dặn mang theo hôm phỏng vấn.", "Chị đưa điện thoại về phía vợ, cười.", "she holds {{DAO_DIEN_THOAI}} and slides it across the table toward the young mother with an encouraging smile"),
]

HEAD = """[HAU KY]:
loai: bbq-phong-van-gia-su-ai

[GHI CHU]:
Thể loại "BBQ nói xấu + phỏng vấn + gia sư AI" theo video mẫu LangLearn 118 s. Người thật, tiếng Tây Ban Nha xen tiếng Anh.
PHẦN 1 cảnh thường {N} cảnh ({M} không lời); PHẦN 2 ghép 2 lớp: người học toàn khung + robot gia sư AI ô ngang phía trên.
Outro cửa hàng ứng dụng KHÔNG gen (Thương hiệu của dự án). Kịch bản sinh bằng cong-cu/tao_kich_ban.py.

===== PHAN 1: BBQ - PHONG VAN - BEP - BAN AN =====

[STYLE LOCK]:
Vertical 9:16 photorealistic video, real people, natural phone-camera realism with a steady camera, realistic skin and fabric detail. No text, letters, logos or captions anywhere.

[CHAR LOCK]:
Every person keeps the same face, hair, skin tone and age in every clip. Only the clip's speaker moves the lips, in sync with the words; everyone else keeps the mouth closed. Nobody looks into the lens. {{TEN_HOC}}: VOICE {{GIONG_HOC}}. {{TEN_CHONG}}: VOICE {{GIONG_CHONG}}. {{TEN_JEFA}}: VOICE {{GIONG_JEFA}}. {{TEN_CHI}}: VOICE {{GIONG_CHI}}.

[SET LOCK]:
Each clip keeps the place, light and props of its start frame; the background stays still.

[VIDEO SUFFIX]:
Natural conversational delivery like real people caught on camera, about 3 words per second (short lines up to 5); the line starts right away. Clean voice, no music. 9:16.

[NEGATIVE]:
text, captions, subtitles, logos, readable signs or screens; camera cuts, zoom or shake; extra people; two voices; face, hair or outfit changing; extra fingers; the baby vanishing or changing; background music; robotic or slow speech.
"""

IMG = "Generate exactly one still image now, vertical 9:16, photorealistic, {light}. {body} EYE LINE: {eye}. Mouths closed. No text, no logos, no lettering anywhere. Output only the image."


def who_line(people):
    if not people:
        return "Only the seated job candidates are in this clip."
    return "Only " + " and ".join("{{TEN_%s}}" % k for k in people) + (" is" if len(people) == 1 else " are") + " in this clip; nobody else appears."


def scene(i, s):
    n = i + 1
    vn, light, body, people = ANG[s["g"]]
    mute = s["w"] is None
    noi = s["start"] == "noi"
    a, b = i * 4, i * 4 + 5
    L = [f"CẢNH {n} ({a // 60}:{a % 60:02d}–{b // 60}:{b % 60:02d}): Lượt {n}" + (" (không lời)" if mute else "")]
    L.append(f"Bối cảnh: {vn}; không có chữ." + (" Nối từ khung cuối cảnh trước." if noi else ""))
    L.append(f"Voice: {{{{LUOT_{n}}}}}" if mute else f"Voice: (chỉ một người trong clip này) {{{{LUOT_{n}}}}}")
    L.append("Khung đầu: Chính là khung cuối của cảnh trước." if noi else f"Khung đầu: ảnh theo góc {s['g']}; miệng mọi người khép.")
    L.append(f"Khung cuối: {s['cuoi']}")
    L.append(f"Hướng nhìn: {s['eye']}.")
    L.append(f"Diễn biến: {s['dien']}")
    if s["start"] == "moi":
        L.append("Prompt ảnh: " + IMG.format(light=light, body=body, eye=s["eye"]))
    start = ("Start exactly from the provided start frame (the last frame of the previous clip) and continue with no cut or reset."
             if noi else "Start exactly from the start-frame image and keep its camera angle.")
    lock = "CAMERA LOCK: locked-off camera for the whole clip: no pan, no zoom, no reframing."
    if mute:
        L.append(f"Prompt video: STYLE LOCK, SET LOCK. {start} {who_line(people)} {lock} CHAR LOCK. {{{{LUOT_{n}}}}} EYE LINE: {s['eye']}. "
                 f"ACTION, from the first frame to the last: {s['act']}. Mouths closed. Only quiet natural sound of the place, no music. VIDEO SUFFIX.")
        L.append("Audio: Không lời. Chỉ tiếng động tự nhiên; không nhạc.")
        L.append("Negative prompt: text; camera movement; anyone moving the lips as if forming words; music.")
    else:
        L.append(f"Prompt video: STYLE LOCK, SET LOCK. {start} {who_line(people)} {lock} CHAR LOCK. In this clip: {{{{LUOT_{n}}}}} Only that character speaks, with lip-sync. "
                 f"LANGUAGE of this line: {s['lang']}. EYE LINE for the whole clip: {s['eye']}. ACTION, done WHILE the line is spoken: {s['act']}. "
                 f"After the line everyone stays still until the end. VIDEO SUFFIX.")
        L.append("Audio: Chỉ giọng của một nhân vật, rõ, gần. Không nhạc.")
        L.append("Negative prompt: two voices; a silent character moving the mouth; text; camera movement.")
    if isinstance(s["start"], int):
        L.append(f"Khung đầu từ cảnh: {s['start']}")
    if s.get("trans"):
        L.append(f"Chuyển cảnh: {s['trans']}")
    if s.get("keep"):
        L.append(f"Cắt còn: {s['keep']}")
    return "\n".join(L)


PART2 = """
===== PHAN 2: GOI GIA SU AI (GHEP 2 LOP) | vao: nhoe 0.5 =====

[GHEP HAI LOP]:
nen: HOC
khung DAY: 0.056, 0.033, 0.888, 0.277
bo goc: 0.03
vien: #FFFFFF
noi: lien
nghe: moi canh

[STYLE LOCK]:
Vertical short-form social video look, soft bright indoor daylight, crisp focus on the face, realistic skin and fabric detail. No text, captions, logos, icons or watermarks anywhere.

[NHAN VAT HOC]:
{{TEN_HOC}}: {{NGUOI_HOC}}, wearing {{DO_NHA}}. She sits alone at a light stone kitchen table, facing the camera straight on, framed from the waist up, forearms resting on the table, one hand around a white mug. Her head is centred; the top of her hair is about 35% down from the top edge; the upper third shows only calm background. Behind her: {{NEN_HOC}}. The camera is fixed and never moves. She looks into the lens while speaking. VOICE: {{GIONG_HOC}}, the same in every clip.

[NGHE HOC]:
{{TEN_HOC}} listens: friendly attentive face with a soft closed smile, eyes on the lens, slow blinks, forearms resting on the table. The lips stay gently pressed together the whole clip; the head stays mostly still.

[NHAN VAT DAY]:
{{TEN_DAY}}: {{NGUOI_DAY}}. Wide landscape frame: head and shoulders centred, facing the camera. Behind it: {{NEN_DAY}}. The camera is locked. While speaking its lips open and move naturally with every word. VOICE: {{GIONG_DAY}}, the same in every clip.

[NGHE DAY]:
{{TEN_DAY}} listens calmly with a gentle closed smile, slow blinks, the head still. The lips stay gently pressed together the whole clip.

[VIDEO SUFFIX]:
Natural conversational Mexican Spanish (English phrases in clear English), about 3 words per second, short lines up to 5; the line starts right away. Clean voice only, no music.

[NEGATIVE]:
text, captions, subtitles, logos, icons, watermark; phone interface; camera cuts, zoom, shake; a second person in the frame; face or outfit change; extra fingers; background music; robotic or slow speech
"""


def main():
    for i, s in enumerate(SC):
        if isinstance(s["start"], int):
            src = SC[s["start"] - 1]
            assert src["g"] == s["g"] and src["start"] == "moi", f"cảnh {i + 1}: khung đầu từ cảnh {s['start']} sai góc"
        if s["start"] == "noi":
            assert SC[i - 1]["g"] == s["g"], f"cảnh {i + 1}: nối khung cuối nhưng khác góc"
    mute = sum(s["w"] is None for s in SC)
    head = HEAD.replace("{N}", str(len(SC))).replace("{M}", str(mute))
    open(OUT, "w", encoding="utf-8").write("\n\n".join([head] + [scene(i, s) for i, s in enumerate(SC)]) + "\n" + PART2)
    print("Đã ghi", os.path.normpath(OUT), len(SC), "cảnh phần 1,", mute, "không lời")


if __name__ == "__main__":
    main()
