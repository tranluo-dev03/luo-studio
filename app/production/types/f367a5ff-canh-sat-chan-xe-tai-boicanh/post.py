"""Hậu kỳ riêng của thể loại f367a5ff-canh-sat-chan-xe-tai-app (Studio gọi khi kịch bản có [HAU KY] loai: f367a5ff-canh-sat-chan-xe-tai-app):
  python post.py raw.mp4 --scenes scenes.json --out final.mp4 --variant variant.json
Một phần, 11 cảnh: phụ đề chữ trắng ô đen ở ~2/3 dưới khung (video mẫu không có nhịp sửa lỗi: fx none).
Toàn bộ logic dùng chung: ../_chung/hau_ky.py (kiểu phụ đề trong config.json của thư mục này)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_chung"))
import hau_ky  # noqa: E402

if __name__ == "__main__":
    hau_ky.main(HERE)
