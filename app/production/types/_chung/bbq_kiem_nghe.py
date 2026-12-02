"""Kiểm tra THÊM clip NGHE của người thật cho các thể loại BBQ (bbq-phong-van-gia-su-ai, bbq-mo-dau-gia-su-ai, bbq-mo-dau-gia-su-ai-hindi).
Người dùng góp ý 01/12/2026: cảnh 37 clip nghe của người học trôi máy (nền dời 13,6 px, phóng 7%), cảnh 45 người học hé môi khi robot nói.
Kiểm tra sẵn có của split.py không bắt được (ngưỡng phóng 15%, ngưỡng miệng 0,020; clip hé môi đo 0,007-0,009, clip đạt 0,002-0,006).

Cách dùng (trong gen.py của thể loại): KN.cai_dat(NP.SP); KN.bat() trước khi chạy, KN.tat() sau khi chạy.
Chỉ có tác dụng trong luồng (thread) của video BBQ đang chạy: cờ bật tắt nằm trong threading.local, nên video của thể loại khác chạy chung
tiến trình Studio không bị đổi hành vi. Lỗi bất kỳ ở bước kiểm tra này chỉ ghi cảnh báo, không làm hỏng lượt chạy."""
import os
import shutil
import threading

_TL = threading.local()
TROI_MAX_PX = 3.0      # dời nền lớn nhất so với khung đầu (đo trên khung rộng 360 px; clip nghe đạt 0,2-0,6 px, clip trôi 13-29 px)
PHONG_MAX = 0.03       # phóng/thu khung so với khung đầu (đạt 0,0-0,1%, clip trôi 7%)
MIENG_MAX = 0.0062     # độ lệch chuẩn độ mở miệng của người nghe (clip 45 bị góp ý đo 0,0066-0,0079; clip đạt cao nhất 0,0057)
THU_THEM = 2           # số lần gen lại thêm khi vẫn xấu


def bat():
    _TL.on = True


def tat():
    _TL.on = False


def dang_bat():
    return bool(getattr(_TL, "on", False))


def troi_nen(path, t_end=None):
    """(dời nền lớn nhất px, phóng lớn nhất) so với khung đầu, đo trên dải trên + hai mép (nơi người nghe không che). Không đo được: (0, 0)."""
    import cv2
    import numpy as np
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    first, p0, worst, i = None, None, [0.0, 0.0], 0
    while True:
        ok, f = cap.read()
        if not ok or (t_end and i / fps > t_end):
            break
        if i % 3 == 0:
            g = cv2.cvtColor(cv2.resize(f, (360, int(360 * f.shape[0] / f.shape[1]))), cv2.COLOR_BGR2GRAY)
            if first is None:
                first = g
                m = np.zeros_like(g)
                h, w = g.shape
                m[:int(h * .45), :] = 255
                m[:, :int(w * .15)] = 255
                m[:, int(w * .85):] = 255
                p0 = cv2.goodFeaturesToTrack(g, 300, 0.01, 6, mask=m)
            elif p0 is not None and len(p0) >= 12:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(first, g, p0, None, winSize=(31, 31), maxLevel=3)
                a, b = p0[st == 1], p1[st == 1]
                if len(a) >= 12:
                    M, _ = cv2.estimateAffinePartial2D(a, b, ransacReprojThreshold=1.5)
                    if M is not None:
                        c = np.array([180.0, g.shape[0] / 2, 1.0])
                        worst[0] = max(worst[0], float(np.linalg.norm(M @ c - c[:2])))
                        worst[1] = max(worst[1], abs(float(np.hypot(M[0, 0], M[1, 0])) - 1))
        i += 1
    return worst[0], worst[1]


def danh_gia(SP, path, t_end=None):
    """(xấu?, dời nền px, phóng, mức miệng). Nhỏ hơn = tốt hơn."""
    d, z = troi_nen(path, t_end)
    m = SP._mouth_score(path, t_end)
    m = 0.0 if m is None else float(m)
    return (d > TROI_MAX_PX or z > PHONG_MAX or m > MIENG_MAX), d, z, m


def _diem(b):
    return (b[0], b[1] / TROI_MAX_PX + b[2] / PHONG_MAX + b[3] / MIENG_MAX)


def _mo_ta(b):
    return f"nền dời {b[1]:.1f}px, phóng {b[2] * 100:.1f}%, miệng {b[3]:.4f} (ngưỡng {TROI_MAX_PX:g}px, {PHONG_MAX * 100:g}%, {MIENG_MAX})"


def kiem_them(SP, goc, args, kw):
    """Chạy sau _gen_listen gốc: clip nghe của người thật trôi máy hoặc hé môi thì gen lại tối đa THU_THEM lần, giữ bản tốt nhất;
    vẫn xấu thì dùng clip nghe câm đạt gần nhất của chính nhân vật (spare)."""
    (gen, blocks, k, vdata, cfg, base_png, f, dur, check, emit) = args[:10]
    n, t_end, spare = kw.get("n"), kw.get("t_end"), kw.get("spare")
    who = f"{'Cảnh ' + str(n) + ': c' if n else 'C'}lip nghe của {k}"
    b = danh_gia(SP, f, t_end)
    if not b[0]:
        return
    best, giu = b, f + ".bbq_tot.mp4"
    shutil.copyfile(f, giu)
    for i in range(THU_THEM):
        emit("log", msg=f"{who}: {_mo_ta(best)} vượt ngưỡng của dự án BBQ, gen lại thêm {i + 1}/{THU_THEM}", level="warn")
        goc(*args, **kw)
        b = danh_gia(SP, f, t_end)
        if _diem(b) < _diem(best):
            best = b
            shutil.copyfile(f, giu)
        if not best[0]:
            break
    shutil.copyfile(giu, f)
    os.remove(giu)
    if best[0]:
        if spare and os.path.exists(spare) and not danh_gia(SP, spare, t_end)[0]:
            SP._loop_clip(spare, f, dur)
            emit("log", msg=f"{who}: gen lại vẫn không đạt ({_mo_ta(best)}), dùng lại clip nghe đạt {os.path.basename(spare)}", level="warn")
        else:
            emit("log", msg=f"{who}: vẫn không đạt sau {THU_THEM} lần gen thêm ({_mo_ta(best)}), giữ bản tốt nhất. Bấm gen lại cảnh này nếu thấy trôi máy hoặc hé môi", level="warn")


def cai_dat(SP):
    """Bọc split._gen_listen một lần cho cả tiến trình; bản bọc chỉ làm thêm việc khi dang_bat() ở thread hiện tại."""
    if getattr(SP, "_gen_listen_bbq", False):
        return
    goc = SP._gen_listen

    def gen_listen(*args, **kw):
        goc(*args, **kw)
        if not dang_bat() or len(args) < 10 or str(args[2]).upper() == "DAY":   # robot không kiểm tra thêm
            return
        try:
            kiem_them(SP, goc, args, kw)
        except Exception as ex:  # noqa: BLE001 - chỉ là kiểm tra thêm
            try:
                args[9]("log", msg=f"Kiểm tra thêm clip nghe (BBQ) lỗi, bỏ qua: {str(ex)[:120]}", level="warn")
            except Exception:  # noqa: BLE001
                pass

    SP._gen_listen = gen_listen
    SP._gen_listen_bbq = True
