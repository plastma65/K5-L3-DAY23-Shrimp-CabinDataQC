"""qc_day.py — phần Bài 2 (mặt nạ dây an toàn) của nhóm Shrimp (Nguyễn Tiến Thịnh): TODO-6 + OMS nâng cao.

Mỗi hàm nhận (L, flag); L từ kiem_cabin.nap_lo(), flag ghi một cờ vào report.
Mặt nạ dây là annotation category 'seatbelt' (COCO polygon), attributes part (diagonal | lap) và seat.
Guideline Bài 2 (Day 22): chỉ tô pixel dây NHÌN THẤY, nên tay đè lên dây phải được cắt khỏi mặt nạ.
"""
from collections import defaultdict

import numpy as np
from PIL import Image, ImageDraw

NGUONG_TRUNG = 0.30          # hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn
CO_TAY = (10, 11)            # co_tay_R, co_tay_L
VAI = (6, 7)                 # vai_R, vai_L
HONG = (12, 13)              # hang_R, hang_L


# ---------------------------------------------------------------- tiện ích
def _kich_thuoc(L):
    return {i["id"]: (i["width"], i["height"]) for i in L["coco"]["images"]}


def _ve_mat_na(a, kt):
    """Polygon COCO -> ảnh nhị phân (numpy bool) cùng kích thước ảnh."""
    im = Image.new("1", kt, 0)
    dr = ImageDraw.Draw(im)
    for poly in a.get("segmentation") or []:
        if isinstance(poly, list) and len(poly) >= 6:
            dr.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)], fill=1)
    return np.array(im, dtype=bool)


def _diem_visible(L, pid, so):
    """(x, y) nếu điểm pose có toạ độ, occluded=0 và outside=0; ngược lại None."""
    r = L["pose"].get(pid, {}).get(so)
    if not r or r["x"] == "" or r["y"] == "" or r["occluded"] == "1" or r["outside"] == "1":
        return None
    return float(r["x"]), float(r["y"])


def _diem_co_toa_do(L, pid, so):
    r = L["pose"].get(pid, {}).get(so)
    if not r or r["x"] == "" or r["y"] == "" or r["outside"] == "1":
        return None
    return float(r["x"]), float(r["y"])


def _ghe_theo_hong(L, pid):
    """Ghế chứa trung điểm hông (pose 12–13) theo so_do_ghe.json của lô; None nếu không xác định."""
    h = [_diem_co_toa_do(L, pid, p) for p in HONG]
    if any(p is None for p in h):
        return None
    x, y = (h[0][0] + h[1][0]) / 2, (h[0][1] + h[1][1]) / 2
    for s, (x1, y1, x2, y2) in L["vung_ghe"].items():
        if x1 <= x <= x2 and y1 <= y <= y2:
            return s
    return None


def _tach_anh(L, anns):
    ten = L["ten_lop"]
    nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
    day = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
    ghe_tre = [a for a in anns if ten[a["category_id"]] == "child_seat"]
    return nguoi, day, ghe_tre


def _at(a):
    return a.get("attributes", {}) or {}


def _ghe_cua_nguoi(L, p):
    """Ghế có thể của người: seat đã gán + ghế theo hông (seat gán sai thì mặt nạ vẫn nằm ở ghế thật)."""
    g = {_at(p).get("seat")}
    g.add(_ghe_theo_hong(L, p["id"]))
    return {s for s in g if s}


def _vai_khong_thay(L, pid):
    """True khi có pose và cả hai vai đều không Visible (bị che / ngoài ảnh / không có toạ độ)."""
    if pid not in L["pose"]:
        return False
    return all(_diem_visible(L, pid, v) is None for v in VAI)


def _tam(b):
    x, y, w, h = b
    return x + w / 2, y + h / 2


def _trong_box(pt, b):
    x, y, w, h = b
    return x <= pt[0] <= x + w and y <= pt[1] <= y + h


# ---------------------------------------------------------------- TODO-6
def todo6(L, flag):
    """TODO-6 (Bài 2): thiếu mặt nạ dây chéo, mặt nạ phủ tay, hai mặt nạ trùng nhau."""
    kt_anh = _kich_thuoc(L)
    for img, anns in sorted(L["anh"].items()):
        nguoi, day, _ = _tach_anh(L, anns)
        cheo_theo_ghe = defaultdict(list)
        for m in day:
            if _at(m).get("part") == "diagonal":
                cheo_theo_ghe[_at(m).get("seat")].append(m)

        # (a) belt=fastened mà ghế của người không có mặt nạ dây chéo.
        # Hai vai đều không thấy thì dây chéo không nhìn thấy được -> không đòi mặt nạ
        # (đó là câu hỏi "belt có căn cứ không", xem belt_khong_can_cu ở oms_nang_cao).
        for p in nguoi:
            at = _at(p)
            if at.get("belt") != "fastened":
                continue
            ghe = _ghe_cua_nguoi(L, p)
            if any(cheo_theo_ghe.get(s) for s in ghe):
                continue
            if _vai_khong_thay(L, p["id"]):
                continue
            flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                 f"{at.get('seat')} belt=fastened nhưng không có mặt nạ dây chéo (part=diagonal)")

        if not day:
            continue
        kt = kt_anh.get(img)
        if not kt:
            continue
        mask = {m["id"]: _ve_mat_na(m, kt) for m in day}
        W, H = kt

        # (b) cổ tay Visible nằm trong mặt nạ dây chéo -> mặt nạ tô cả bàn tay.
        for m in day:
            if _at(m).get("part") != "diagonal":
                continue
            mk = mask[m["id"]]
            for p in nguoi:
                tay = []
                for so in CO_TAY:
                    pt = _diem_visible(L, p["id"], so)
                    if pt is None:
                        continue
                    x, y = int(round(pt[0])), int(round(pt[1]))
                    if 0 <= x < W and 0 <= y < H and mk[y, x]:
                        tay.append(f"{so}@({pt[0]:.0f},{pt[1]:.0f})")
                if tay:
                    flag("oms", img, f"ann={m['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"mặt nạ dây chéo {_at(m).get('seat')} phủ cổ tay Visible của person {p['id']}: "
                         + ", ".join(tay))

        # (c) hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn.
        for i, m1 in enumerate(day):
            for m2 in day[i + 1:]:
                a1, a2 = mask[m1["id"]], mask[m2["id"]]
                nho = min(int(a1.sum()), int(a2.sum()))
                if not nho:
                    continue
                chung = int((a1 & a2).sum())
                if chung > NGUONG_TRUNG * nho:
                    flag("oms", img, f"ann={m1['id']};{m2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"{_at(m1).get('part')} {_at(m1).get('seat')} trùng {_at(m2).get('part')} "
                         f"{_at(m2).get('seat')}: {chung / nho:.0%} diện tích mặt nạ nhỏ hơn")


# ---------------------------------------------------------------- TUỲ CHỌN (+)
def oms_nang_cao(L, flag):
    """(+) OMS nâng cao phần của Thịnh: belt_khong_can_cu, ghe_tre_lech, ghe_tre_khong_tre.
    (seat_theo_hong do Hùng làm trong qc_pose.py.)"""
    for img, anns in sorted(L["anh"].items()):
        nguoi, day, ghe_tre = _tach_anh(L, anns)
        ghe_co_day = {_at(m).get("seat") for m in day}

        # belt=fastened mà hai vai không Visible và ghế không có mặt nạ dây nào: không có căn cứ
        # thấy dây -> nên là unknown. Bị che mà vẫn thấy dây (có mặt nạ) thì fastened là hợp lệ.
        for p in nguoi:
            at = _at(p)
            if at.get("belt") != "fastened" or not _vai_khong_thay(L, p["id"]):
                continue
            if any(s in ghe_co_day for s in _ghe_cua_nguoi(L, p)):
                continue
            flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1 × Bài 2",
                 f"{at.get('seat')} belt=fastened nhưng hai vai không Visible và không thấy mặt nạ dây")

        for cs in ghe_tre:
            s_cs = _at(cs).get("seat")
            trong = [p for p in nguoi if _trong_box(_tam(p["bbox"]), cs["bbox"])]
            # person nằm trong box child_seat nhưng seat khác ghế trẻ em
            for p in trong:
                if _at(p).get("seat") != s_cs:
                    flag("oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"person {p['id']} seat={_at(p).get('seat')} nằm trong child_seat seat={s_cs}")
            # child_seat không có trẻ: ghế trống thật (hợp lệ) hay thiếu nhãn trẻ -> phải mở ảnh
            co_tre = trong or [p for p in nguoi if _at(p).get("age") == "child" and _at(p).get("seat") == s_cs]
            if not co_tre:
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat {s_cs} không có person nào: ghế trống hay thiếu nhãn trẻ? mở ảnh")
