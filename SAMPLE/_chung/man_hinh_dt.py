"""KỸ NĂNG DÙNG CHUNG: nhân vật GIƠ MÀN HÌNH ĐIỆN THOẠI cho người đối diện xem (29/11/2026, người dùng yêu cầu áp dụng cho MỌI dự án).
Nguồn: dự án speaker tầng 4 (003 Talka AI, 005 Aiva AI) — màn hình do Muse vẽ lại theo ẢNH MÀN HÌNH CHUẨN đã duyệt, không đè hình ở hậu kỳ.

Khi kịch bản có cảnh giơ / chìa điện thoại: HỎI người dùng làm cho app nào (chỉ có 003 Talka AI và 005 Aiva AI), rồi:
  1. Cảnh đó có khung đầu RIÊNG ("Prompt ảnh", góc cận vừa, thêm "Ảnh bố cục: <cảnh góc chính>"): điện thoại đã ở trong tay ngay khung đầu, cầm DỌC,
     màn hình quay về ống kính, đủ to để đọc chữ (khoảng 1/4-1/3 bề ngang khung), không che mặt, nằm TRÊN vùng phụ đề. Chèn MAN_HINH vào Prompt ảnh.
  2. Prompt video của cảnh: chèn MAN_HINH + GIU_NGUYEN; Negative: thêm NEGATIVE. Hành động trong clip chỉ là đưa nhẹ điện thoại, không rút ra / cất đi.
  3. Token LOGO_DT (KHÔNG đặt NGUOI_DT / TEN_DT: Studio sẽ coi điện thoại là một nhân vật). [STYLE LOCK] / [NEGATIVE] chung không được cấm
     "text, logos... phone screen" (sẽ triệt luôn logo + tên app): chỉ cấm chữ ở chỗ khác và chữ đè lên video.
  4. Biến thể: gộp bien_the("<003|005>") vào mỗi biến thể (token + ảnh tham chiếu); lời thoại đọc đúng tên app, câu có tên app dặn đọc theo PHAT_AM, đúng một lần.
  5. Tên dự án ghi mã app. Soát khung đầu cảnh điện thoại: đúng robot, đúng tên app, một dòng chữ, không méo chữ.
Whisper hay ghi "Aiva" thành "Eva / Ava / Iva": thể loại có hậu tố 005 cần chuẩn hoá khi kiểm lời (mẫu: app/production/types/f367a5ff-canh-sat-chan-xe-tai-app/gen.py)."""

APPS = {
    "003": {
        "ten": "Talka AI",
        "doc": "TAL-ka A-I",
        "anh": "SAMPLE/_chung/man-hinh-dt/talka-003.png",
        "logo_dt": ('the app screen shown in the screen reference image, copied exactly: a bright blue background, a white humanoid robot with a calm female face, head and shoulders facing front, '
                    'filling the upper two thirds, a dark navy band below it with the words "Talka AI" in large bold white letters, the same sizes, positions and colours as in that reference image; '
                    'under that single name the dark navy band continues completely empty and smooth down to the bottom edge of the screen'),
    },
    "005": {
        "ten": "Aiva AI",
        "doc": "EYE-va A-I",
        "anh": "SAMPLE/_chung/man-hinh-dt/aiva-005.png",
        "logo_dt": ('the app screen shown in the screen reference image, copied exactly: a deep navy-purple background, a glossy white humanoid robot with a calm female face, blue eyes, '
                    'white headphones with a thin microphone, the small mark "AI" on its forehead and one small white open-book symbol printed on its chest, head and shoulders facing front, '
                    'filling the upper part of the screen, and below it the words "Aiva AI" in large bold white letters, the same sizes, positions and colours as in that reference image; '
                    'the name is the lowest thing on the screen: under it there is only plain smooth deep-navy colour down to the bottom edge, the book symbol appearing once only, on the chest above the name'),
    },
}

DIEN_THOAI = "a modern smartphone in a slim dark case, held upright, its screen lit and facing the lens"
MAN_HINH = "PHONE SCREEN: the screen shows ONLY {{LOGO_DT}}, filling the screen edge to edge, sharp and readable; it is only a flat picture on the phone screen."
GIU_NGUYEN = "The picture on the screen stays exactly as in the start frame: still and flat, it never moves, blinks, talks or changes."
NEGATIVE = ("the phone screen turned away; the picture on the phone screen moving, blinking, talking or changing; garbled or misspelled letters on the phone screen; a different logo or picture "
            "on the phone screen; a second phone; a robot standing in the room; the phone covering the face; the phone held sideways")


def bien_the(app):
    """Token + ảnh tham chiếu để gộp vào một biến thể: {"LOGO_DT", "DAO_DIENTHOAI", "PHAT_AM"}, refs."""
    a = APPS[app]
    return {"LOGO_DT": a["logo_dt"], "DAO_DIENTHOAI": DIEN_THOAI, "PHAT_AM": a["doc"]}, {"LOGO_DT": [a["anh"]]}
