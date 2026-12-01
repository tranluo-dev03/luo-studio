"""Sinh 2 kịch bản của thể loại f367a5ff-canh-sat-chan-xe-tai (sửa ở đây rồi chạy lại):
    .venv\\Scripts\\python.exe SAMPLE\\f367a5ff-canh-sat-chan-xe-tai\\cong-cu\\tao_kich_ban.py
  A (goc)  : KICH-BAN-F367A5FF-CANH-SAT-CHAN-XE-TAI.txt       giữ nguyên hook + tình huống như video gốc
  B (hook) : KICH-BAN-F367A5FF-CANH-SAT-CHAN-XE-TAI-HOOK.txt  giữ tình huống, hook (cảnh 1-2) gắn token HOOK_* để đổi câu / cách nói mà không đụng cảnh 3-11
Video gốc 24 s (đêm, bãi đỗ xe tải): cảnh sát rọi đèn pin hỏi tài xế xe tải ("Are you loaded or empty?" ...), xin giấy tờ, bất ngờ vì tiếng Anh tốt,
tài xế nói đã luyện 10 phút/ngày với app rồi giơ điện thoại ra cho cảnh sát xem.
Không dùng đại từ he/she/him/her cho cả hai nhân vật (biến thể sau đổi giới): luôn gọi "the officer" / "the driver"."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_A = os.path.join(HERE, "..", "KICH-BAN-F367A5FF-CANH-SAT-CHAN-XE-TAI.txt")
OUT_B = os.path.join(HERE, "..", "KICH-BAN-F367A5FF-CANH-SAT-CHAN-XE-TAI-HOOK.txt")

TOC_DO = "a brisk natural pace, about 4.5 words per second"

GHI_CHU = """[HAU KY]:
loai: f367a5ff-canh-sat-chan-xe-tai

[CAT LOI]:
vad

[GHI CHU]:
Thể loại "cảnh sát chặn xe tải ban đêm, tài xế khoe tiếng Anh nhờ app" (người thật, ảnh chân thực, ~24 s, 11 cảnh, MỘT góc máy đứng yên). Kịch bản sinh bằng cong-cu/tao_kich_ban.py.
  Cảnh 1 có "Prompt ảnh" (khung đầu); cảnh 2-11 nối từ khung cuối cảnh trước. Tài xế (HOC) nhoài ra cửa sổ cabin ở TRÁI-TRÊN, cảnh sát (CANHSAT) đứng PHẢI dưới đường.
  HOOK = cảnh 1-2 (cảnh sát rọi đèn pin hỏi, tài xế đáp). TÌNH HUỐNG = cảnh 3-11 (hỏi dồn, xin giấy tờ, bất ngờ vì tiếng Anh tốt, tài xế khoe app, giơ điện thoại).
  Đạo cụ: đèn pin (DAO_DEN, trong MỘT tay cảnh sát cả video, không đổi tay), giấy tờ (DAO_GIAY, trao ở cảnh 8 rồi nằm trong tay cảnh sát tới hết video), điện thoại (DAO_DT, chỉ cảnh 11).
  Cảnh 8 giữ ~2,8 s sau lời (nhận giấy xong, cảnh sát xem giấy) rồi cảnh 9 nối tiếp; KHÔNG dùng đoạn "Mở đầu video" riêng.
  [CAT LOI] vad: cắt đoạn im đầu clip theo giọng người thật (tiếng nền làm Whisper báo lời bắt đầu từ 0,0 s).
  Không có phần demo app trong hình; end card / logo do Thương hiệu của dự án.
"""

STYLE = """[STYLE LOCK]:
Vertical 9:16 photorealistic video in a large truck-stop parking lot {{SANG}}, natural colours, the look of a real documentary moment. One fixed camera at chest height beside the truck, the same framing in every clip; the camera stays still. The same two characters, the same truck and the same place in every clip. No text, no letters, no logos, no captions, no icons, no lettering on the uniform, vest, badge, truck or number plate anywhere in the frame.

[CHAR LOCK]:
The {{VAI_CANHSAT}}, {{TEN_CANHSAT}} ({{POS_CANHSAT}}): {{NGUOI_CANHSAT}}. VOICE LOCK OFFICER: one single voice, {{GIONG_CANHSAT}}, the same in every clip.
The {{VAI_HOC}}, {{TEN_HOC}} ({{POS_HOC}}): {{NGUOI_HOC}}. VOICE LOCK DRIVER: one single voice, {{GIONG_HOC}}, the same in every clip.
When silent, the officer {{NGHE_CANHSAT}}; when silent, the driver {{NGHE_HOC}}.
INTERACTION: the two react to each other like real people in one continuous moment, with the eyes and the face.
EYE LINE (every clip, whoever speaks): the officer looks up at the driver in the cab window (or down at the item in hand when the clip says so); the driver looks down at the officer, head in three-quarter profile turned to the right of the frame, even when smiling. The speaker's head never turns toward the camera, to the side or out of the frame while talking. Nobody looks into the lens.
RULE: in each clip exactly ONE character speaks, one line, with lip-sync, keeping the EYE LINE. The other character stays silent the whole clip, mouth closed, but stays alive and reacts with the eyes and face as the clip describes.
PROPS: {{DAO_DEN}} stays in the officer's hand next to the truck (far from the camera) and never changes hands. After the handover {{DAO_GIAY}} stays in the officer's other hand in every later clip. {{DAO_DT}} appears ONLY in the clip that names it. The driver's hands rest on the window sill unless a clip says otherwise. Arms keep a natural length, elbows bent when reaching.

[SET LOCK]:
{{NEN_DUONG}}. The truck: {{XE}}, parked with the engine off; smooth bare body panels with no badge, nameplate or writing. Nothing moves in the background: the far scenery stands still, the lamps and the sky do not move.

[VIDEO SUFFIX]:
Static camera, no zoom, no pan, no shake, no cut. The speaker starts right away at """ + TOC_DO + """, like real people caught on camera, not actors, and finishes the line. After the last word both keep a calm closed-mouth face and stay still until the end of the clip. No subtitles, no text, no music, no engine, traffic or wind noise. 9:16.

[NEGATIVE]:
text, captions, subtitles, logos, icons, emoji, lettering on uniform, vest, badge, phone screen or truck; the words LEFT, RIGHT or TOP or any label written in the frame; camera movement, zoom, shake, cut; two voices in one clip; the silent character moving the mouth; extra people; passing cars, moving clouds; face, hair or outfit changing; one character copying the other's movements; the officer facing the camera; background music, engine noise; robotic or text-to-speech voice; silent clip with no speech; movement during the final still; props that do not belong in the clip; truck badge or nameplate; flashlight changing hands; stretched arm; driver facing the lens; phone held up to the camera or beside the face; phone held sideways; flashing red or blue lights; slow, dragged speech.
"""

ANH_DAU = ("Generate exactly one still image now, vertical 9:16, photorealistic, {{SANG}}. CAMERA ANGLE: a fixed camera at chest height "
           "on the lot beside the truck, a little behind and to the right of the officer, looking along the side of the truck. {{XE}} fills the left 60% of the frame, "
           "seen from its front-left corner at a slightly low angle: the windshield edge at the top-left, the open driver's window in the upper-left third and "
           "a big side mirror on a metal arm just right of that window. In the window: {{TEN_HOC}} ({{NGUOI_HOC}}), leaning out on folded forearms on the "
           "window sill, the head at about one third of the frame height, looking down at the officer. On the ground in the right third: {{TEN_CANHSAT}} "
           "({{NGUOI_CANHSAT}}), standing close to the truck, seen from slightly behind the left side, body from the knees up, head at about 40% of the "
           "frame height, the face in left profile turned up toward the driver's window; the hand on the far side from the camera, next to the truck, holds {{DAO_DEN}} low by the hip and the hand nearer the camera hangs empty. "
           "Behind them: {{NEN_DUONG}}. The truck doors and panels are smooth bare paint with no badge or nameplate. Mouths closed, natural expressions, nobody looks into the lens. Only these two people. No text, no logos, no lettering anywhere. "
           "The photo shows ONLY the two people in the truck window and on the ground: the background of the reference photos is removed and their standing poses are ignored. Output only the image.")

LOOK_UP = "the officer looks up at the driver in the cab window the whole clip; the driver looks down at the officer."
LOOK_DOWN = "the driver looks down at the officer the whole clip; the officer looks up at the driver."
LOOK_PAPERS = "the officer starts with the eyes on the papers in the hand and lifts them to the driver right after the first word; the driver looks down at the officer."
GIU_SAU_LOI = {8: "2.8"}   # giây giữ sau từ cuối: cảnh 8 phải thấy nhận giấy xong và cảnh sát xem giấy (cắt sát lời làm mất màn trao giấy)
KET_8 = ("After the line the handover is completed: the driver draws the empty hand back to the sill, and the officer lowers the papers to chest height "
         "and studies them in silence until the end. ")

HOOK_CS_A = "the officer lifts the flashlight a little so its beam lights the cab window, a firm businesslike face, chin up"
HOOK_TV_A = "the driver answers promptly and calmly, one small confident nod, a faint half-smile on the last word"
HOOK_CS_B = "the officer lowers the flashlight beam toward the ground, a relaxed friendly half-smile"
HOOK_TV_B = "the driver shrugs lightly and answers with an easy friendly grin"

# (người nói, Diễn biến VN, Khung cuối VN, hướng nhìn EN, DELIVERY EN)
CANH = [
    ("canhsat", "Cảnh sát đứng dưới, rọi đèn pin lên ô cửa cabin, ngẩng nhìn tài xế, hỏi nghiêm túc; tài xế nhoài trên bậu cửa sổ, nghe.",
     "cảnh sát ngẩng nhìn tài xế, đèn pin cầm thấp bên hông; tài xế tì tay bậu cửa sổ nhìn xuống; hai người miệng khép, đứng im.", LOOK_UP,
     "DELIVERY: {HOOK_CS}. "),
    ("hoc", "Tài xế nhìn xuống cảnh sát, trả lời gọn, bình tĩnh; cảnh sát ngẩng nghe, gật nhẹ.",
     "tài xế tì tay bậu cửa sổ nhìn xuống; cảnh sát ngẩng nhìn lên; hai người miệng khép, đứng im.", LOOK_DOWN,
     "DELIVERY: {HOOK_TV}. "),
    ("canhsat", "Cảnh sát ngẩng nhìn tài xế, hỏi tiếp bằng giọng đều, công việc; tài xế nghe.",
     "cảnh sát ngẩng nhìn tài xế; tài xế nhìn xuống; hai người miệng khép, đứng im.", LOOK_UP,
     "DELIVERY: a flat, routine, official tone. "),
    ("hoc", "Tài xế trả lời ngay, tự nhiên, nhấn \"ago\"; cảnh sát nghe.",
     "tài xế nhìn xuống cảnh sát; cảnh sát ngẩng nhìn; hai người miệng khép, đứng im.", LOOK_DOWN,
     "DELIVERY: calm and matter-of-fact, a small nod on \"sir\". "),
    ("canhsat", "Cảnh sát ngẩng nhìn tài xế, hỏi tiếp, hơi nheo mắt vì ánh đèn; tài xế nghe.",
     "cảnh sát ngẩng nhìn tài xế; tài xế nhìn xuống; hai người miệng khép, đứng im.", LOOK_UP,
     "DELIVERY: the same routine tone, eyes slightly narrowed. "),
    ("hoc", "Tài xế đáp gọn, hai từ, thoải mái; cảnh sát nghe.",
     "tài xế nhìn xuống cảnh sát; cảnh sát ngẩng nhìn; hai người miệng khép, đứng im.", LOOK_DOWN,
     "DELIVERY: short and relaxed. "),
    ("canhsat", "Cảnh sát ngẩng nhìn tài xế, nói yêu cầu MỘT lần từ chữ đầu tiên của clip (không có tiếng cười, hắng giọng hay chữ nào trước đó); trong lúc nói CHỈ bàn tay trống (phía gần máy quay) chìa ngửa lên cao về phía cửa sổ và giữ đến hết clip; tay cầm đèn pin buông yên bên đùi, không cử động.",
     "cảnh sát ngẩng nhìn tài xế, bàn tay trống chìa ngửa lên cao, tay kia vẫn cầm đèn pin thấp; tài xế nhìn xuống; hai người miệng khép, đứng im.", LOOK_UP,
     "DELIVERY: firm and polite; speech begins directly with the word \"Give\", with no chuckle, cough or any other vocal sound before it, and the sentence is said once; while speaking, ONLY the empty hand (the one nearer the viewer, with nothing in it) rises palm up, open and flat, high toward the cab window, and stays there; the other hand with the flashlight does not move at all, it hangs low beside the thigh next to the truck from the first frame to the last. "),
    ("hoc", "Tài xế nói \"Here they are\" và đưa {DAO_GIAY} xuống (khuỷu tay gập, tay dài tự nhiên) vào bàn tay đang giơ cao của cảnh sát; cảnh sát nhận lấy ngay sau chữ cuối; tài xế rút tay về bậu cửa sổ; cảnh sát hạ giấy ngang ngực, cúi xem im lặng đến hết clip.",
     "cảnh sát cầm {DAO_GIAY} bằng tay gần máy quay, cúi nhìn giấy, đèn pin ở tay kia; tài xế tì tay bậu cửa sổ nhìn xuống; hai người miệng khép.", LOOK_DOWN,
     "DELIVERY: helpful and calm; the papers come out on \"Here\", the driver's elbow stays bent; the officer's raised empty hand reaches up high to the bottom of the window, so the driver only reaches a short way, and takes the papers right after the last word; the flashlight hand stays low. "),
    ("canhsat", "Cảnh sát đang cầm giấy, nói chữ đầu khi mắt còn ở giấy rồi ngẩng lên nhìn tài xế ngay, không ngừng, nhướn mày ngạc nhiên thật lòng, khen tiếng Anh; giấy vẫn trong tay.",
     "cảnh sát ngẩng nhìn tài xế, mày nhướn, giấy và đèn pin cầm thấp ngang hông; tài xế nhìn xuống; hai người miệng khép, đứng im.", LOOK_PAPERS,
     "DELIVERY: the first sound is \"Okay\", said while still looking at the papers; with no pause the eyes come up and the rest follows at once, genuinely surprised and impressed. The papers and the flashlight stay in the officer's hands. "),
    ("hoc", "Lời thoại bắt đầu NGAY khung đầu tiên của clip; tài xế nói liền một mạch, không ngắt quãng, không ngừng giữa hai câu, chỉ mỉm cười (không bật cười thành tiếng); mặt quay chếch sang phải nhìn cảnh sát; cảnh sát cũng chỉ mỉm cười, miệng khép, giấy vẫn trong tay.",
     "tài xế tì tay bậu cửa sổ, cười tự hào nhìn xuống cảnh sát; cảnh sát ngẩng nhìn, mỉm cười khép môi, giấy trong tay; hai người miệng khép, đứng im.", LOOK_DOWN,
     "DELIVERY: speech starts at the very first frame; one continuous flow with no pause or breath gap between the two sentences; only a small closed-lip smile, no laughing out loud, no laugh sound; warm and proud, the head stays turned down toward the officer. The officer keeps holding the papers and the flashlight low the whole clip. "),
    ("hoc", "Tài xế nói liền một hơi, mắt nhìn cảnh sát, không ngừng sau chữ \"Here\"; trước chữ \"Here\" không thấy điện thoại; đúng chữ \"Here\" thì một tay đưa {DAO_DT} (cầm DỌC) ra thấp ngay dưới cằm, ngoài bậu cửa, xa mặt, màn hình nghiêng xuống về phía cảnh sát, giữ đến hết clip; tài xế không bao giờ quay mặt hay chìa máy về phía người xem; cảnh sát vẫn cầm giấy và đèn pin, ánh mắt không rời mặt tài xế (không nhìn điện thoại).",
     "tài xế cầm {DAO_DT} sát ngoài cửa sổ, nhìn xuống cảnh sát; cảnh sát vẫn nhìn thẳng vào mặt tài xế, mày nhướn; hai người miệng khép, đứng im.", LOOK_DOWN,
     "DELIVERY: enthusiastic, the whole line in one breath with no pause after \"Here\"; the phone stays hidden below the sill until the word \"Here\"; on that word the phone comes out held upright in portrait orientation, low, below the chin and away from the face, just outside the window sill, elbow bent, the lit screen angled down toward the officer so the viewer sees it at a slant, while the driver keeps talking and keeps looking down at the officer; the officer keeps holding the papers and the flashlight low and the officer's eyes stay on the driver's face the whole clip. "),
]

CUOI_NHIN = {11: "the driver looks down at the officer; the officer looks at the phone held out by the driver."}

DIEN_HOOK_B = {
    1: "Cảnh sát đứng dưới, ngẩng nhìn tài xế, hỏi; cách làm: {{HOOK_CS}}; tài xế nhoài trên bậu cửa sổ, nghe.",
    2: "Tài xế nhìn xuống cảnh sát, trả lời gọn; cách làm: {{HOOK_TV}}; cảnh sát ngẩng nghe.",
}


def canh(i, c, hook_b):
    who, dien, cuoi, eye, extra = c
    n = i + 1
    hook_tok = hook_b and n <= 2
    dien = dien.replace("{DAO_GIAY}", "{{DAO_GIAY}}").replace("{DAO_DT}", "{{DAO_DT}}")
    cuoi = cuoi.replace("{DAO_GIAY}", "{{DAO_GIAY}}").replace("{DAO_DT}", "{{DAO_DT}}")
    extra = extra.replace("{HOOK_CS}", "{{HOOK_CS}}" if hook_b else HOOK_CS_A).replace("{HOOK_TV}", "{{HOOK_TV}}" if hook_b else HOOK_TV_A)
    if hook_tok:
        dien = DIEN_HOOK_B[n]
    if n == 8:
        eye = "the driver looks down at the officer; the officer looks up at the driver, then down at the papers after taking them."
    if n == 11:
        eye = "the driver looks down at the officer; the officer looks up at the driver's face the whole clip, the eyes never leave the driver's face and never go to the phone."
    lines = [f"CẢNH {n} (0:{(n - 1) * 2:02d}–0:{n * 2:02d}): Lượt {n}" + (" (HOOK)" if n <= 2 else ""),
             "Bối cảnh: một góc máy cố định ban đêm: xe tải chiếm 60% bên trái, tài xế nhoài ra cửa sổ cabin (trái-trên), cảnh sát đứng dưới đất bên phải, "
             "nhìn từ hơi sau lưng bên trái, mặt nghiêng ngẩng lên; không có chữ, không người lạ.",
             f"Voice: (English, chỉ một người nói trong clip này) {{{{LUOT_{n}}}}}"]
    if n == 1:
        lines.append("Khung đầu: ảnh mới theo Prompt ảnh (bố cục như trên); tài xế tì tay bậu cửa sổ nhìn xuống, cảnh sát ngẩng nhìn lên, đèn pin cầm thấp; miệng hai người khép.")
    else:
        lines.append("Khung đầu: khung cuối của cảnh trước (cùng góc máy).")
    lines.append("Khung cuối: " + cuoi + " Khung này là khung đầu của cảnh sau.")
    lines.append("Hướng nhìn: " + eye)
    lines.append("Diễn biến: " + dien + ("" if n == 8 else " Nói xong cả hai đứng im đến hết clip."))
    if n == 1:
        lines.append("Prompt ảnh: " + ANH_DAU)
    v = (f"Prompt video: STYLE LOCK, SET LOCK. Start exactly from the start-frame image and keep its camera framing. CHAR LOCK. In this clip: {{{{LUOT_{n}}}}} "
         f"Only that character speaks, with lip-sync, at {TOC_DO}. EYE LINE for the whole clip: {eye} The speaker never turns the head toward the camera while talking. "
         "The other person keeps the mouth closed and reacts only with the eyes and face. " + extra.replace("DELIVERY:", "DELIVERY:", 1) +
         (KET_8 if n == 8 else "After the line both stay still until the end. ") + "Same voices as always, clean dry sound, no music. VIDEO SUFFIX.")
    if n in GIU_SAU_LOI:
        lines.append("Giữ sau lời: " + GIU_SAU_LOI[n])
    lines += [v, "Audio: Chỉ giọng của một nhân vật, rõ, gần; phần còn lại im lặng. Không nhạc, không tiếng động cơ, không tiếng xe, không tiếng gió.",
              "Negative prompt: two voices; a silent character moving the mouth; text or captions; camera movement; the officer facing the camera; no speech."]
    return "\n".join(lines)


def build(hook_b):
    return GHI_CHU + "\n" + STYLE + "\n" + "\n\n".join(canh(i, c, hook_b) for i, c in enumerate(CANH)) + "\n"


def main():
    for path, hb in ((OUT_A, False), (OUT_B, True)):
        body = build(hb)
        open(path, "w", encoding="utf-8", newline="\n").write(body)
        print("Đã ghi", os.path.normpath(path), f"({len(CANH)} cảnh, {len(body)} ký tự)")


if __name__ == "__main__":
    main()
