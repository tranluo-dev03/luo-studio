"""Gen của thể loại f367a5ff-canh-sat-chan-xe-tai-app (003 Talka AI / 005 Aiva AI): cảnh thường (engine.run_variant).
Chỉ thêm: Whisper hay ghi "Aiva" thành "Eva / Ava / Iva" -> chuẩn hoá khi kiểm lời, khỏi gen lại cảnh 10 vô ích (cả lời mong đợi lẫn lời nghe được đều
chuẩn hoá nên không ảnh hưởng thể loại khác đang chạy song song)."""
import re

import engine as E  # đã nạp sẵn trong tiến trình Studio


def _cai_dat():
    if getattr(E, "_aiva_da_boc", False):
        return
    goc = E._speech_tokens

    def tokens(text):
        return goc(re.sub(r"\b(?:eye[ -]?va|ay[ -]?va|ai[ -]?va|eva|ava|iva)\b", "aiva", str(text), flags=re.I))
    E._speech_tokens = tokens
    E._aiva_da_boc = True


def run(vdata, template, out_dir, opts, emit, cancel):
    _cai_dat()
    return E.run_variant(vdata, template, out_dir, dict(opts, _part=True), emit, cancel)
