"""qc_pose.py — phần Bài 4 của nhóm Shrimp (Hoàng Mạnh Hùng): TODO-7 + seat_theo_hong (+).

Mỗi hàm nhận (L, flag); L từ kiem_cabin.nap_lo(), flag ghi một cờ vào report.
Quy ước Bài 4: 17 điểm đánh số 1–17, L = bên trái ảnh = số lẻ, R = bên phải ảnh = số chẵn.
"""
from cabin_chuan import MOC_DAU, NGUONG_POSE_VISIBLE


def _co_toa_do(p):
    return p.get("x", "") != "" and p.get("y", "") != ""


def _visible(p):
    """Visible = có toạ độ, không Occluded, không Outside."""
    return _co_toa_do(p) and p.get("occluded") == "0" and p.get("outside") == "0"


def _x(p):
    return float(p["x"])


def _person(L):
    """(image_id, annotation) cho mọi box person."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] == "person":
                yield img, a


def todo7(L, flag):
    """TODO-7: thiếu pose, Occluded+Outside, thiếu scope, đảo L/R (vai 6/7, hông 12/13)."""
    for img, a in _person(L):
        aid = a["id"]
        vt = f"ann={aid}"
        pts = L["pose"].get(aid, {})
        if not pts:
            flag("oms", img, vt, "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
            continue

        occ_out = sorted(k for k, p in pts.items() if p.get("occluded") == "1" and p.get("outside") == "1")
        if occ_out:
            flag("oms", img, vt, "pose_occ_out", "cao", "Bài 4",
                 "điểm vừa Occluded vừa Outside: " + ",".join(map(str, occ_out)))

        vis = [k for k, p in pts.items() if _visible(p)]
        con_moc_dau = any(k in pts and _visible(pts[k]) for k in MOC_DAU)
        scope = {p.get("scope", "") for p in pts.values()}
        if len(vis) < NGUONG_POSE_VISIBLE and con_moc_dau and "UNCERTAIN_SCOPE" not in scope:
            flag("oms", img, vt, "pose_thieu_scope", "cao", "Bài 4",
                 f"{len(vis)}/17 điểm Visible mà không ghi UNCERTAIN_SCOPE")

        # L/R theo ảnh: chỉ vai và hông (khoanh tay làm cổ tay bắt chéo là hợp lệ)
        dao = []
        for r, l in ((6, 7), (12, 13)):
            if r in pts and l in pts and _co_toa_do(pts[r]) and _co_toa_do(pts[l]) \
                    and pts[r].get("outside") == "0" and pts[l].get("outside") == "0":
                if _x(pts[l]) >= _x(pts[r]):
                    dao.append(f"x({l})={_x(pts[l]):.0f} >= x({r})={_x(pts[r]):.0f}")
        if dao:
            flag("oms", img, vt, "pose_dao_lr", "cao", "Bài 4", "đảo L/R: " + "; ".join(dao))


def seat_theo_hong(L, flag):
    """(+) seat tính theo hông: trung điểm pose 12–13 nằm trong vùng ghế nào (so_do_ghe.json)."""
    vung = L["vung_ghe"]
    for img, a in _person(L):
        seat = a.get("attributes", {}).get("seat")
        pts = L["pose"].get(a["id"], {})
        if not seat or 12 not in pts or 13 not in pts:
            continue
        h, k = pts[12], pts[13]
        if not (_co_toa_do(h) and _co_toa_do(k)) or "1" in (h.get("outside"), k.get("outside")):
            continue
        mx, my = (_x(h) + _x(k)) / 2, (float(h["y"]) + float(k["y"])) / 2
        trong = [s for s, (x1, y1, x2, y2) in vung.items() if x1 <= mx <= x2 and y1 <= my <= y2]
        # ghế đã có hai người lớn -> checker trung_ghe đã hỏi, không cờ lặp
        cung_ghe = [b for b in L["anh"][img] if b["id"] != a["id"]
                    and L["ten_lop"][b["category_id"]] == "person"
                    and b.get("attributes", {}).get("seat") == seat]
        if any(b.get("attributes", {}).get("age") == "adult" for b in cung_ghe) \
                and a.get("attributes", {}).get("age") == "adult":
            continue
        if len(trong) == 1 and trong[0] != seat:
            flag("oms", img, f"ann={a['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                 f"seat={seat} nhưng hông ({mx:.0f},{my:.0f}) nằm trong {trong[0]}")
