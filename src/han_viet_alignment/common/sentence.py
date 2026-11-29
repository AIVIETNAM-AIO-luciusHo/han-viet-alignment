"""Tách câu dịch nghĩa (tiếng Việt) dùng chung cho sắc phong và song ngữ.

Câu chỉ kết thúc ở . ? ! ; (và … / ... như dấu chấm). KHÔNG cắt ở dấu hai chấm và dấu phẩy: lời dẫn
'Doãn nói: “…”' thuộc cùng câu với phần dẫn.

Giữ nguyên, không cắt:
* chữ viết tắt không bao giờ đứng cuối câu: TP., Tp., Q., tr., GS., TS., Nxb.… (_ABBR);
* chữ cái viết tắt trong tên riêng: 'Nguyễn H. Hào', 'J. Smith' (một chữ hoa + '.' + chữ hoa tiếp theo);
* dấu chấm không có khoảng trắng sau: số '1.000', 'v.v', tên OCR dính 'Minh.Mệnh';
* (need_upper=True) sau . ! ? … mà từ kế tiếp viết thường: 'v.v... biết lấy lời hay' là cùng câu.

Gộp theo nghĩa: mảnh chỉ là số thứ tự mục ('2.', 'I.') không đứng riêng được -> gộp vào câu sau.
Việc ghép câu dịch với câu Hán/phiên âm (gộp 1–n khi người dịch tách/gộp câu) do bước dóng hàng quyết định
dựa trên mốc âm (tên riêng, địa danh, chức quan) và độ dài, không làm ở đây.
"""
from __future__ import annotations

import re

# Viết tắt (so khớp không phân biệt hoa thường) mà sau dấu chấm không bao giờ là hết câu.
_ABBR = {"tp", "tx", "q", "tr", "nxb", "gs", "pgs", "ts", "ths", "bs", "st", "mr", "dr", "sđd", "tlđd", "ng"}
# Dấu kết câu (. ! ? … ; hoặc chuỗi của chúng) + ngoặc/nháy đóng + khoảng trắng.
_BOUND = re.compile(r"([.!?…;]+)([”\"’'»)\]]*)(\s+)")
_OPEN = "“\"‘'«(["
_MARKER = re.compile(r"^(?:\d{1,3}|[IVXLC]{1,5})\.$")


def _starts_sentence(s: str) -> bool:
    s = s.lstrip(_OPEN)
    return bool(s) and (s[0].isupper() or s[0].isdigit())


def _prev_word(text: str, end: int) -> str:
    m = re.search(r"([^\s“\"‘'«(\[]+)$", text[:end])
    return m.group(1) if m else ""


def _is_cut(text: str, m: re.Match, need_upper: bool) -> bool:
    mark = m.group(1)
    if ";" in mark:
        return True
    nxt = text[m.end():]
    if need_upper and not _starts_sentence(nxt):
        return False
    if mark == ".":
        w = _prev_word(text, m.start())
        if w.lower() in _ABBR:
            return False
        before = text[:m.start() - len(w)].rstrip()
        if _MARKER.match(w + ".") and (not before or before[-1] in ".!?…;:"):
            return True  # số thứ tự mục đầu câu ('2. Binh pháp…'): cắt rồi _merge_markers gộp vào câu sau
        if len(w) == 1 and w.isupper():
            return False  # chữ cái đầu tên riêng 'Nguyễn H. Hào'
    return True


def _merge_markers(parts: list[str]) -> list[str]:
    out: list[str] = []
    carry = ""
    for p in parts:
        p = f"{carry} {p}" if carry else p
        carry = ""
        if _MARKER.match(p):
            carry = p
            continue
        out.append(p)
    if carry:
        if out:
            out[-1] = f"{out[-1]} {carry}"
        else:
            out.append(carry)
    return out


def split_viet_sentences(text: str, need_upper: bool = True) -> list[str]:
    """Cắt đoạn dịch nghĩa thành câu tại . ? ! ; (kèm ngoặc/nháy đóng đứng sau).

    need_upper: sau . ! ? … chỉ cắt khi từ kế tiếp mở đầu câu (chữ hoa, số, ngoặc mở). Đặt False cho text OCR
    hay mất chữ hoa (sắc phong) — khi đó bước gộp mảnh của pipeline xử lý mảnh viết thường."""
    parts, last = [], 0
    for m in _BOUND.finditer(text):
        if _is_cut(text, m, need_upper):
            parts.append(text[last:m.start(3)].strip())
            last = m.end()
    parts.append(text[last:].strip())
    return _merge_markers([p for p in parts if p])
