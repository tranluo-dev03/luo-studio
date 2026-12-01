"""Nhập bộ "Cảnh sát xe tải bối cảnh mới" (30 video 003 Talka AI + 30 video 005 Aiva AI) vào LUO Studio trên máy này.
Mở LUO Studio trước, rồi chạy ở thư mục gốc:
    .venv\\Scripts\\python.exe SAMPLE\\f367a5ff-canh-sat-chan-xe-tai\\cong-cu\\nhap_boi_canh.py            # cả 003 và 005
    ... nhap_boi_canh.py 003                                                                              # chỉ một app
    ... nhap_boi_canh.py --thu                                                                            # chỉ kiểm tra file, không đụng Studio
Chỉ TẠO loại dự án + dự án, KHÔNG gen. Dự án đã có (trùng tên) thì bỏ qua, không ghi đè. Chạy xong, trong Studio tick biến thể rồi Thêm vào hàng đợi.
Muốn luôn chừa 1 luồng cho dự án khác: xem nap_hang_doi.py."""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
BC = os.path.join(ROOT, "SAMPLE", "f367a5ff-canh-sat-chan-xe-tai", "bien-the-boi-canh")
KICH_BAN = os.path.join(BC, "KICH-BAN-XE-TAI-BOI-CANH.txt")
LOAI = "f367a5ff-canh-sat-chan-xe-tai-boicanh"
TEN_LOAI = "Canh sat xe tai boi canh"
TEN_DU_AN = {"003": "Canh sat xe tai boi canh moi 003 Talka AI", "005": "Canh sat xe tai boi canh moi 005 Aiva AI"}
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def doc(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def kiem_file(apps):
    """Các file bộ này cần phải có đủ trên máy; trả về (kịch bản, {app: biến thể})."""
    thieu = [p for p in [KICH_BAN] + [os.path.join(ROOT, "app", "production", "types", LOAI, n) for n in ("gen.py", "post.py", "config.json")] if not os.path.isfile(p)]
    bt = {}
    for a in apps:
        bt[a] = doc(os.path.join(BC, f"BIEN-THE-BOI-CANH-{a}.json"))
        for v in bt[a]:
            for items in v.get("refs", {}).values():
                thieu += [os.path.join(ROOT, x) for x in items if x.startswith("SAMPLE/") and not os.path.isfile(os.path.join(ROOT, x))]
    if thieu:
        sys.exit("Thiếu file (đã Cập nhật chưa?):\n  " + "\n  ".join(sorted(set(thieu))))
    with open(KICH_BAN, encoding="utf-8-sig") as f:
        return f.read(), bt


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("app", nargs="*", help="003 và / hoặc 005; mặc định cả hai")
    ap.add_argument("--thu", action="store_true")
    a = ap.parse_args()
    apps = a.app or ["003", "005"]
    if set(apps) - set(TEN_DU_AN):
        ap.error("app chỉ nhận 003 hoặc 005")
    kich_ban, bt = kiem_file(apps)
    for k in apps:
        print(f"{TEN_DU_AN[k]}: {len(bt[k])} biến thể, đủ file")
    if a.thu:
        print("(--thu) không gọi Studio.")
        return
    try:
        url = doc(os.path.join(ROOT, "userdata", "running.json"))["studio_url"]
    except (OSError, ValueError, KeyError):
        sys.exit("LUO Studio chưa chạy: mở ứng dụng trước rồi chạy lại.")

    def goi(path, body=None, method=None):
        r = urllib.request.Request(url + path, data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method=method)
        try:
            return json.load(urllib.request.urlopen(r, timeout=600))
        except urllib.error.HTTPError as ex:
            sys.exit(f"Studio từ chối {path}: {ex.read().decode('utf-8', 'replace')[:300]}")
        except urllib.error.URLError as ex:
            sys.exit(f"Không gọi được LUO Studio ({ex.reason}): mở ứng dụng rồi chạy lại.")

    co = {p["name"]: p["id"] for p in goi("api/boot")["projects"]}   # GET api/projects trả rỗng; danh sách dự án nằm ở api/boot
    can = [k for k in apps if TEN_DU_AN[k] not in co]
    for k in apps:
        if k not in can:
            print(f"Đã có dự án \"{TEN_DU_AN[k]}\" ({co[TEN_DU_AN[k]]}): giữ nguyên, không ghi đè.")
    if not can:
        return
    tid = next((t["id"] for t in goi("api/types") if t.get("name") == TEN_LOAI), None)
    if tid:
        goi("api/types/" + tid, {"script": kich_ban}, "PUT")
        print(f"Cập nhật loại dự án có sẵn {tid}")
    else:
        t = goi("api/types", {"name": TEN_LOAI, "script": kich_ban})
        if t.get("error"):
            sys.exit("Studio từ chối kịch bản: " + t["error"])
        tid = t["id"]
        print(f"Đã tạo loại dự án {tid}")
    for k in can:
        print(f"Đang tạo \"{TEN_DU_AN[k]}\" (lần đầu máy này tải ảnh kho từ Drive nên hơi lâu)…", flush=True)
        p = goi("api/projects", {"name": TEN_DU_AN[k], "template": tid, "variants": bt[k]})
        loi = [(v["name"], key, it["error"]) for v in p.get("variants", []) for key, items in (v.get("refs") or {}).items() for it in items if isinstance(it, dict) and it.get("error")]
        print(f"  xong: {p['id']}, {len(p.get('variants', []))} biến thể, ảnh tham chiếu lỗi: {len(loi)}")
        for x in loi[:10]:
            print("   [!]", *x)
        if loi:
            print("  Ảnh lỗi thường do chưa tải được kho: kiểm tra mạng, xoá dự án vừa tạo trong Studio rồi chạy lại.")
    print("Chưa gen. Mở LUO Studio → dự án vừa tạo → chọn Thương hiệu nếu cần → tick biến thể → Thêm vào hàng đợi.")


if __name__ == "__main__":
    main()
