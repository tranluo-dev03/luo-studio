"""Sinh KICH-BAN-BBQ-PHONG-VAN.txt từ bảng góc máy + bảng cảnh (sửa một chỗ, chạy lại).
  .venv\\Scripts\\python.exe SAMPLE\\bbq-phong-van-gia-su-ai\\cong-cu\\tao_kich_ban.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "_chung")))
import man_hinh_dt as DT  # noqa: E402  kỹ năng chung: giơ điện thoại có màn hình app (sổ tay 6c)
OUT = os.path.join(HERE, "..", "KICH-BAN-BBQ-PHONG-VAN.txt")

SAN = "soft overcast daylight in a back garden"
BEP = "soft cool daylight inside a modern open kitchen by a glass sliding door"
VP = "bright diffuse daylight from floor-to-ceiling office windows"
PV = "even soft office light in a small plain interview room"
TOI = "warm ceiling light in a home kitchen in the evening"
SANG = "soft morning daylight through sheer curtains in a home dining kitchen"
CUOI = "warm late-afternoon light inside a home"
CHI_ANH_MAT = "The reference photos give only the face, hair, skin tone and build; the clothes are exactly as written here."
GOC_DT = "R"   # góc máy có điện thoại hiện màn hình app
PHAT_AM = "pronouncing the app name in this line as {{PHAT_AM}}, exactly once; "

# góc: (mô tả tiếng Việt, ánh sáng, khung hình tiếng Anh, người có mặt)
ANG = {
 "A": ("góc A: vợ bế con, cầm đĩa thức ăn ở cửa kính trượt tiền cảnh trái; xa phía sau hai người đàn ông bên bếp nướng", SAN,
   "CAMERA ANGLE A, medium-wide vertical shot from just inside an open glass sliding door: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_NHA}}, stands in the left foreground from the thighs up, holding {{DAO_BE}} against the chest with one arm and {{DAO_DIA}} in the other hand; far behind on the lawn at the upper right, small, {{TEN_CHONG}} ({{NGUOI_CHONG}}) and {{TEN_BAN}} ({{NGUOI_BAN}}) stand beside {{DAO_BEP_NUONG}}.", ["HOC", "CHONG", "BAN"]),
 "B": ("góc B: hai người đàn ông bên bếp nướng, chồng trái cầm xẻng lật, bạn phải cầm chai", SAN,
   "CAMERA ANGLE B, medium shot in {{NEN_SAN}}: {{TEN_CHONG}} ({{NGUOI_CHONG}}) stands on the left from the knees up, a metal spatula in one hand over {{DAO_BEP_NUONG}} in the bottom foreground and a brown bottle in the other; {{TEN_BAN}} ({{NGUOI_BAN}}) stands on the right holding a brown bottle. The two men are turned slightly toward each other, three-quarters to the camera.", ["CHONG", "BAN"]),
 "C": ("góc C: cận vợ bế con trong bếp, mắt đỏ", BEP,
   "CAMERA ANGLE C, close medium shot in {{NEN_BEP}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_NHA}}, from the waist up, centred, cradling {{DAO_BE}} against the chest with both arms, eyes wet and red.", ["HOC"]),
 "E": ("góc E: phòng chờ, vợ mặc vest bế con ngồi giữa các ứng viên", VP,
   "CAMERA ANGLE E, medium-wide shot in {{NEN_CHO}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}}, sits on a grey chair in the middle of one row of chairs, torso and knees visible, {{DAO_BE}} sitting on the lap held with both hands. The other job candidates sit in the same row close on both sides of her, partly cut by the frame edges: a young man in a navy blue suit and a woman in a grey blazer on the left, a woman in a light-blue suit on the right, each holding a paper folder with a blank cover.", ["HOC"]),
 "F": ("góc F: hàng ứng viên ngồi nhìn sang, cười mỉm", VP,
   "CAMERA ANGLE F, medium shot along a row of chairs in {{NEN_CHO}}: {{UNG_VIEN}}, sitting side by side, holding paper folders with blank covers, turning their eyes toward the left edge of the frame with small smirks.", []),
 "G": ("góc G: cận vợ ở ghế chờ, bế con, chỉnh vạt áo", VP,
   "CAMERA ANGLE G, close medium shot in {{NEN_CHO}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}}, from the waist up, holding {{DAO_BE}} on one arm, the free hand on the front edge of the jacket.", ["HOC"]),
 "H": ("góc H: phòng phỏng vấn nhìn ngang: vợ bế con ngồi trái quay lưng, nhà tuyển dụng ngồi sau bàn bên phải", PV,
   "CAMERA ANGLE H, wide shot in {{NEN_PV}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}}, sits on a chair on the left seen from behind and slightly to the side, holding {{DAO_BE}} asleep against her chest, the baby's head, back and legs clearly visible past her arm and shoulder; {{TEN_JEFA}} ({{NGUOI_JEFA}}) sits behind a light wooden desk with metal legs on the right facing the applicant, a clipboard with a blank page and a closed dark laptop on the desk.", ["HOC", "JEFA"]),
 "I": ("góc I: vợ bế con qua vai nhà tuyển dụng, cái bàn gỗ ở giữa", PV,
   "CAMERA ANGLE I, medium shot over the interviewer's shoulder in {{NEN_PV}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}}, sits facing the camera on the far side of the desk, holding {{DAO_BE}} against the chest, visible from the waist up. Between her and the camera, across the whole lower third of the frame, stands the same light wooden desk as in the reference frame of this room, its flat top clearly visible with a closed dark laptop and a clipboard on it; her legs are hidden behind the desk. At the bottom right edge only the blurred shoulder, black blazer sleeve and hand of {{TEN_JEFA}}, sitting on the near side of the desk with the hand resting on the desktop.", ["HOC", "JEFA"]),
 "J": ("góc J: cận nhà tuyển dụng qua vai vợ", PV,
   "CAMERA ANGLE J, medium close shot over the applicant's shoulder in {{NEN_PV}}: {{TEN_JEFA}} ({{NGUOI_JEFA}}) sits behind the desk facing the camera, a clipboard under her hands; at the left edge only the blurred shoulder of {{TEN_HOC}} in the navy blue jacket of {{DO_PHONG_VAN}}.", ["JEFA", "HOC"]),
 "K": ("góc K: cận hai tay rửa đĩa dưới vòi nước", TOI,
   "CAMERA ANGLE K, close-up looking down into a steel kitchen sink in {{NEN_BEP_TOI}}: the two hands of {{TEN_HOC}}, in {{DO_BEP}} sleeves, hold a white plate and a yellow-green sponge under running water, a stack of plates below. No face in the frame.", ["HOC"]),
 "N": ("góc N: vợ rửa bát bên trái, chồng đứng sau ở khung cửa, em bé nằm xe đẩy tiền cảnh", TOI,
   "CAMERA ANGLE N, medium-wide shot in {{NEN_BEP_TOI}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_BEP}}, stands at the sink in the left half in side view facing left, washing a soapy white plate, eyes down; {{TEN_CHONG}} ({{NGUOI_CHONG}}) stands just behind her to the right, in the open doorway, holding a clear glass of water; in the bottom right foreground {{DAO_XEDAY}} with {{DAO_BE}} lying in it, drowsy with heavy sleepy eyes.", ["HOC", "CHONG"]),
 "O": ("góc O: bàn ăn tròn: vợ bế con bên trái, người phụ nữ lớn tuổi bên phải cầm cốc", SANG,
   "CAMERA ANGLE O, medium-wide shot in {{NEN_BAN_AN}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_NHA}}, sits on the left of a round table holding {{DAO_BE}}; {{TEN_CHI}} ({{NGUOI_CHI}}) sits on the right holding a white mug; a blank sheet of paper held by a magnet on the fridge behind them.", ["HOC", "CHI"]),
 "P": ("góc P: cận vợ bế con ở bàn, tay người kia mép phải", SANG,
   "CAMERA ANGLE P, medium close shot over the older woman's shoulder in {{NEN_BAN_AN}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_NHA}}, sits facing the camera holding {{DAO_BE}} on the chest; a white mug and the blurred hand of {{TEN_CHI}} in the bottom right corner.", ["HOC", "CHI"]),
 "Q": ("góc Q: cận người phụ nữ lớn tuổi qua vai vợ", SANG,
   "CAMERA ANGLE Q, medium close shot over the young mother's shoulder in {{NEN_BAN_AN}}: {{TEN_CHI}} ({{NGUOI_CHI}}) sits at the table facing the camera, both hands near a white mug; at the left edge only the blurred hair and shoulder of {{TEN_HOC}}, wearing {{DO_NHA}}, and the baby's head.", ["CHI", "HOC"]),
 "R": ("góc R: góc mới cận vừa qua vai vợ, người phụ nữ lớn tuổi cầm sẵn điện thoại DỌC cạnh mặt, màn hình hiện app Talka AI", SANG,
   "NEW CAMERA ANGLE, much closer than the layout reference: a medium close shot over the young mother's shoulder in {{NEN_BAN_AN}}. {{TEN_CHI}} ({{NGUOI_CHI}}) sits at the table facing the camera, head and shoulders in the right half of the frame, the top of the head at about 14% from the top edge, a warm confident look, the face fully visible. Her hand holds {{DAO_DIENTHOAI}} upright near the camera on the left side of the frame, beside her face and not covering it: the phone is about one third of the frame width, its top at about 24% and its bottom no lower than 58% from the top edge, fully visible, the fingers only on its sides. " + DT.MAN_HINH + " At the bottom left corner, out of focus and lower than 70% from the top edge: the hair and shoulder of {{TEN_HOC}}, wearing {{DO_NHA}}, and the baby's head. A white mug on the table at the bottom right.", ["CHI", "HOC"]),
 # ---- phần 3 (kết quả)
 "V": ("góc V: phòng chờ, vợ mặc vest bế con, cầm điện thoại", VP,
   "CAMERA ANGLE V, close medium shot in {{NEN_CHO}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}}, from the waist up, holding {{DAO_BE}} asleep on one arm; in her other hand a smartphone held low in front of her chest with its screen facing her, only the back of the phone visible to the camera.", ["HOC"]),
 "W": ("góc W: giám đốc sau bàn, nhìn qua vai trái mẹ; mẹ ngồi đối diện quay mặt vào giám đốc, em bé trong tay mẹ", PV,
   "CAMERA ANGLE W, medium close shot over the applicant's shoulder in {{NEN_PV}}: {{TEN_GD}} ({{NGUOI_GD}}) sits behind a light wooden desk with metal legs facing the camera, a pen in one hand over a clipboard with a blank page; in the left foreground, seen from behind her left shoulder, sits {{TEN_HOC}} in the navy blue jacket of {{DO_PHONG_VAN}}: only the back of her head with the ponytail, her shoulder and her arm are visible, out of focus, and {{DAO_BE}} held against her chest shows past her shoulder. She sits squarely facing the desk and the director, directly opposite him, her chest and knees pointing straight at him, in exactly the same seating pose and chair position as in the reference frame of this room; she is NOT turned sideways and her face is not toward the camera.", ["GD", "HOC"]),
 "X": ("góc X: vợ bế con qua vai giám đốc, cái bàn gỗ ở giữa", PV,
   "CAMERA ANGLE X, medium shot over the director's shoulder in {{NEN_PV}}: {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}}, sits upright facing the camera on the far side of the desk, holding {{DAO_BE}} against the chest, visible from the waist up. Between her and the camera, across the lower third of the frame, stands the same light wooden desk as in the reference frame of this room; her legs are hidden behind it. At the bottom right edge only the blurred shoulder, charcoal grey suit sleeve and hand of {{TEN_GD}}.", ["HOC", "GD"]),
 "Y": ("góc Y: cận mặt mẹ, cùng hướng máy và phòng với góc X (cảnh 3, 4), em bé ở mép dưới", PV,
   "NEW CAMERA ANGLE, much closer than the layout reference but with the same camera direction, the same room and the same light: a close-up in {{NEN_PV}}. {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}}, head and shoulders filling the frame, facing the camera, the head of {{DAO_BE}} at the bottom edge against her chest, the beige wall behind her. Her eyes shine and glisten with joy and a soft bright smile lifts her cheeks; her face is relaxed and happy, NOT crying, no frown, no wrinkled brow.", ["HOC"]),
 "S": ("góc S: trong nhà, chồng và bạn chồng ngồi ghế nói chuyện", CUOI,
   "CAMERA ANGLE S, medium-wide shot in {{NEN_CUOI}}: {{TEN_CHONG}} ({{NGUOI_CHONG}}) sits on a chair at the centre turned three-quarters to the right, a glass of water in his hand; {{TEN_BAN}} ({{NGUOI_BAN}}) sits on another chair on the right turned toward him, a cup in his hand; a small low table between them; behind them a clear walkway along the back wall with an open doorway at its left end.", ["CHONG", "BAN"]),
 "U": ("góc U: cận vợ bế con trong cùng phòng, nhìn ống kính", CUOI,
   "NEW CAMERA ANGLE, much closer than the layout reference: a close medium shot in the same room as the reference, same wall and light; the two seated men are NOT in this shot. {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}}, from the chest up, centred, facing the camera, holding {{DAO_BE}} asleep on the chest, a warm confident smile.", ["HOC"]),
}


def S(g, w, start, eye, vn, cuoi, act, lang="Mexican Spanish", **kw):
    """góc, người nói (None = không lời), "moi" | "noi" | số cảnh (Khung đầu từ cảnh), hướng nhìn EN, diễn biến VN, khung cuối VN, hành động EN."""
    return dict(g=g, w=w, start=start, eye=eye, dien=vn, cuoi=cuoi, act=act, lang=lang, **kw)


HUSB = "the husband looks at his friend on the right; the friend looks back at him; never into the lens"
SAU = "the husband looks at his wife; the wife looks down at the sink; never into the lens"
BEP3 = "Only {{TEN_HOC}}, {{TEN_CHONG}} and the baby in the stroller are in this clip; nobody else appears."
AI_KE = "Only {{TEN_HOC}} with the baby and the seated job candidates beside her are in this clip."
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
 S("C", None, "noi", "the young mother looks down at the baby", "Vợ ngẩng mặt, ôm con quay đi vào trong.", "Vợ quay lưng, đi vào bếp.", "from exactly this pose she lifts her face from the baby's head, turns away from the glass door and takes two slow steps into the kitchen, holding the baby close", keep=2.5),
 S("E", None, "moi", "the young mother looks down and sideways, unsure; the candidates beside her look at her", "Vợ ngồi giữa các ứng viên, mất tự tin; người xung quanh liếc nhìn.", "Vợ cúi mắt bế con, các ứng viên liếc sang.", "two things happen at the same time: the young mother, unsure of herself, shifts the baby gently on her lap, lowers her eyes and glances sideways; the candidates sitting beside her turn only their eyes toward her in quick sideways glances", keep=2.5, trans="chớp đen 0.4", who=AI_KE),
 S("E", None, "noi", "the candidates look at the young mother; the young mother looks down; never into the lens", "Cảnh 7 tiếp tục: các ứng viên cười khinh bỉ nhìn mẹ, mẹ cúi mắt ngồi yên.", "Cả hàng nhìn mẹ, mẹ vẫn cúi mắt.", "from exactly this frame, with the camera still: the woman in grey beside the young mother leans toward her neighbour and hides a scornful smirk behind one raised finger, the man in the navy suit looks at the young mother and smirks, while the young mother keeps her eyes lowered, holds the baby and stays still", keep=3, who=AI_KE),
 S("G", None, "moi", "the young mother looks down, then closes her eyes", "Vợ chỉnh áo, nhắm mắt hít thở lấy bình tĩnh.", "Vợ mở mắt nhìn xuống, bế con.", "she straightens the front of her jacket, closes her eyes and takes one slow deep breath", keep=2.5),
 S("H", "JEFA", "moi", TOHOC, "Nhà tuyển dụng trấn an, khen hồ sơ; vợ bế con ngồi yên.", "Nhà tuyển dụng đặt tay trên bàn, cười.", "the interviewer opens one hand over the clipboard and smiles", trans="chớp trắng 0.3", yen=True),
 S("H", "JEFA", "noi", TOHOC, "Nhà tuyển dụng khẳng định đúng người cần tìm; vợ bế con ngồi yên.", "Nhà tuyển dụng cười ấm áp.", "the interviewer gives one warm smile, hands folded over the clipboard", yen=True),
 S("H", "JEFA", "noi", TOHOC, "Nhà tuyển dụng đổi sang tiếng Anh hỏi điểm mạnh.", "Nhà tuyển dụng nhìn vợ chờ trả lời.", "the interviewer picks up the pen over the clipboard and looks up expectantly", lang="English (clear American-accented English)", yen=True),
 S("I", "HOC", "moi", TOJEFA, "Vợ ấp úng, đặt tay lên lưng con, tắc giữa câu.", "Vợ tay đặt trên lưng con, mặt bối rối.", "she lays her free hand on the baby's back, hesitates, her eyes drop, and she breaks off mid-sentence", lang="halting Spanish, starting with the English word 'My'", layout=10),
 S("J", "JEFA", "moi", JCAN, "Nhà tuyển dụng giơ tay trấn an.", "Tay trên bảng kẹp, mặt thân thiện.", "she raises one open palm calmingly, then rests it on the clipboard"),
 S("J", "JEFA", "noi", JCAN, "Nhà tuyển dụng hẹn vòng sau với tổng giám đốc.", "Nhà tuyển dụng mỉm cười, tay trên bàn.", "she makes one small explaining gesture with her hand, then rests it"),
 S("I", None, 13, "the applicant looks at the interviewer just past the camera to the right", "Vợ mỉm cười gượng, mắt ngấn nước.", "Vợ cười gượng, bế con.", "she presses her lips into a shaky hopeful smile while her eyes glisten", keep=2),
 S("K", None, "moi", "no face in the frame", "Hai tay cọ đĩa dưới vòi nước.", "Hai tay giữ đĩa dưới nước.", "the hands scrub the plate in slow circles under the running water", keep=2, trans="chớp đen 0.4"),
 # Cảnh 18-22 CHUNG MỘT KHUNG HÌNH: 18 vẽ khung góc N, 19-21 chép khung đầu của 18, 22 nối khung cuối 21.
 S("N", "CHONG", "moi", SAU, "Chồng đứng sau lưng vợ hỏi mỉa; em bé nằm xe đẩy.", "Chồng cầm cốc, nhếch mép; vợ cúi rửa bát.", "the husband leans a little toward her from behind with a smirk, the glass in his hand, while she keeps washing the plate, head bowed; the baby rests quietly in the stroller", who=BEP3),
 S("N", "HOC", 18, "the young mother looks down at the plate, then while speaking turns her head toward her husband standing behind her on the right, looking at him, never toward the camera and never into the lens", "Vợ vẫn rửa bát, quay đầu nhìn chồng khi đáp nhỏ.", "Vợ cúi nhìn đĩa, tay cầm đĩa.", "she keeps scrubbing the plate and only her head turns toward the husband standing behind her on the right while she speaks; the husband stands still behind her; the baby rests quietly in the stroller", who=BEP3),
 S("N", "CHONG", 18, SAU, "Chồng hỏi vặn đầy chế giễu.", "Chồng nghiêng người tới, cười khẩy.", "the husband leans a little closer behind her with a mocking smile, the glass in his hand, while she keeps washing; the baby rests quietly in the stroller", who=BEP3),
 S("N", "CHONG", 18, SAU, "Chồng bảo vợ lo rửa bát, vợ cúi mặt.", "Chồng đứng sau, vợ cúi rửa bát.", "he waves the glass dismissively toward the sink while she keeps washing, head bowed", who=BEP3),
 S("N", None, "noi", "the young mother looks down at the sink", "Chồng quay lưng đi ra cửa, vợ vẫn rửa bát.", "Cửa trống phía sau, vợ cúi rửa bát, em bé trong xe đẩy.", "the husband turns and walks out through the doorway; the wife keeps washing the same plate slowly", keep=2.5),
 S("O", "CHI", "moi", TOWIFE, "Người phụ nữ hỏi tờ giấy trên tủ lạnh, hất cằm về phía tủ.", "Hai người ngồi ở bàn, chị cầm cốc.", "she tips her chin toward the fridge behind them, both hands on the mug", trans="chớp trắng 0.3"),
 S("P", "HOC", "moi", TOCHI, "Vợ buồn bã giải thích.", "Vợ bế con, mắt buồn.", "her eyebrows pull together and she gives a small helpless shake of the head"),
 S("Q", "CHI", "moi", TOWIFE, "Chị hỏi thẳng: bỏ cuộc rồi sao.", "Chị nhìn vợ, nhướng mày.", "she tilts her head and raises her eyebrows"),
 S("R", "CHI", "moi", TOWIFE, "Chị cầm sẵn điện thoại hiện app, đưa nhẹ về trước và giới thiệu.", "Điện thoại gần hơn một chút, màn hình vẫn rõ; chị nhìn vợ, miệng khép.", "she brings the phone a little closer to the camera, keeping it upright with the screen facing the lens, and holds it there", layout=25, app=True),
 S("P", "HOC", 24, TOCHI, "Vợ ngơ ngác hỏi lại tên app.", "Vợ nhíu mày nhìn sang phải.", "she frowns, puzzled", app=True),
 S("R", "CHI", 26, TOWIFE, "Chị giải thích: luyện bằng hội thoại thật.", "Chị cầm điện thoại, cười.", "she keeps the phone steady and upright beside her face and nods once with a warm smile"),
 S("P", "HOC", 24, TOCHI, "Vợ hỏi lại, bắt đầu hi vọng.", "Vợ mở to mắt hi vọng.", "her eyes widen a little with hope"),
 # Điện thoại ĐỨNG YÊN: cho đưa máy về trước thì Muse vẽ lại màn hình, hiện thêm một chữ "Talka AI" ở góc trên (01/12, cảnh 30).
 S("R", "CHI", 26, TOWIFE, "Chị dặn mang theo hôm phỏng vấn.", "Chị vẫn cầm điện thoại yên cạnh mặt, màn hình không đổi, cười với vợ.", "she keeps the phone completely still in the same place, only her face moves: an encouraging smile and one small nod toward the young mother"),
]

EN = "English (clear American-accented English)"
EN_MX = "English (clear English with a soft Mexican accent)"
GD_NHIN = "the director looks at the applicant just past the camera to the left, never into the lens"
TOGD = "the applicant looks at the director just past the camera to the right, never into the lens"
BAN_HOI = "the friend looks at the husband on the left; the husband looks at him; never into the lens"

# PHẦN 3 (đề cương duyệt 01/12): số cảnh riêng 1-10 = cảnh chung 48-57.
SC3 = [
 S("V", None, "moi", "the young mother looks down at the phone, then straight ahead past the camera", "Vợ nhìn điện thoại, hít sâu, mỉm cười.", "Vợ ngẩng lên, mỉm cười tự tin.", "she looks at the phone in her hand, takes one deep breath, lowers the phone and smiles with new confidence; the screen never faces the camera", keep=2.5),
 S("W", "GD", "moi", GD_NHIN, "Giám đốc hỏi lại đúng câu cũ; mẹ ngồi đối diện, mặt hướng vào ông.", "Giám đốc nhìn chờ câu trả lời.", "he tilts his head with polite interest and holds the pen still over the clipboard; the young mother stays seated squarely facing him", lang=EN, layout=3),
 S("X", "HOC", "moi", TOGD, "Vợ trả lời nhiệt huyết, đầy hy vọng bằng tiếng Anh.", "Vợ ngồi thẳng, mắt sáng, sẵn sàng.", "she sits upright facing the director squarely, leans very slightly forward with eager willingness, her eyes bright with hope, and answers with sincere enthusiasm and a genuine confident smile, never exaggerated", lang=EN_MX, layout=2),
 S("X", "HOC", "noi", TOGD, "Vợ nói tiếp, khẽ chỉnh con trong tay.", "Vợ mỉm cười hy vọng, bế con.", "she gently settles the baby against her chest while speaking with warm enthusiasm, hopeful eyes and a sincere smile, eager to prove herself but natural and never exaggerated", lang=EN_MX),
 S("W", "GD", 2, GD_NHIN, "Giám đốc vui vẻ chào đón, đặt bút xuống nhận cô.", "Giám đốc cười ấm áp, bút đặt trên bàn.", "he smiles warmly with real pleasure, relieved and glad to have found the right person, and says the line in a warm, welcoming, slightly brighter voice; natural and sincere, not exaggerated, no theatrical grin; he sets the pen down on the desk while the young mother stays seated squarely facing him", lang=EN),
 S("Y", "HOC", "moi", "the young mother looks at the director just past the camera to the right, never into the lens", "Vợ cảm ơn, mắt long lanh vì vui.", "Vợ mỉm cười, mắt rưng rưng vui, gật đầu nhẹ.", "she says the line in a warm, grateful, slightly trembling voice, her eyes glistening with happy tears and her face bright and relaxed (no crying, no frowning), then a small grateful nod", lang=EN_MX, layout=4),
 S("S", "BAN", "moi", BAN_HOI, "Hai người ngồi ghế nói chuyện; bạn nghiêng người hỏi chồng.", "Bạn nhướng mày nhìn chồng.", "he leans toward the husband with raised eyebrows, the cup in his hand", trans="chớp trắng 0.3"),
 S("S", "HOC", 7, "the two men look at the young mother as she walks past behind them, then back at each other; never into the lens", "Vợ đi ngang sau lưng hai người, vừa bế con vừa nghe điện thoại; xong thì rời khung hình.", "Chỉ còn hai người đàn ông ngồi đúng như khung đầu.", "the two men keep the calm neutral faces of the start frame for the whole clip: mouths closed, no nodding, no smiling, no frowning, no change of expression at all; their bodies, shoulders and hands stay still and only their heads and eyes turn to follow {{TEN_HOC}}. From the first second {{TEN_HOC}} ({{NGUOI_HOC}}), wearing {{DO_PHONG_VAN}} (the navy blue suit jacket over a pale pink blouse and navy trousers, never a floral blouse or jeans), is heard speaking on the phone and walks into the frame from the left end of the walkway behind them, holding {{DAO_BE}} on one arm and a smartphone to her ear; she keeps walking steadily from left to right behind their seats; when she finishes the line she walks out of the frame at the right edge, then the two men turn their heads and eyes back to exactly the start-frame pose and gaze, and the clip ends on that exact start frame with only the two seated men in the same neutral expression", lang=EN_MX, who="Only {{TEN_CHONG}}, {{TEN_BAN}} and {{TEN_HOC}} are in this clip; nobody else appears.", giu=2.5, neg="the men nodding or shaking the head; the men smiling, frowning or changing expression; the men leaning or moving their bodies"),
 S("S", "CHONG", 7, "the husband looks toward the doorway on the left; the friend looks at the husband; never into the lens", "Chồng đặt cốc xuống, nói nhỏ nhận mình sai.", "Chồng nhìn về phía vợ, mặt hối lỗi.", "he slowly sets his glass down on the little table, lowers his eyes for a moment and looks back toward the doorway with a regretful face"),
 S("U", "HOC", "moi", "the young mother looks straight into the lens, warmly", "Vợ nhìn ống kính, mời người xem.", "Vợ mỉm cười nhìn ống kính.", "she smiles at the camera and gives one small nod", layout=7, app=True),
]

HEAD3 = """
===== PHAN 3: KET QUA - PHONG VAN LAI - O NHA | vao: chop trang 0.4 =====

[STYLE LOCK]:
Vertical 9:16 photorealistic video, real people, natural phone-camera realism with a steady camera, realistic skin and fabric detail. No captions, text or logos anywhere in the frame.

[CHAR LOCK]:
Every person keeps the same face, hair, skin tone and age in every clip. Only the clip's speaker moves the lips, in sync with the words; everyone else keeps the mouth closed. Nobody looks into the lens unless the clip's EYE LINE says so. The reference photos give only the face, hair, skin tone and build; the clothes are exactly as written in each clip. {{TEN_HOC}}: VOICE {{GIONG_HOC}}. {{TEN_GD}}: VOICE {{GIONG_GD}}. {{TEN_CHONG}}: VOICE {{GIONG_CHONG}}. {{TEN_BAN}}: VOICE {{GIONG_BAN}}.

[SET LOCK]:
Each clip keeps the place, light and props of its start frame; the background stays still.

[VIDEO SUFFIX]:
Natural conversational delivery like real people caught on camera, about 3 words per second (short lines up to 5); the line starts right away. Clean voice, no music. 9:16.

[NEGATIVE]:
captions, subtitles, text laid over the video, readable signs; camera cuts, zoom or shake; extra people; two voices; face, hair or outfit changing; extra fingers; the baby vanishing or changing; background music; robotic or slow speech.
"""

HEAD = """[HAU KY]:
loai: bbq-phong-van-gia-su-ai

[GHI CHU]:
Thể loại "BBQ nói xấu + phỏng vấn + gia sư AI" theo video mẫu LangLearn 118 s. Người thật, tiếng Tây Ban Nha xen tiếng Anh.
PHẦN 1 cảnh thường {N} cảnh ({M} không lời); PHẦN 2 ghép 2 lớp: người học toàn khung + robot gia sư AI ô ngang phía trên.
PHẦN 3 cảnh thường 10 cảnh (kết quả: phỏng vấn lại, được nhận, người chồng nhận mình sai).
Outro cửa hàng ứng dụng KHÔNG gen (Thương hiệu của dự án). Kịch bản sinh bằng cong-cu/tao_kich_ban.py.

===== PHAN 1: BBQ - PHONG VAN - BEP - BAN AN =====

[STYLE LOCK]:
Vertical 9:16 photorealistic video, real people, natural phone-camera realism with a steady camera, realistic skin and fabric detail. No captions, text or logos anywhere in the frame; the only app name is on the phone screen in the clip that describes it.

[CHAR LOCK]:
Every person keeps the same face, hair, skin tone and age in every clip. Only the clip's speaker moves the lips, in sync with the words; everyone else keeps the mouth closed. Nobody looks into the lens. The reference photos give only the face, hair, skin tone and build; the clothes are exactly as written in each clip. {{TEN_HOC}}: VOICE {{GIONG_HOC}}. {{TEN_CHONG}}: VOICE {{GIONG_CHONG}}. {{TEN_JEFA}}: VOICE {{GIONG_JEFA}}. {{TEN_CHI}}: VOICE {{GIONG_CHI}}.

[SET LOCK]:
Each clip keeps the place, light and props of its start frame; the background stays still.

[VIDEO SUFFIX]:
Natural conversational delivery like real people caught on camera, about 3 words per second (short lines up to 5); the line starts right away. Clean voice, no music. 9:16.

[NEGATIVE]:
captions, subtitles, text laid over the video, readable signs; camera cuts, zoom or shake; extra people; two voices; face, hair or outfit changing; extra fingers; the baby vanishing or changing; background music; robotic or slow speech.
"""

IMG = "Generate exactly one still image now, vertical 9:16, photorealistic, {light}. {body} EYE LINE: {eye}. Mouths closed. " + CHI_ANH_MAT + " {no_text} Output only the image."
KHONG_CHU = "No text, no logos, no lettering anywhere."
CHI_CHU_DT = "No other text, no logos or lettering anywhere except on the phone screen."


YEN = ("IMPORTANT, this overrides any listening note above: {{TEN_HOC}} sits completely still holding the sleeping baby, her head never moves "
       "and she never nods; only natural blinks. ")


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
    phone = s["g"] == GOC_DT
    if s.get("layout"):
        L.append(f"Ảnh bố cục: {s['layout']}")
    # Cảnh "Khung đầu từ cảnh" cũng ghi Prompt ảnh làm dự phòng (cảnh nguồn chưa có khung thì vẽ mới; engine trước 01/12 bắt buộc phải có).
    if not noi:
        L.append("Prompt ảnh: " + IMG.format(light=light, body=body, eye=s["eye"], no_text=CHI_CHU_DT if phone else KHONG_CHU))
    start = ("Start exactly from the provided start frame (the last frame of the previous clip) and continue with no cut or reset."
             if noi else "Start exactly from the start-frame image and keep its camera angle.")
    lock = "CAMERA LOCK: locked-off camera for the whole clip: no pan, no zoom, no reframing."
    if mute:
        L.append(f"Prompt video: STYLE LOCK, SET LOCK. {start} {s.get('who') or who_line(people)} {lock} CHAR LOCK. {{{{LUOT_{n}}}}} EYE LINE: {s['eye']}. "
                 f"ACTION, from the first frame to the last: {s['act']}. Mouths closed. Only quiet natural sound of the place, no music. VIDEO SUFFIX.")
        L.append("Audio: Không lời. Chỉ tiếng động tự nhiên; không nhạc.")
        L.append("Negative prompt: text; camera movement; anyone moving the lips as if forming words; music.")
    else:
        L.append(f"Prompt video: STYLE LOCK, SET LOCK. {start} {s.get('who') or who_line(people)} {lock} CHAR LOCK. In this clip: {{{{LUOT_{n}}}}} Only that character speaks, with lip-sync. "
                 f"LANGUAGE of this line: {s['lang']}. EYE LINE for the whole clip: {s['eye']}. ACTION, done WHILE the line is spoken: {s['act']}. "
                 + (f"DELIVERY: {PHAT_AM}the line starts right away. " if s.get("app") else "")
                 + (YEN if s.get("yen") else "")
                 + (f"{DT.MAN_HINH} {DT.GIU_NGUYEN} " if phone else "")
                 + "After the line everyone stays still until the end. VIDEO SUFFIX.")
        L.append("Audio: Chỉ giọng của một nhân vật, rõ, gần. Không nhạc.")
        L.append(f"Negative prompt: two voices; a silent character moving the mouth; captions; camera movement; {DT.NEGATIVE}." if phone
                 else "Negative prompt: two voices; a silent character moving the mouth; text; camera movement" + ("; " + s["neg"] if s.get("neg") else "")
                      + ("; the young mother nodding or moving her head" if s.get("yen") else "") + ".")
    if isinstance(s["start"], int):
        L.append(f"Khung đầu từ cảnh: {s['start']}")
    if s.get("giu"):
        L.append(f"Giữ sau lời: {s['giu']}")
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
{{TEN_HOC}}: {{NGUOI_HOC}}, wearing {{DO_NHA}}. The reference photo gives only her face, hair, skin tone and build; the clothes are exactly as written here. She sits alone at a light stone kitchen table, facing the camera straight on, framed from the waist up, forearms resting on the table, one hand around a white mug. Her head is centred; the top of her hair is about 35% down from the top edge; the upper third shows only calm background. Behind her: {{NEN_HOC}}. The camera is fixed and never moves. She looks into the lens while speaking. VOICE: {{GIONG_HOC}}, the same in every clip.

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
    for ds in (SC, SC3):
        for i, s in enumerate(ds):
            if isinstance(s["start"], int):
                src = ds[s["start"] - 1]
                assert src["g"] == s["g"] and src["start"] == "moi", f"cảnh {i + 1}: khung đầu từ cảnh {s['start']} sai góc"
            if s["start"] == "noi":
                assert ds[i - 1]["g"] == s["g"], f"cảnh {i + 1}: nối khung cuối nhưng khác góc"
    mute = sum(s["w"] is None for s in SC)
    head = HEAD.replace("{N}", str(len(SC))).replace("{M}", str(mute))
    open(OUT, "w", encoding="utf-8").write("\n\n".join([head] + [scene(i, s) for i, s in enumerate(SC)]) + "\n" + PART2
                                    + "\n\n".join([HEAD3] + [scene(i, s) for i, s in enumerate(SC3)]) + "\n")
    print("Đã ghi", os.path.normpath(OUT), len(SC), "cảnh phần 1,", mute, "không lời;", len(SC3), "cảnh phần 3")


if __name__ == "__main__":
    main()
