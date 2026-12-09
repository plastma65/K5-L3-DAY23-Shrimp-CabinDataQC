"""qc_bai3.py — phần Bài 3 của nhóm Shrimp (Nguyễn Đức Hạnh · 2A202603344): TODO-5, vi_tri.

Mỗi hàm nhận (L, flag): L từ nap_lo(), flag là hàm ghi cờ của kiem_cabin.py.
  todo5   TODO-5 · cấu trúc 50 điểm mặt (trùng Point ID, thiếu skeleton, Occluded+Outside, đảo trái/phải)
  vi_tri  (+) điểm ngoài hộp mặt, skeleton nhảy > 10% bề rộng mặt, thứ tự dọc mắt < mũi < miệng
Quy ước: trái/phải TÍNH THEO ẢNH (mattrai 14–21 nằm bên trái ảnh). Chỉ thư viện chuẩn.
"""
import statistics
from collections import Counter, defaultdict

from cabin_chuan import SKELETON, SKELETON_CUA_DIEM

# nhóm so trái/phải: (skeleton trái ảnh, skeleton phải ảnh)
CAP_TRAI_PHAI = [("mattrai", "matphai"), ("longmaytrai", "longmayphai")]


def _toa_do(L, clip, frame):
    """point_id -> (x, y) cho điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"].get((clip, frame), []) if p["x"] != "" and p["outside"] == "0"}


def _dao_frame(L, clip, frame):
    """True nếu trung bình x của mắt trái ảnh >= mắt phải ảnh (hoặc lông mày tương tự)."""
    d = _toa_do(L, clip, frame)
    for ten_t, ten_p in CAP_TRAI_PHAI:
        xt = [d[p][0] for p in SKELETON[ten_t] if p in d]
        xp = [d[p][0] for p in SKELETON[ten_p] if p in d]
        if xt and xp and statistics.mean(xt) >= statistics.mean(xp):
            return True
    return False


def _co_doan(flag, clip, frames, quy_tac, muc, bai, chi_tiet):
    """Mỗi đoạn liền nhau một cờ, vi_tri = 'a-b' (một đoạn, đúng định dạng DMS)."""
    from kiem_cabin import gop_frame
    for a, b in gop_frame(frames):
        flag("dms", clip, f"{a}-{b}" if a != b else f"{a}", quy_tac, muc, bai,
             f"{chi_tiet} (đoạn {a}-{b}, {b - a + 1} frame)")


def todo5(L, flag):
    """TODO-5: trùng Point ID trong group, thiếu hẳn skeleton, Occluded+Outside, đảo trái/phải."""
    for clip, frames in L["frames"].items():
        trung, thieu, occ_out, dao = defaultdict(list), defaultdict(list), defaultdict(list), []
        for r in frames:
            f = int(r["frame"])
            day = L["diem"].get((clip, f), [])
            dem = Counter((p["group"], int(p["point_id"])) for p in day)
            for (group, pid), n in dem.items():
                if n > 1:
                    trung[group].append(f)
            co = {int(p["point_id"]) for p in day}
            for ten, pts in SKELETON.items():
                if not co & set(pts):
                    thieu[ten].append(f)
            for p in day:
                if p["occluded"] == "1" and p["outside"] == "1":
                    occ_out[int(p["point_id"])].append(f)
            if _dao_frame(L, clip, f):
                dao.append(f)

        for group, fr in trung.items():
            _co_doan(flag, clip, fr, "trung_point_id", "cao", "Bài 3",
                     f"group {group}: Point ID lặp trong group")
        for ten, fr in thieu.items():
            _co_doan(flag, clip, fr, "thieu_skeleton", "cao", "Bài 3",
                     f"skeleton {ten} không có điểm nào")
        for pid, fr in occ_out.items():
            _co_doan(flag, clip, fr, "occ_va_out", "cao", "Bài 3",
                     f"điểm {pid} vừa Occluded vừa Outside")
        _co_doan(flag, clip, dao, "dao_trai_phai", "cao", "Bài 3",
                 "trung bình x mắt trái ảnh >= mắt phải ảnh")


def vi_tri(L, flag):
    """(+) điểm ngoài hộp mặt, skeleton nhảy > 10% bề rộng mặt giữa hai frame, thứ tự dọc."""
    for clip, frames in L["frames"].items():
        hop = {int(r["frame"]): (float(r["face_x1"]), float(r["face_y1"]),
                                 float(r["face_x2"]), float(r["face_y2"])) for r in frames}
        head = {int(r["frame"]): r["head"] for r in frames}
        ngoai, thu_tu, nhay = [], [], defaultdict(list)
        dao_set = {f for f in hop if _dao_frame(L, clip, f)}
        truoc = {}                                    # point_id -> (frame, x, y)
        for f in sorted(hop):
            d = _toa_do(L, clip, f)
            x1, y1, x2, y2 = hop[f]
            rong = x2 - x1
            if any(not (x1 <= x <= x2 and y1 <= y <= y2) for x, y in d.values()):
                ngoai.append(f)
            # đảo trái/phải đã báo ở todo5; bỏ cả frame kề đoạn đảo (điểm nhảy về chỗ cũ)
            dao = f in dao_set or f - 1 in dao_set
            for ten, pts in SKELETON.items():
                ds = [((d[p][0] - truoc[p][1]) ** 2 + (d[p][1] - truoc[p][2]) ** 2) ** 0.5
                      for p in pts if p in d and p in truoc and truoc[p][0] == f - 1]
                if ds and statistics.median(ds) > 0.10 * rong and not dao:
                    nhay[ten].append(f)               # đảo trái/phải đã báo ở todo5
            for pid, (x, y) in d.items():
                truoc[pid] = (f, x, y)
            ey = [d[p][1] for p in range(14, 22) if p in d]
            ny = [d[p][1] for p in range(10, 14) if p in d]
            my = [d[p][1] for p in range(30, 42) if p in d]
            # mặt ngửa (head=up) với camera táp-lô là hợp lệ -> chỉ xét head=front
            if (head[f] == "front" and ey and ny and my
                    and not statistics.mean(ey) < statistics.mean(ny) < statistics.mean(my)):
                thu_tu.append(f)

        _co_doan(flag, clip, ngoai, "diem_ngoai_hop", "tb", "Bài 3",
                 "có điểm nằm ngoài hộp mặt")
        for ten, fr in nhay.items():
            _co_doan(flag, clip, fr, "nhay_diem", "tb", "Bài 3",
                     f"{ten} nhảy > 10% bề rộng mặt")
        _co_doan(flag, clip, thu_tu, "thu_tu_doc", "thap", "Bài 3",
                 "không có thứ tự dọc mắt < mũi < miệng")
