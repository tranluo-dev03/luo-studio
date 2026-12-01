"""Nạp dần video của các dự án xe tải vào hàng đợi LUO Studio sao cho các video KHÔNG phải BBQ chạy cùng lúc không quá --toi-da (mặc định 5):
luồng còn lại của Studio (đang đặt 6) luôn trống cho dự án BBQ (người dùng, 01/12/2026).
    .venv\\Scripts\\python.exe SAMPLE\\f367a5ff-canh-sat-chan-xe-tai\\cong-cu\\nap_hang_doi.py <file danh sách.json> [--toi-da 5]
File danh sách: [{"project": id, "variant": tên}, ...] theo thứ tự ưu tiên; mục phải được thêm vào hàng đợi trước (queue/add).
Studio khởi động lại: video đang chạy dở được chạy tiếp. Video người dùng tự dừng, hoặc lỗi hẳn: không tự chạy lại (ghi nhật ký);
mục có "chay_lai": <giờ epoch> thì chạy lại video bị dừng TRƯỚC mốc đó.
Nhật ký: <file danh sách>.log. Muốn ngừng nạp: tạo file <file danh sách>.dung (video đang chạy vẫn chạy nốt). Hết việc thì tự thoát."""
import argparse
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))


def doc(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def goi(path, body=None):
    url = doc(os.path.join(ROOT, "userdata", "running.json"))["studio_url"]
    r = urllib.request.Request(url + path, data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=60))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("danh_sach")
    ap.add_argument("--toi-da", type=int, default=5)
    ap.add_argument("--ngat", type=int, default=4, help="số video lỗi hẳn thì ngừng nạp")
    a = ap.parse_args()
    bat_dau = time.time()
    muc = [(m["project"], m["variant"]) for m in doc(a.danh_sach)]
    goc = os.path.splitext(os.path.abspath(a.danh_sach))[0]
    ds_log, ds_dung, ds_tt = goc + ".log", goc + ".dung", goc + ".trang-thai.json"
    import msvcrt
    khoa = open(goc + ".khoa", "a+")
    try:
        khoa.seek(0)
        msvcrt.locking(khoa.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        sys.exit("Đã có một tiến trình nạp khác chạy danh sách này")
    da_chay = set(doc(ds_tt)["da_chay"]) if os.path.exists(ds_tt) else set()
    da_bao, mat_studio, lai = set(), False, {}

    def ghi(msg):
        line = time.strftime("%d/%m %H:%M:%S ") + msg
        with open(ds_log, "a", encoding="utf-8") as f:
            f.write(line + "\n")
        if sys.stdout:
            try:
                print(line, flush=True)
            except OSError:
                pass

    ghi(f"Bắt đầu nạp {len(muc)} video, tối đa {a.toi_da} video ngoài BBQ cùng lúc (tiến trình {os.getpid()})")
    while not os.path.exists(ds_dung):
        try:
            q = goi("api/queue")["items"]
        except Exception as ex:  # noqa: BLE001 - Studio tắt / đang khởi động: chờ
            if not mat_studio:
                ghi(f"[!] không gọi được Studio, chờ: {str(ex)[:120]}")
                mat_studio = True
            time.sleep(60)
            continue
        mat_studio = False
        try:   # đọc lại danh sách mỗi vòng: thêm / đổi thứ tự được khi đang chạy
            ds = doc(a.danh_sach)
            muc = [(m["project"], m["variant"]) for m in ds]
            lai = {(m["project"], m["variant"]): m["chay_lai"] for m in ds if m.get("chay_lai")}   # chạy lại video đã bị dừng trước mốc này
        except (OSError, ValueError):
            pass
        theo ={(i["project"], i["variant"]): i for i in q if i.get("kind") == "gen"}
        dang = sum(1 for i in q if i.get("kind") == "gen" and i["state"] in ("running", "waiting") and "BBQ" not in i["project"].upper())
        cho, con = [], 0
        for k in muc:
            ten = f"{k[0]} / {k[1]}"
            i = theo.get(k)
            if i is None:   # người dùng đã xoá khỏi hàng đợi: bỏ qua
                if ten not in da_bao:
                    ghi(f"[!] không còn trong hàng đợi (bỏ qua): {ten}")
                    da_bao.add(ten)
                continue
            st = i["state"]
            if st in ("running", "waiting"):
                con += 1
                da_chay.add(ten)
            elif st == "done":
                if ten in da_chay and ten not in da_bao:
                    ghi(f"xong: {ten}")
                    da_bao.add(ten)
            elif (st == "error" and float(i.get("ended") or 0) >= lai.get(k, 0)) or float(i.get("user_stop") or 0) > lai.get(k, 0):
                if ten not in da_bao:
                    ghi(f"[!] {'lỗi' if st == 'error' else 'người dùng đã dừng'} (không tự chạy lại): {ten} {str(i.get('error', ''))[:200]}")
                    da_bao.add(ten)
            else:   # queued chưa chạy, hoặc dở dang do Studio khởi động lại
                con += 1
                cho.append((ten, i["id"]))
        hong = sum(1 for k in muc if (theo.get(k) or {}).get("state") == "error" and float(theo[k].get("ended") or 0) > bat_dau)
        if hong >= a.ngat:   # lỗi dồn dập (vd. tài khoản bị chặn vùng): đừng đốt cả hàng đợi
            ghi(f"[!] {hong} video lỗi hẳn từ lúc bắt đầu nạp: NGỪNG nạp, kiểm tra tài khoản / mạng rồi chạy lại công cụ")
            return
        if cho and dang < a.toi_da:   # đọc lại sau 8 s: video đang tự xếp lại sau lỗi có lúc thoáng không ở running/waiting -> đếm thiếu, lấn luồng BBQ
            time.sleep(8)
            try:
                q2 = goi("api/queue")["items"]
            except Exception:  # noqa: BLE001
                continue
            dang = max(dang, sum(1 for i in q2 if i.get("kind") == "gen" and i["state"] in ("running", "waiting") and "BBQ" not in i["project"].upper()))
        for ten, iid in cho[: max(0, a.toi_da - dang)]:
            try:
                goi("api/queue/start", {"ids": [iid]})
                ghi(("chạy tiếp: " if ten in da_chay else "bắt đầu: ") + ten)
                da_chay.add(ten)
            except Exception as ex:  # noqa: BLE001
                ghi(f"[!] không bắt đầu được {ten}: {str(ex)[:150]}")
        with open(ds_tt, "w", encoding="utf-8") as f:
            json.dump({"da_chay": sorted(da_chay), "con_lai": con, "luc": time.time()}, f, ensure_ascii=False, indent=1)
        if not con:
            ghi("Hết việc.")
            return
        time.sleep(30)
    ghi("Thấy file .dung: ngừng nạp.")


if __name__ == "__main__":
    main()
