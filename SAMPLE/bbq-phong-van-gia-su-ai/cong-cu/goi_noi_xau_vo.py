"""GỌI dự án "Nói xấu vợ" (đủ 2 phần: video chính + phần cuối = 57 cảnh) MỘT LẦN là chạy hết, ra video đầy đủ.
  .venv\\Scripts\\python.exe SAMPLE\\bbq-phong-van-gia-su-ai\\cong-cu\\goi_noi_xau_vo.py [--uu-tien] [--khong-chay] [--khong-tai-dung]

Việc làm, theo thứ tự (chạy lại nhiều lần vẫn an toàn):
 1. Sinh lại kịch bản + biến thể từ tao_kich_ban.py / tao_bien_the.py rồi chạy kiem_loi_gop_y.py: còn lỗi góp ý cũ quay lại thì DỪNG.
 2. Tìm Studio đang chạy (userdata/running.json, thiếu thì dò cổng của tiến trình Studio).
 3. Chưa có dự án "Nói xấu vợ" thì tạo (loại "Nói xấu vợ (đủ 2 phần)"); có rồi thì nạp lại kịch bản + biến thể nếu khác (chỉ khi không đang chạy).
 4. Lần đầu (thư mục chạy còn trống): tái dùng clip đã gen ở dự án cũ "3011 BBQ nói xấu vợ" + "phần cuối (cảnh 48-57)"; cảnh nào đã ĐỔI LỜI so với dự án cũ
    (và cảnh nối khung ngay sau nó) bị xoá để gen lại, giữ khung đầu của cảnh đó.
 5. Thêm vào hàng đợi và chạy. --uu-tien: đưa lên đầu hàng chờ (rút các mục chờ khác rồi xếp lại sau). --khong-chay: chỉ chuẩn bị.
Dự án cũ đang chạy thì KHÔNG tái dùng clip (clip còn dở); chờ nó xong hoặc dùng --khong-tai-dung (gen từ đầu)."""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(GOC, "..", ".."))
PY = sys.executable
TEN_DU_AN, TEN_LOAI, VN = "Nói xấu vợ", "Nói xấu vợ (đủ 2 phần)", "bbq-goc-lucia"
DU_AN_CU = "BBQ-phong-van-gia-su-AI---Talka-9952"      # video chính cũ (47 cảnh)
RA = "3011-BBQ-noi-xau-vo---phan-cuoi-canh-48-57-*"    # phần cuối cũ (10 cảnh)
KB, BT = os.path.join(GOC, "KICH-BAN-BBQ-PHONG-VAN.txt"), os.path.join(GOC, "BIEN-THE-BBQ-PHONG-VAN.json")
BO_QUA = {"raw.mp4", "final.mp4", "scenes.json", "variant.json", "phan.json", "script.txt", VN + ".mp4"}


def chay(*cmd):
    r = subprocess.run([PY, "-X", "utf8", *cmd], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, (r.stdout + r.stderr).strip()


def tim_studio():
    p = os.path.join(ROOT, "userdata", "running.json")
    cands = []
    if os.path.exists(p):
        cands.append(json.load(open(p, encoding="utf-8"))["studio_url"].rstrip("/"))
    try:   # running.json bị mất (đã gặp 01/12): dò cổng nghe của pythonw đang chạy launcher
        ps = ("$ids=(Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\").ProcessId; "
              "Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object { $ids -contains $_.OwningProcess } | ForEach-Object { $_.LocalPort }")
        out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=60).stdout.split()
        cands += [f"http://127.0.0.1:{x}" for x in out if x != "18610"]
    except Exception:  # noqa: BLE001
        pass
    for u in cands:
        try:
            urllib.request.urlopen(u + "/api/queue", timeout=20)
            return u
        except Exception:  # noqa: BLE001
            continue
    sys.exit("Studio chưa mở (hoặc không tìm thấy cổng). Mở LUO Studio rồi gọi lại.")


class Studio:
    def __init__(self, url):
        self.url = url

    def api(self, method, path, body=None):
        req = urllib.request.Request(self.url + path, data=None if body is None else json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"}, method=method)
        return json.load(urllib.request.urlopen(req, timeout=300))


def doc_van_ban(p):
    return open(p, encoding="utf-8").read().replace("\r\n", "\n")


def canh_noi(script):
    """Số cảnh (phần 1, số riêng) nối khung cuối cảnh trước."""
    p1 = script[:script.index("\n===== PHAN 2")]
    khoi = re.split(r"(?m)^(?=CẢNH \d+ \()", p1)
    return {int(re.match(r"CẢNH (\d+)", b).group(1)) for b in khoi if b.startswith("CẢNH") and "\nKhung đầu: Chính là khung cuối" in b}


def tai_dung(moi_run, cu_run, rieng_run, bien_the_cu, bien_the_moi, script):
    """Chép clip đã gen sang thư mục chạy mới; xoá cảnh đã đổi lời (và cảnh nối khung ngay sau)."""
    def bo(d, names):
        return [x for x in names if x in BO_QUA]
    shutil.copytree(cu_run, moi_run, ignore=bo)
    print(f"  đã chép clip dự án cũ ({sum(len(f) for _, _, f in os.walk(moi_run))} file)")
    rc, out = chay(os.path.join(HERE, "phan3_rieng.py"), "ghep", rieng_run, moi_run)
    print("  " + out.splitlines()[-1] if out else "  (ghép phần cuối: không có thông báo)")
    doi = sorted(n for n, (a, b) in enumerate(zip(bien_the_cu["LUOT"], bien_the_moi["LUOT"]), 1) if n <= 47 and a.get("text") != b.get("text"))
    noi = canh_noi(script)
    xoa = set(doi)
    for n in doi:                     # cảnh nối khung phía sau cũng phải gen lại
        if n + 1 in noi:
            xoa.add(n + 1)
    giu_khung = {n for n in doi if n <= 30 and n not in noi}   # cảnh có khung đầu riêng: giữ khung, chỉ gen lại video
    n_xoa = 0
    for g in sorted(xoa):
        phan, local = ("phan1", g) if g <= 30 else ("phan2", g - 30)
        for d, ten in ((os.path.join(moi_run, phan), local), (moi_run, g)):
            if not os.path.isdir(d):
                continue
            for f in os.listdir(d):
                if not re.match(rf"scene{ten}_", f):
                    continue
                if g in giu_khung and g <= 30 and (f == f"scene{ten}_start.png" or (d == moi_run and f == f"scene{ten}_cut.mp4")):
                    continue          # giữ khung đầu và mốc ở thư mục chạy: chỉ gen lại video
                os.remove(os.path.join(d, f))
                n_xoa += 1
    print(f"  lời đổi ở cảnh {doi}: xoá {n_xoa} file của cảnh {sorted(xoa)} để gen lại (giữ khung đầu: {sorted(giu_khung)})")


def main():
    uu_tien, khong_chay, khong_tai_dung = "--uu-tien" in sys.argv, "--khong-chay" in sys.argv, "--khong-tai-dung" in sys.argv
    # 1. sinh lại + kiểm lỗi góp ý
    for f in ("tao_bien_the.py", "tao_kich_ban.py"):
        rc, out = chay(os.path.join(HERE, f))
        if rc:
            sys.exit(f"{f} lỗi:\n{out}")
    rc, out = chay(os.path.join(HERE, "kiem_loi_gop_y.py"))
    print(out.splitlines()[-1])
    if rc:
        sys.exit("Có lỗi góp ý cũ quay lại, dừng:\n" + out)
    script = doc_van_ban(KB)
    variants = json.load(open(BT, encoding="utf-8"))
    st = Studio(tim_studio())
    print("Studio:", st.url)
    boot = st.api("GET", "/api/boot")
    # 2-3. loại + dự án
    loai = next((t for t in boot["types"] if t["name"] == TEN_LOAI), None)
    du_an = next((p for p in boot["projects"] if p["name"] == TEN_DU_AN), None)
    q = st.api("GET", "/api/queue")["items"]
    dang_chay = lambda pid: [x for x in q if x["project"] == pid and x["state"] in ("running", "waiting")]
    if du_an and dang_chay(du_an["id"]):
        print("Dự án đang chạy hoặc chờ chạy, không nạp lại kịch bản.")
        pid = du_an["id"]
    elif du_an:
        tid = st.api("GET", "/api/projects/" + du_an["id"])["template"]
        t = st.api("PUT", "/api/types/" + tid, {"script": script})
        assert not t.get("error"), t.get("error")
        cur = st.api("GET", "/api/projects/" + du_an["id"])["variants"]
        if "POS_DAY" in cur[0]:
            variants[0].setdefault("POS_DAY", cur[0]["POS_DAY"])
        st.api("PUT", "/api/projects/" + du_an["id"], {"variants": variants})
        pid = du_an["id"]
        print("Đã nạp lại kịch bản + biến thể vào dự án", pid)
    else:
        if loai:
            tid = loai["id"]
            t = st.api("PUT", "/api/types/" + tid, {"script": script})
        else:
            t = st.api("POST", "/api/types", {"name": TEN_LOAI, "script": script})
            tid = t["id"]
        assert not t.get("error"), t.get("error")
        p = st.api("POST", "/api/projects", {"name": TEN_DU_AN, "template": tid, "variants": variants})
        pid = p["id"]
        bad = [(k, it.get("error")) for v in p["variants"] for k, items in (v.get("refs") or {}).items()
               for it in (items if isinstance(items, list) else [items]) if isinstance(it, dict) and it.get("error")]
        print("Đã tạo dự án", pid, "| ảnh tham chiếu lỗi:", bad or "không")
    # 4. tái dùng clip
    moi_run = os.path.join(ROOT, "userdata", "studio", "runs", pid, VN)
    cu_run = os.path.join(ROOT, "userdata", "studio", "runs", DU_AN_CU, VN)
    rieng = glob.glob(os.path.join(ROOT, "userdata", "studio", "runs", RA, "*phan3"))
    if not khong_tai_dung and not os.path.isdir(moi_run) and os.path.isdir(cu_run) and rieng:
        if [x for x in q if x["project"] == DU_AN_CU and x["state"] in ("running", "waiting")]:
            print("Dự án cũ vẫn đang chạy: chưa tái dùng clip (chờ nó xong rồi gọi lại, hoặc --khong-tai-dung để gen từ đầu).")
        else:
            cu = next(p for p in (st.api("GET", "/api/projects/" + DU_AN_CU),))["variants"][0]
            print("Tái dùng clip đã gen:")
            tai_dung(moi_run, cu_run, rieng[0], cu, variants[0], script)
    elif os.path.isdir(moi_run):
        print("Thư mục chạy đã có, giữ nguyên clip hiện có.")
    if khong_chay:
        print("Đã chuẩn bị xong, CHƯA chạy (--khong-chay).")
        return
    # 5. hàng đợi + chạy
    q = st.api("GET", "/api/queue")["items"]
    it = next((x for x in q if x["project"] == pid and x["variant"] == VN), None)
    if not it:
        iid = st.api("POST", "/api/queue/add", {"project": pid, "variants": [VN]})["ids"][0]
    else:
        iid = it["id"]
    if not it or it["state"] not in ("running", "waiting"):
        st.api("POST", "/api/queue/start", {"ids": [iid]})
    print("Đã chạy:", iid)
    if uu_tien:
        time.sleep(2)
        khac = [x["id"] for x in st.api("GET", "/api/queue")["items"] if x["state"] == "waiting" and x["id"] != iid]
        st.api("POST", "/api/stop", {"ids": khac})
        time.sleep(3)
        st.api("POST", "/api/queue/start", {"ids": khac})
        print(f"Đã đưa lên đầu hàng chờ (rút và xếp lại {len(khac)} mục chờ khác).")


if __name__ == "__main__":
    main()
