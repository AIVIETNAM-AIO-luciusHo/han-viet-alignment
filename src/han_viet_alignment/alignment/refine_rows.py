"""Tách các dòng TSV đã có (kể cả đã hiệu đính tay) thành cặp mệnh đề nhỏ nhất (clause.refine_pair).

Dùng khi không muốn chạy lại dóng hàng từ đầu (mất bản sửa tay): mỗi dòng (han, phien_am, dich_nghia) được
chia theo cặp mệnh đề; chữ Hán chia theo số âm tiết (1 chữ = 1 âm tiết, giữ dấu câu Hán); ghi_chu do máy sinh
được chia lại cho đúng dòng con chứa chữ/âm được nhắc tới.
"""
from __future__ import annotations

import re

from ..common.dictionary import Readings
from ..common.text import DN_MISSING, MISSING, clean_cell, is_han, syl_key, syllables
from .clause import refine_pair
from .han_pa import _align

_SENT = re.compile(r"(?<=\.)\s+(?=[A-ZÀ-ỸĐ0-9])")
# Giữ '; cần đối chiếu ảnh…' tới khi có người đối chiếu; mẫu nhận cả dòng thiếu đuôi này.
_ANH = r"(?:; cần đối chiếu ảnh(?: gốc)?(?: để nhập lại)?)?"
_N_INS = re.compile(r"^(\d+) chữ Hán OCR chưa nhận được, ghi □" + _ANH + r"\.$")
_N_PRE = re.compile(r"^(\d+) chữ Hán không đọc được \(OCR hoặc nguồn khuyết\), ghi □" + _ANH + r"\.$")
_SUA_PA = re.compile(r"^Sửa phiên âm lỗi OCR theo chữ Hán: (.*)\.$")
_SUA_HAN = re.compile(r"^Sửa chữ Hán OCR theo phiên âm \(chữ gần giống/cụm từ lặp\): (.*?)" + _ANH + r"\.$")
_CHE = re.compile(r"^\d+ chữ Hán OCR sai \(không khớp âm: (.*)\), ghi □" + _ANH + r"\.$")
_PA_THIEU = re.compile(r"^Phiên âm thiếu (\d+) âm tiết so với bản Hán \(OCR đọc: (.*)\), ghi □ ở cả chữ Hán và "
                       r"phiên âm" + _ANH + r"\.$")
_DN_MISS = "Bản dịch khuyết đoạn tương ứng, ghi [...]."


def split_han_by_pa(han: str, pa_parts: list[str], readings: Readings | None) -> list[str]:
    """Chia chuỗi Hán theo các phần phiên âm; dấu câu Hán đi theo chữ đứng trước."""
    pos = [k for k, c in enumerate(han) if is_han(c) or c == MISSING]
    counts = [len(syllables(p)) for p in pa_parts]
    if len(pos) == sum(counts):
        owner = [r for r, c in enumerate(counts) for _ in range(c)]
    else:  # lệch số chữ: gán theo dóng chữ–âm tiết
        syl_row = [r for r, c in enumerate(counts) for _ in range(c)]
        syls = [s for p in pa_parts for s in syllables(p)]
        chars = [han[k] for k in pos]
        owner, cur = [0] * len(pos), 0
        if readings is not None:
            for ci, sj in _align(chars, syls, readings):
                if sj is not None:
                    cur = syl_row[sj]
                if ci is not None:
                    owner[ci] = cur
        else:  # không có từ điển: chia theo tỉ lệ
            tot = max(sum(counts), 1)
            bounds, acc = [], 0
            for c in counts:
                acc += c
                bounds.append(acc * len(pos) / tot)
            owner = [next(r for r, b in enumerate(bounds) if k < b or r == len(bounds) - 1) for k in range(len(pos))]
    out = [""] * len(pa_parts)
    for idx, k in enumerate(pos):
        end = pos[idx + 1] if idx + 1 < len(pos) else len(han)
        out[owner[idx]] += han[k:end]
    if pos and pos[0] > 0:
        out[0] = han[:pos[0]] + out[0]
    return out


def _items(s: str) -> list[str]:
    return [x.strip() for x in re.split(r",\s+(?=['\"]|\S+(?:→|≠))", s) if x.strip()]


def _pa_keys(pa: str) -> set[str]:
    return {syl_key(s) for s in syllables(pa)}


def distribute_notes(note: str, subs: list[dict]) -> list[list[str]]:
    """Chia ghi_chu của dòng cha cho các dòng con (subs có 'han', 'phien_am', 'dich_nghia')."""
    n = len(subs)
    out: list[list[str]] = [[] for _ in range(n)]
    sua_pa: list[list[str]] = [[] for _ in range(n)]
    sua_han: list[list[str]] = [[] for _ in range(n)]
    che: list[list[str]] = [[] for _ in range(n)]
    explained = [0] * n
    ins_total = pre_total = 0
    keys = [_pa_keys(s["phien_am"]) for s in subs]

    def locate(start: int, pred) -> int:
        for r in range(start, n):
            if pred(r):
                return r
        for r in range(0, start):
            if pred(r):
                return r
        return min(start, n - 1)

    pieces = [p for p in _SENT.split(note.strip()) if p]
    for p in pieces:
        if m := _N_INS.match(p):
            ins_total += int(m.group(1))
        elif m := _N_PRE.match(p):
            pre_total += int(m.group(1))
        elif m := _SUA_PA.match(p):
            cur = 0
            for it in _items(m.group(1)):
                mm = re.match(r"'(.*?)'→'(.*?)' \((.)\)", it)
                if mm:
                    cur = locate(cur, lambda r: syl_key(mm.group(2)) in keys[r] and mm.group(3) in subs[r]["han"])
                sua_pa[cur].append(it)
        elif m := _SUA_HAN.match(p):
            cur = 0
            for it in _items(m.group(1)):
                mm = re.match(r"(.)→(.) \((.*?)\)", it)
                if mm:
                    cur = locate(cur, lambda r: mm.group(2) in subs[r]["han"] and syl_key(mm.group(3)) in keys[r])
                sua_han[cur].append(it)
        elif m := _CHE.match(p):
            cur = 0
            for it in _items(m.group(1)):
                mm = re.match(r"(.)≠(.*)", it)
                if mm:
                    cur = locate(cur, lambda r: MISSING in subs[r]["han"] and syl_key(mm.group(2)) in keys[r])
                che[cur].append(it)
                explained[cur] += 1
        elif m := _PA_THIEU.match(p):
            r = locate(0, lambda r: MISSING in subs[r]["phien_am"])
            out[r].append(p)
            explained[r] += int(m.group(1))
        elif p == _DN_MISS:
            for r in range(n):
                if DN_MISSING in subs[r]["dich_nghia"]:
                    out[r].append(p)
        else:  # 'Bỏ chữ Hán OCR thừa…' và ghi chú khác: chưa biết vị trí -> dòng con chứa chữ được nhắc, mặc định dòng đầu
            hans = [c for c in p if is_han(c)]
            r = locate(0, lambda r: bool(hans) and all(c in subs[r]["han"] for c in hans)) if hans else 0
            out[r].append(p)

    # □ chưa được giải thích bởi ghi chú cụ thể: chia lại theo hai loại câu chữ ban đầu (chèn trước, có sẵn sau)
    final: list[list[str]] = []
    for r in range(n):
        notes: list[str] = []
        boxes = max(0, subs[r]["han"].count(MISSING) - explained[r])
        k_ins = min(boxes, ins_total)
        ins_total -= k_ins
        k_pre = min(boxes - k_ins, pre_total) if pre_total else 0
        pre_total -= k_pre
        if boxes - k_ins - k_pre > 0:  # phòng hờ: số đếm cũ không đủ
            k_pre += boxes - k_ins - k_pre
        if k_ins:
            notes.append(f"{k_ins} chữ Hán OCR chưa nhận được, ghi □; cần đối chiếu ảnh gốc để nhập lại.")
        if k_pre:
            notes.append(f"{k_pre} chữ Hán không đọc được (OCR hoặc nguồn khuyết), ghi □; cần đối chiếu ảnh gốc.")
        if sua_pa[r]:
            notes.append("Sửa phiên âm lỗi OCR theo chữ Hán: " + ", ".join(sua_pa[r]) + ".")
        if sua_han[r]:
            notes.append("Sửa chữ Hán OCR theo phiên âm (chữ gần giống/cụm từ lặp): " + ", ".join(sua_han[r])
                         + "; cần đối chiếu ảnh.")
        if che[r]:
            notes.append(f"{len(che[r])} chữ Hán OCR sai (không khớp âm: " + ", ".join(che[r])
                         + "), ghi □; cần đối chiếu ảnh gốc.")
        final.append(notes + out[r])
    return final


def split_row(row: dict, readings: Readings | None) -> list[dict]:
    """Một dòng TSV -> các dòng con (sent_id chưa đánh lại). Trả [row] nếu không tách."""
    pa, dn = row["phien_am"], row["dich_nghia"]
    if not pa or not dn or DN_MISSING in dn:
        return [row]
    pairs = refine_pair(pa, dn)
    if len(pairs) < 2:
        return [row]
    pa_parts = [p for p, _ in pairs]
    hans = split_han_by_pa(row["han"], pa_parts, readings)
    if any(not h for h in hans):  # phần Hán rỗng (OCR thiếu nhiều): không tách để khỏi tạo dòng không có Hán
        return [row]
    subs = [{**row, "han": h, "phien_am": clean_cell(p), "dich_nghia": clean_cell(d)}
            for h, (p, d) in zip(hans, pairs)]
    for s, nt in zip(subs, distribute_notes(row["ghi_chu"], subs)):
        s["ghi_chu"] = clean_cell(" ".join(nt))
    return subs


def renumber(rows: list[dict]) -> tuple[list[dict], dict[str, list[str]]]:
    """Đánh lại sent_id liên tục trong từng văn bản; trả kèm ánh xạ sent_id cũ -> danh sách id mới."""
    counter: dict[str, int] = {}
    mapping: dict[str, list[str]] = {}
    out = []
    for r in rows:
        counter[r["doc_id"]] = counter.get(r["doc_id"], 0) + 1
        new = f"{r['doc_id']}.{counter[r['doc_id']]}"
        mapping.setdefault(r["sent_id"], []).append(new)
        out.append({**r, "sent_id": new})
    return out, mapping


# ---------- gộp ngược: cặp mệnh đề -> cặp câu (dóng theo câu, HD 3.1) ----------

# Câu (vế) chỉ kết thúc ở ; . ! ? … — không cắt ở dấu hai chấm, dấu phẩy.
_END = re.compile(r"[;.!?…][\"'”’)\]]*\s*$")
# Công thức luôn mở đầu câu sắc phong (như segment._PA_START/_DN_START, thêm 'Sắc/Chiếu/Chế' đầu văn bản):
# OCR hay mất dấu chấm trước các công thức này.
_PA_HEAD = re.compile(r"^(?:(?i:hướng\s+lai|tứ\s+kim|khâm\s+tai)|Hộ\s+quốc|HỘ\s+QUỐC|Nhưng\s+chuẩn|Sắc|Chiếu|Chế)\b")
_DN_HEAD = re.compile(r"^(?:Từ\s+trước\s+tới\s+nay|Nay\s+trẫm|Lại\s+chuẩn|Kính\s+cẩn\s+thay|Trong\s+việc\s+giúp\s+nước|"
                      r"Ngày\s+(?:\d|mồng|mùng))\b")
_COUNT = re.compile(r"^(\d+) (.+)$")
_LIST = re.compile(r"^(Sửa [^:]*): (.*?)(; [^:]*)?\.$")


def _ends(r: dict) -> bool:
    """Ranh giới sau dòng r là cuối câu khi CẢ phiên âm và dịch nghĩa tận cùng bằng ; . ! ? (dịch nghĩa
    khuyết '[...]' thì chỉ xét phiên âm)."""
    dn = r["dich_nghia"].strip()
    return bool(_END.search(r["phien_am"])) and (not dn or dn.endswith(DN_MISSING) or bool(_END.search(dn)))


def sentence_groups(rows: list[dict]) -> list[list[dict]]:
    """Chia các dòng của một văn bản (theo thứ tự) thành nhóm, mỗi nhóm là một câu: gộp các dòng nối nhau ở dấu
    phẩy. Câu kết thúc khi _ends(dòng), hoặc khi dòng sau mở đầu bằng công thức đầu câu (Hộ quốc…, Nay trẫm…,
    Ngày…) vì OCR hay mất dấu câu trước các công thức này."""
    groups: list[list[dict]] = []
    cur: list[dict] = []
    for r in rows:
        if cur and (_PA_HEAD.match(r["phien_am"]) or _DN_HEAD.match(r["dich_nghia"])):
            groups.append(cur)
            cur = []
        cur.append(r)
        if _ends(r):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def merge_notes(notes: list[str]) -> str:
    """Gộp ghi_chu của các dòng con: cộng số ở câu cùng nội dung ('1 chữ Hán … ghi □.'), nối danh sách sửa lỗi
    cùng loại ('Sửa phiên âm lỗi OCR theo chữ Hán: a, b.'), bỏ câu trùng."""
    order: list[str] = []
    counts: dict[str, int] = {}
    lists: dict[str, tuple[list[str], str]] = {}
    for note in notes:
        for p in (x.strip() for x in _SENT.split(note.strip())):
            if not p:
                continue
            if m := _COUNT.match(p):
                key = "#" + m.group(2)
                counts[key] = counts.get(key, 0) + int(m.group(1))
            elif m := _LIST.match(p):
                key = "@" + m.group(1)
                items, tail = lists.get(key, ([], m.group(3) or ""))
                items.extend(_items(m.group(2)))
                lists[key] = (items, tail)
            else:
                key = p
            if key not in order:
                order.append(key)
    out = []
    for k in order:
        if k.startswith("#"):
            out.append(f"{counts[k]} {k[1:]}")
        elif k.startswith("@"):
            items, tail = lists[k]
            out.append(f"{k[1:]}: {', '.join(dict.fromkeys(items))}{tail}.")
        else:
            out.append(k)
    return " ".join(out)


def merge_group(group: list[dict]) -> dict:
    """Gộp các dòng con của một câu thành một dòng (giữ nguyên nội dung đã sửa tay)."""
    if len(group) == 1:
        return dict(group[0])

    def join(col: str, sep: str) -> str:
        parts: list[str] = []
        for r in group:
            v = r[col].strip()
            if v and not (v == DN_MISSING and parts and parts[-1].endswith(DN_MISSING)):
                parts.append(v)
        return sep.join(parts)

    return {**group[0], "han": join("han", ""), "phien_am": clean_cell(join("phien_am", " ")),
            "dich_nghia": clean_cell(join("dich_nghia", " ")),
            "ghi_chu": clean_cell(merge_notes([r["ghi_chu"] for r in group]))}
