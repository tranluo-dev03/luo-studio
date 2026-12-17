"""Thử tạo MỘT video thật bằng các tài khoản đang "Dùng được", để biết tài khoản nào bị lỗi không tạo được video.

  python app/luo-kiem-tra-tai-khoan/thu_video.py --so 5                 chọn 5 tài khoản rải đều các nhóm
  python app/luo-kiem-tra-tai-khoan/thu_video.py --email a@x.com,b@y.com
  python app/luo-kiem-tra-tai-khoan/thu_video.py --email a@x.com --vpn us --phien <ket-qua.json>
      đi qua Touch VPN (us | eu | any). Phiên tạo bằng IP thật dùng qua VPN hay bị "Something went wrong": đăng nhập lại
      trong VPN bằng kiem_tra.py (đặt LUO_KIEM_TRA_DATA sang thư mục riêng) rồi trỏ --phien vào file kết quả đó.

Dùng lại bộ gen của LUO Muse API (cùng cách LUO Studio gửi prompt và nhận file) nhưng chạy riêng: trình duyệt,
cổng và thư mục khác, không đụng Studio đang chạy. Tài khoản đang nằm trong Studio được bỏ qua.
Mỗi lần thử TỐN HẠN MỨC của tài khoản. Phiên đăng nhập lấy từ lần kiểm tra trước (ket-qua.json).
Kết quả: userdata/kiem-tra-tai-khoan/thu-video/ket-qua-video.json, video ở data/media, ảnh chụp lỗi ở anh/.
"""
from __future__ import annotations

import argparse
import base64
import json
import logging
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.dirname(os.path.dirname(HERE))
DATA = os.environ.get("LUO_KIEM_TRA_DATA") or os.path.join(GOC, "userdata", "kiem-tra-tai-khoan")
RA = os.path.join(DATA, "thu-video")
F_KQ = os.path.join(DATA, "ket-qua.json")
F_RA = os.path.join(RA, "ket-qua-video.json")
CDP_PORT = 19310          # Studio dùng 19210: không được trùng, nếu không sẽ điều khiển nhầm trình duyệt của Studio
PROMPT = ("Create a 6-second vertical 9:16 video: a red apple on a wooden table in soft morning light, "
          "the camera slowly pushes in. No people, no text.")


def doc(path, mac_dinh):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return mac_dinh


def ghi(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def che(email: str) -> str:
    a, _, b = email.partition("@")
    return f"{a[:4]}***@{b}"


def trong_studio() -> str:
    try:
        with open(os.path.join(GOC, "userdata", "api", "data", "accounts.json"), encoding="utf-8") as f:
            return f.read().lower()
    except OSError:
        return ""


def chon(so: int) -> list[str]:
    """Lấy `so` tài khoản Dùng được, mỗi lượt một nhóm (tab + loại hộp thư + trạng thái sheet), mới kiểm gần nhất trước."""
    sys.path.insert(0, HERE)
    import sheet
    kq, studio, nhom = doc(F_KQ, {}), trong_studio(), {}
    for a in sheet.tai_danh_sach():
        e = a["email"].lower()
        r = kq.get(e) or {}
        if r.get("ket_qua") != "dung_duoc" or not r.get("cookies") or e in studio:
            continue
        nhom.setdefault((a["tab"], a["hop_thu"]["kieu"], a["status"]), []).append((r.get("luc") or 0, e))
    hang = [sorted(v, reverse=True) for _, v in sorted(nhom.items(), key=lambda x: (x[0][2].lower() != "chưa dùng", -len(x[1])))]
    ra: list[str] = []
    while len(ra) < so and any(hang):
        for v in hang:
            if v and len(ra) < so:
                ra.append(v.pop(0)[1])
    return ra


def phan_loai(E, exc: Exception) -> str:
    s = str(exc)
    if isinstance(exc, E.MuseAuthError):
        return "Phiên đăng nhập hết hạn"
    if E.QUOTA_TEXT_RE.search(s):
        return "Hết hạn mức"
    if E.GEN_FAILED_RE.search(s):
        return "Muse báo tạo thất bại / dịch vụ không khả dụng"
    if E.REFUSAL_TEXT_RE.search(s):
        return "Muse từ chối / không khả dụng"
    if re.search(r"超时|timeout|timed out", s, re.I):
        return "Quá thời gian, không ra video"
    if "仅返回文本" in s:
        return "Muse chỉ trả lời chữ, không có video"
    return "Lỗi khác"


def luu_cookie(email: str, ck: dict, exp: dict):
    """Muse đổi cookie khi gia hạn: ghi lại để lần kiểm tra sau còn dùng được phiên."""
    kq = doc(F_KQ, None)
    if kq and email in kq and ck:
        kq[email]["cookies"], kq[email]["cookies_exp"] = ck, exp
        ghi(F_KQ, kq)


def thu(E, eng, email: str, ck: dict, exp: dict, prompt: str, cho: int) -> dict:
    r = {"email": email, "luc": int(time.time()), "prompt": prompt}
    t0 = time.time()
    try:
        try:
            moi = eng.renew_session_http(ck, exp, wake_vm=True)
            ck, exp = moi["cookies"], moi["cookies_exp"]
            luu_cookie(email, ck, exp)
        except E.MuseAuthError:
            raise
        except Exception as exc:  # noqa: BLE001
            r["canh_bao"] = f"gia hạn phiên: {str(exc)[:150]}"
        eng.start()
        t0 = time.time()
        v = eng.generate(ck, prompt, expect="video", timeout=cho, expires=exp, account_id=email)
        r.update(ket_qua="Tạo được video", file=v["path"], kich_thuoc=v["size"], giay=round(time.time() - t0),
                 w=v.get("w"), h=v.get("h"))
    except Exception as exc:  # noqa: BLE001
        r.update(ket_qua=phan_loai(E, exc), chi_tiet=str(exc)[:600], giay=round(time.time() - t0))
        try:
            png = eng.page.send("Page.captureScreenshot", {"format": "jpeg", "quality": 60}, timeout=30)
            r["anh"] = os.path.join(RA, "anh", re.sub(r"[^\w.-]", "_", email) + ".jpg")
            os.makedirs(os.path.dirname(r["anh"]), exist_ok=True)
            with open(r["anh"], "wb") as f:
                f.write(base64.b64decode(png["result"]["data"]))
        except Exception:  # noqa: BLE001
            r.pop("anh", None)
    vi = eng.vpn.ips.get(email) or {}
    r["mang"] = f"VPN {vi.get('loc')} {vi.get('ip')}" if eng.vpn.enabled else "IP thật"
    return r


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--email", help="danh sách email, cách nhau dấu phẩy")
    p.add_argument("--so", type=int, default=0, help="tự chọn N tài khoản Dùng được")
    p.add_argument("--prompt", default=PROMPT)
    p.add_argument("--cho", type=int, default=600, help="giây chờ tối đa mỗi video")
    p.add_argument("--vpn", choices=["us", "eu", "any"], help="đi qua Touch VPN (mặc định: IP thật)")
    p.add_argument("--phien", help="lấy phiên đăng nhập từ file ket-qua.json khác (mặc định: file kết quả kiểm tra chính)")
    a = p.parse_args()
    global F_KQ
    emails = [e.strip().lower() for e in (a.email or "").split(",") if e.strip()] or (chon(a.so) if a.so else [])
    studio = trong_studio()
    for e in [e for e in emails if e in studio]:
        print(f"Bỏ qua {che(e)}: đang nằm trong LUO Studio")
    emails = [e for e in emails if e not in studio]
    if not emails:
        sys.exit("Không có tài khoản nào để thử (dùng --email hoặc --so N)")

    os.makedirs(RA, exist_ok=True)
    os.environ.update(MUSE2API_HOME=RA, MUSE2API_CDP_PORT=str(CDP_PORT), MUSE2API_PROFILE_ROOT=os.path.join(RA, "profile"))
    sys.path.insert(0, os.path.join(GOC, "app", "luo-muse-api"))      # trước thư mục này: hai bên đều có vpn.py
    sys.path[:] = [x for x in sys.path if os.path.abspath(x or ".") != HERE]
    sys.modules.pop("vpn", None)
    import config
    import engine as E
    config.CFG.ensure_dirs()
    logging.basicConfig(filename=os.path.join(RA, "thu-video.log"), level=logging.INFO, encoding="utf-8",
                        format="%(asctime)s %(levelname)s %(message)s")
    f_vpn = os.path.join(config.CFG.data_dir, "vpn.json")
    ghi(f_vpn, {**doc(f_vpn, {}), "enabled": bool(a.vpn), "region": a.vpn or "us", "daily": False})
    ext = os.path.join(config.CFG.data_dir, "touchvpn", "ext")
    ext_studio = os.path.join(GOC, "userdata", "api", "data", "touchvpn", "ext")
    if a.vpn and not os.path.isdir(ext) and os.path.isdir(ext_studio):
        shutil.copytree(ext_studio, ext)           # dùng bản tiện ích Studio đã có, khỏi tải lại
    eng = E.MuseEngine(config.CFG)
    ket_qua = doc(F_RA, [])
    if a.phien:
        F_KQ = os.path.abspath(a.phien)
    print(f"Thử tạo video trên {len(emails)} tài khoản ({'Touch VPN ' + a.vpn if a.vpn else 'IP thật'})")
    try:
        for i, e in enumerate(emails, 1):
            acc = doc(F_KQ, {}).get(e) or {}
            if not acc.get("cookies"):
                print(f"[{i}/{len(emails)}] {che(e)}: chưa có phiên đăng nhập, chạy kiem_tra.py trước")
                continue
            if a.vpn and acc.get("vpn_loc"):
                eng.vpn.assign(e, acc["vpn_loc"])        # cùng nơi với lúc đăng nhập
            print(f"[{i}/{len(emails)}] {che(e)} ...", flush=True)
            try:
                r = thu(E, eng, e, acc["cookies"], acc.get("cookies_exp") or {}, a.prompt, a.cho)
            finally:
                eng.close_current_page(dispose=True)
            ket_qua.append(r)
            ghi(F_RA, ket_qua)
            print(f"    {r['ket_qua']} · {r['giay']}s · {r['mang']}")
            if r.get("chi_tiet"):
                print("    " + r["chi_tiet"][:300].replace("\n", " "))
    finally:
        eng.stop()
        shutil.rmtree(os.path.join(RA, "profile"), ignore_errors=True)


if __name__ == "__main__":
    main()
