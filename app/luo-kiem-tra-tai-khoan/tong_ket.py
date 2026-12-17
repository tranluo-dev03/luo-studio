"""Tạo file Excel tổng kết userdata/kiem-tra-tai-khoan/tong-ket.xlsx từ kết quả kiểm tra.

Chạy:  python app/luo-kiem-tra-tai-khoan/tong_ket.py
Chỉ dùng thư viện chuẩn; file không kèm cookie / token.
"""
import datetime as dt
import os
import re
import sys
import time
import zipfile
from collections import Counter
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kiem_tra  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
K = kiem_tra.Kho()
K.tai_sheet()
if K.loi_sheet or not K.accs:
    sys.exit(f"Không đọc được sheet: {K.loi_sheet}")
H = K.hang()
HOM_NAY = dt.date.today()
TAB = {"Trang tính1": "Tab đầu", "taikhoan": "taikhoan"}
CHUA = {"", "Hộp thư đòi captcha", "Không có mã", "Hộp thư lỗi"}
HET = {"Hết hạn mức", "Không Connected"}
NEN = {
    "Dùng được": "Dùng được",
    "Hết hạn mức": "Chờ reset rồi kiểm lại",
    "Không Connected": "Đã hết hạn mức tuần: chờ reset rồi kiểm lại",
    "Bị disconnect": "Loại khỏi danh sách dùng",
    "Bị xoá": "Loại khỏi danh sách dùng",
    "Check human": "Mở bằng tay, tự xác minh người thật",
    "Bắt verify": "Mở bằng tay, tự xác minh tài khoản",
    "Chờ chọn Meta Account": "Mở bằng tay, tự chọn cách tiếp tục",
    "Whitelist": "Đang ở danh sách chờ, chưa dùng được",
    "Lỗi khác": "Chạy lại, vẫn lỗi thì mở bằng tay",
    "Hộp thư đòi captcha": "Chạy lại sau",
    "Không có mã": "Chạy lại sau",
    "Hộp thư lỗi": "Chạy lại sau",
    "": "Chưa chạy",
}
MUC = ["Từ 500M", "100M – 500M", "Dưới 100M", "Đã hết", "Không rõ"]
NHOM = ["Dùng được", "Hết hạn mức", "Bị disconnect", "Check human", "Lỗi khác", "Chưa kiểm"]


def so_token(h):
    m = re.match(r"([\d.]+)\s*([KMB]?)", h["them_con"] or "")
    return float(m.group(1)) * {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[m.group(2)] if m else None


def muc_token(h):
    t = so_token(h)
    return MUC[4] if t is None else MUC[3] if t == 0 else MUC[2] if t < 1e8 else MUC[1] if t < 5e8 else MUC[0]


def nhom(h):
    """Nhóm gọn dùng cho bảng tổng quan."""
    k = h["nhan"]
    if k in CHUA:
        return "Chưa kiểm"
    if k in HET:
        return "Hết hạn mức"
    return k if k in ("Dùng được", "Bị disconnect", "Check human") else "Lỗi khác"


def qua_reset(h):
    """"Nov 28" -> đã tới ngày reset chưa (so với hôm nay)."""
    try:
        d = dt.datetime.strptime(f"{h['reset']} {HOM_NAY.year}", "%b %d %Y").date()
    except ValueError:
        return ""
    if (d - HOM_NAY).days < -180:      # reset sang năm sau
        d = d.replace(year=d.year + 1)
    return "Đã tới ngày reset" if d <= HOM_NAY else f"Còn {(d - HOM_NAY).days} ngày"


def luc(h):
    return time.strftime("%d/%m %H:%M", time.localtime(h["luc"])) if h["luc"] else ""


# cột của các trang danh sách: tên -> (độ rộng, giá trị)
COT = {
    "Email": (36, lambda h: h["email"]),
    "Tab": (10, lambda h: TAB.get(h["tab"], h["tab"])),
    "Lô": (16, lambda h: h["lo"]),
    "User": (14, lambda h: h["user"]),
    "Trạng thái (sheet)": (19, lambda h: h["status"] or "(trống)"),
    "Device": (11, lambda h: h["device"]),
    "Ghi chú (sheet)": (24, lambda h: h["ghi_chu"]),
    "Hộp thư": (11, lambda h: h["hop_thu"]),
    "Nhóm": (15, nhom),
    "Kết quả": (23, lambda h: h["nhan"] or "Chưa kiểm tra"),
    "% tuần đã dùng": (17, lambda h: "" if h["tuan"] is None else h["tuan"]),
    "Token thêm còn": (18, lambda h: h["them_con"]),
    "Mức token": (14, lambda h: muc_token(h) if h["nhan"] == "Dùng được" else ""),
    "Ngày reset": (13, lambda h: h["reset"]),
    "So với hôm nay": (19, qua_reset),
    "Nên làm": (42, lambda h: NEN.get(h["nhan"], "")),
    "Chi tiết": (70, lambda h: h["chi_tiet"]),
    "Kiểm tra lúc": (15, luc),
}


# ---------------------------------------------------------------- ghi xlsx
def ten_cot(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def o(ref, v, st=0, f=None):
    s = f' s="{st}"' if st else ""
    if f is not None:
        return f'<c r="{ref}"{s}><f>{escape(f)}</f><v>{v}</v></c>'
    if isinstance(v, (int, float)):
        return f'<c r="{ref}"{s}><v>{v}</v></c>'
    v = "".join(c for c in str(v or "") if c in "\t\n" or ord(c) >= 32)
    return f'<c r="{ref}"{s} t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>'


def trang(rows, rong, dong_bang=0, loc="", gop=(), cao=None):
    cols = "".join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(rong, 1))
    pane = (f'<pane ySplit="{dong_bang}" topLeftCell="A{dong_bang + 1}" activePane="bottomLeft" state="frozen"/>'
            if dong_bang else "")
    cao = cao or {}
    data = "".join(f'<row r="{n}"' + (f' ht="{cao[n]}" customHeight="1"' if n in cao else "") + f'>{"".join(cells)}</row>'
                   for n, cells in enumerate(rows, 1))
    luoi = "" if dong_bang else ' showGridLines="0"'
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            f'<sheetViews><sheetView workbookViewId="0"{luoi}>{pane}</sheetView></sheetViews>'
            f'<cols>{cols}</cols><sheetData>{data}</sheetData>'
            + (f'<autoFilter ref="{loc}"/>' if loc else "")
            + (f'<mergeCells count="{len(gop)}">' + "".join(f'<mergeCell ref="{g}"/>' for g in gop) + "</mergeCells>"
               if gop else "")
            + '<pageMargins left="0.5" right="0.5" top="0.6" bottom="0.6" header="0.3" footer="0.3"/>'
            + '<pageSetup paperSize="9" orientation="landscape" fitToHeight="0"/>'
            + "</worksheet>")


def trang_ds(hang, cot):
    rows = [[o(f"{ten_cot(i)}1", c, 1) for i, c in enumerate(cot)]]
    for n, h in enumerate(hang, 2):
        rows.append([o(f"{ten_cot(i)}{n}", COT[c][1](h)) for i, c in enumerate(cot)])
    return trang(rows, [COT[c][0] for c in cot], 1, f"A1:{ten_cot(len(cot) - 1)}{len(hang) + 1}")


thu_tu_tt = {"Chưa dùng": 0, "": 1, "Đang sử dụng": 2, "Bị xóa": 3}
sap = lambda L: sorted(L, key=lambda h: (thu_tu_tt.get(h["status"], 9), h["tab"] != "taikhoan", h["lo"], h["email"].lower()))
# tài khoản dùng được: "Chưa dùng" trước, rồi ít dùng hạn mức tuần, nhiều token thêm
dung = sorted(sap([h for h in H if h["nhan"] == "Dùng được"]),
              key=lambda h: (thu_tu_tt.get(h["status"], 9), h["tuan"] or 0, -(so_token(h) or 0)))
het = sap([h for h in H if h["nhan"] in HET])
loi = sorted([h for h in H if h["nhan"] not in HET | CHUA | {"Dùng được"}], key=lambda h: (h["nhan"], h["lo"], h["email"].lower()))
chua = sorted([h for h in H if h["nhan"] in CHUA], key=lambda h: (h["nhan"] == "", h["lo"], h["email"].lower()))
assert len(dung) + len(het) + len(loi) + len(chua) == len(H)

CHUNG = ["Email", "Tab", "Lô", "User", "Trạng thái (sheet)", "Device"]
ds_trang = [
    ("Dùng được", dung, CHUNG + ["% tuần đã dùng", "Token thêm còn", "Mức token", "Ngày reset", "Hộp thư", "Kiểm tra lúc"]),
    ("Hết hạn mức", het, CHUNG + ["Kết quả", "% tuần đã dùng", "Token thêm còn", "Ngày reset", "So với hôm nay", "Kiểm tra lúc"]),
    ("Lỗi", loi, CHUNG + ["Kết quả", "Nên làm", "Chi tiết", "Kiểm tra lúc"]),
    ("Chưa kiểm", chua, CHUNG + ["Hộp thư", "Kết quả", "Nên làm", "Kiểm tra lúc"]),
    ("Tất cả", H, list(COT)),
]

# ---------------------------------------------------------------- trang tổng quan (số đếm là công thức trỏ về "Tất cả")
cot_tc = list(COT)


def vung(c):
    x = ten_cot(cot_tc.index(c))
    return f"'Tất cả'!${x}$2:${x}${len(H) + 1}"


rows, gop, cao = [], [], {}


def them(*cells):
    """Mỗi ô: (giá trị, kiểu[, công thức])."""
    n = len(rows) + 1
    rows.append([o(f"{ten_cot(i)}{n}", *c) for i, c in enumerate(cells)])
    return n


def muc(ten):
    them()
    cao[them((ten, 2))] = 22


def dong_tong(dau, gia_tri, duoi=()):
    cuoi = len(rows)
    them(("Tổng", 6), *[(v, 6, f"SUM({ten_cot(i)}{dau}:{ten_cot(i)}{cuoi})") for i, v in enumerate(gia_tri, 1)], *duoi)


def khoang(tab):
    L = [h["luc"] for h in H if h["tab"] == tab and h["luc"]]
    if not L:
        return "chưa kiểm"
    a, b = (time.strftime("%d/%m", time.localtime(x)) for x in (min(L), max(L)))
    return a if a == b else f"{a} đến {b}"


cao[them(("Tổng kết tài khoản Muse", 7))] = 28
them((f"Lập lúc {time.strftime('%d/%m/%Y %H:%M')} · tab taikhoan kiểm {khoang('taikhoan')} · "
      f"tab đầu kiểm {khoang('Trang tính1')}", 8))
them()
them(("Tổng tài khoản", 1), ("Dùng được", 1), ("Hết hạn mức", 1), ("Lỗi", 1), ("Chưa kiểm", 1))
so = Counter(nhom(h) for h in H)
dem_nhom = lambda ten: f'COUNTIF({vung("Nhóm")},"{ten}")'
loi_nhom = ("Bị disconnect", "Check human", "Lỗi khác")
cao[them((len(H), 9, f"COUNTA({vung('Email')})"), (so["Dùng được"], 10, dem_nhom("Dùng được")),
         (so["Hết hạn mức"], 11, dem_nhom("Hết hạn mức")),
         (sum(so[x] for x in loi_nhom), 12, "+".join(dem_nhom(x) for x in loi_nhom)),
         (so["Chưa kiểm"], 13, dem_nhom("Chưa kiểm")))] = 40

# 1. theo lô
muc("1. Theo lô")
dau = them(("Tab · Lô", 1), ("Tổng", 1), *[(x, 1) for x in NHOM])
so_lo = lambda k, g=None: sum(1 for h in H if (h["tab"], h["lo"]) == k and (g is None or nhom(h) == g))
for tab, ten in sorted({(h["tab"], h["lo"]) for h in H}, key=lambda k: (k[0] != "taikhoan", -so_lo(k, "Dùng được"), k[1])):
    n = len(rows) + 1
    loc_lo = f'{vung("Tab")},"{TAB.get(tab, tab)}",{vung("Lô")},"{ten}"'
    them((f"{TAB.get(tab, tab)} · {ten}", 3), (so_lo((tab, ten)), 4, f"COUNTIFS({loc_lo})"),
         *[(so_lo((tab, ten), g), 5 if g == "Dùng được" else 4, f"COUNTIFS({loc_lo},{vung('Nhóm')},{ten_cot(i)}${dau})")
           for i, g in enumerate(NHOM, 2)])
dong_tong(dau + 1, [len(H)] + [so[g] for g in NHOM])

# 2. dùng được theo token thêm
muc("2. Tài khoản dùng được, theo token thêm còn lại")
dau = them(("Trạng thái trên sheet", 1), *[(m, 1) for m in MUC], ("Tổng", 1))
for tt in sorted({h["status"] for h in dung}, key=lambda x: thu_tu_tt.get(x, 9)):
    n = len(rows) + 1
    dem = [sum(1 for h in dung if h["status"] == tt and muc_token(h) == m) for m in MUC]
    them((tt or "(trống)", 3),
         *[(v, 4, f'COUNTIFS({vung("Trạng thái (sheet)")},$A{n},{vung("Mức token")},{ten_cot(i)}${dau})')
           for i, v in enumerate(dem, 1)],
         (sum(dem), 5, f"SUM(B{n}:{ten_cot(len(MUC))}{n})"))
dong_tong(dau + 1, [sum(muc_token(h) == m for h in dung) for m in MUC] + [len(dung)])

# 3. kết quả chi tiết
muc("3. Chi tiết kết quả")
dau = them(("Kết quả", 1), ("Tab taikhoan", 1), ("Tab đầu", 1), ("Tổng", 1), ("Nên làm", 1), ("", 1), ("", 1), ("", 1))
gop.append(f"E{dau}:H{dau}")
nhan = lambda h: h["nhan"] or "Chưa kiểm tra"
for ten, tong in sorted(Counter(nhan(h) for h in H).items(),
                        key=lambda x: (x[0] != "Dùng được", x[0] == "Chưa kiểm tra", -x[1])):
    n = len(rows) + 1
    a = sum(1 for h in H if h["tab"] == "taikhoan" and nhan(h) == ten)
    them((ten, 3), (a, 4, f'COUNTIFS({vung("Kết quả")},$A{n},{vung("Tab")},"taikhoan")'),
         (tong - a, 4, f'COUNTIFS({vung("Kết quả")},$A{n},{vung("Tab")},"Tab đầu")'),
         (tong, 5 if ten == "Dùng được" else 4, f"B{n}+C{n}"),
         (NEN.get("" if ten == "Chưa kiểm tra" else ten, ""), 4), ("", 4), ("", 4), ("", 4))
    gop.append(f"E{n}:H{n}")
tk = sum(1 for h in H if h["tab"] == "taikhoan")
dong_tong(dau + 1, [tk, len(H) - tk, len(H)])

# lưu ý
muc("Lưu ý")
da_toi = sum(1 for h in het if qua_reset(h) == "Đã tới ngày reset")
chua_chay = sum(1 for h in chua if h["nhan"] == "")
for dong in ('"Dùng được" = đăng nhập được, Muse hiện Connected và còn hạn mức tuần. Chưa thử gửi tin nhắn hay tạo video.',
             f"{da_toi}/{len(het)} tài khoản hết hạn mức đã tới ngày reset (tính đến {HOM_NAY:%d/%m}): nên kiểm lại.",
             f"{len(chua)} tài khoản chưa kiểm: {chua_chay} chưa chạy, {len(chua) - chua_chay} không đọc được mã từ hộp thư.",
             "Danh sách từng tài khoản nằm ở các trang bên cạnh."):
    them(("• " + dong, 0))

trang_xml = [("Tổng quan", trang(rows, [30, 15, 15, 15, 15, 15, 13, 13], gop=gop, cao=cao))]
trang_xml += [(t, trang_ds(d, c)) for t, d, c in ds_trang]

# kiểu ô: 0 thường · 1 tiêu đề bảng · 2 tên mục · 3 tên dòng · 4 ô bảng · 5 số dùng được · 6 dòng tổng · 7 tên file
# 8 ghi chú xám · 9..13 số lớn (tổng, xanh, vàng, đỏ, xám)
NEN_MAU = ["1F3A5F", "E2F0D9", "EDEDED", "FFF2CC", "FCE4E4"]          # fill 2..6


def font(dam=False, co=11, mau="", nghieng=False):
    return (f'<font>{"<b/>" if dam else ""}{"<i/>" if nghieng else ""}<sz val="{co}"/>'
            + (f'<color rgb="FF{mau}"/>' if mau else "") + '<name val="Calibri"/></font>')


def xf(f=0, nen=0, vien=True, giua=False):
    canh = '<alignment horizontal="center" vertical="center" wrapText="1"/>'
    return (f'<xf fontId="{f}" fillId="{nen}" borderId="{int(vien)}" applyFont="1" applyFill="1" applyBorder="1"'
            + (f' applyAlignment="1">{canh}</xf>' if giua else "/>"))


FONTS = [font(), font(True, mau="FFFFFF"), font(True, 13, "1F3A5F"), font(True), font(True, 18, "1F3A5F"),
         font(mau="666666", nghieng=True), font(True, 22)]
FILLS = ['<fill><patternFill patternType="none"/></fill>', '<fill><patternFill patternType="gray125"/></fill>']
FILLS += [f'<fill><patternFill patternType="solid"><fgColor rgb="FF{m}"/><bgColor indexed="64"/></patternFill></fill>'
          for m in NEN_MAU]
XFS = [xf(vien=False), xf(1, 2, giua=True), xf(2, vien=False), xf(3), xf(), xf(3, 3), xf(3, 4), xf(4, vien=False),
       xf(5, vien=False), xf(6, giua=True), xf(6, 3, giua=True), xf(6, 5, giua=True), xf(6, 6, giua=True),
       xf(6, 4, giua=True)]
canh_vien = "".join(f'<{c} style="thin"><color rgb="FFBFBFBF"/></{c}>' for c in ("left", "right", "top", "bottom"))
STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          f'<fonts count="{len(FONTS)}">{"".join(FONTS)}</fonts><fills count="{len(FILLS)}">{"".join(FILLS)}</fills>'
          f'<borders count="2"><border/><border>{canh_vien}</border></borders><cellStyleXfs count="1"><xf/></cellStyleXfs>'
          f'<cellXfs count="{len(XFS)}">{"".join(XFS)}</cellXfs>'
          '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')

NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_P = "http://schemas.openxmlformats.org/package/2006"
CT = "application/vnd.openxmlformats-officedocument.spreadsheetml."
XML = '<?xml version="1.0" encoding="UTF-8"?>'
dich = os.path.join(kiem_tra.DATA, "tong-ket.xlsx")
tam = dich + ".tmp"
with zipfile.ZipFile(tam, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", XML + f'<Types xmlns="{NS_P}/content-types">'
               '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
               '<Default Extension="xml" ContentType="application/xml"/>'
               f'<Override PartName="/xl/workbook.xml" ContentType="{CT}sheet.main+xml"/>'
               f'<Override PartName="/xl/styles.xml" ContentType="{CT}styles+xml"/>'
               + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="{CT}worksheet+xml"/>'
                         for i in range(1, len(trang_xml) + 1)) + "</Types>")
    z.writestr("_rels/.rels", XML + f'<Relationships xmlns="{NS_P}/relationships">'
               f'<Relationship Id="rId1" Type="{NS_R}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    loc = "".join(f'<definedName name="_xlnm._FilterDatabase" localSheetId="{i}" hidden="1">'
                  f'\'{t}\'!$A$1:${ten_cot(len(c) - 1)}${len(d) + 1}</definedName>'
                  for i, (t, d, c) in enumerate(ds_trang, 1))
    z.writestr("xl/workbook.xml", XML + f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="{NS_R}"><sheets>'
               + "".join(f'<sheet name="{t}" sheetId="{i}" r:id="rId{i}"/>' for i, (t, _) in enumerate(trang_xml, 1))
               + f'</sheets><definedNames>{loc}</definedNames><calcPr fullCalcOnLoad="1"/></workbook>')
    z.writestr("xl/_rels/workbook.xml.rels", XML + f'<Relationships xmlns="{NS_P}/relationships">'
               + "".join(f'<Relationship Id="rId{i}" Type="{NS_R}/worksheet" Target="worksheets/sheet{i}.xml"/>'
                         for i in range(1, len(trang_xml) + 1))
               + f'<Relationship Id="rId{len(trang_xml) + 1}" Type="{NS_R}/styles" Target="styles.xml"/></Relationships>')
    z.writestr("xl/styles.xml", STYLES)
    for i, (_, x) in enumerate(trang_xml, 1):
        z.writestr(f"xl/worksheets/sheet{i}.xml", x)
try:
    os.replace(tam, dich)
except PermissionError:      # file đang mở trong Excel: ghi ra tên khác
    dich = os.path.join(kiem_tra.DATA, f"tong-ket-{time.strftime('%d%m-%H%M')}.xlsx")
    os.replace(tam, dich)

print("Đã ghi", dich)
for t, d, _ in ds_trang:
    print(f"  {t}: {len(d)}")
