"""qc_dms.py — phần DMS của nhóm Shrimp (Doãn Tùng Lâm): TODO-3, TODO-4.

Mỗi hàm nhận (L, flag); L từ kiem_cabin.nap_lo(), flag ghi một cờ vào report.
"""
import statistics

from cabin_chuan import GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, ear_mat, runs

# sự kiện -> (cột nhãn frame, giá trị nhãn tương ứng)
NHAN_CUA_SU_KIEN = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}


def _so_frame_phu(a, b, s, t):
    """Số frame chung của hai đoạn [a,b] và [s,t] (tính cả hai đầu)."""
    return max(0, min(b, t) - max(a, s) + 1)


def _frame_ear_thap(L, clip):
    """Tập frame eye=open mà EAR < 45% mức mở của clip (một trong hai mắt)."""
    return {f for _, _, f in _doan_ear_thap(L, clip)}


def todo3(L, flag):
    """TODO-3: đối chiếu hai chiều events.csv <-> nhãn frame, nhãn ngoài tập, sự kiện chồng."""
    for clip, frames in L["frames"].items():
        nhan = {int(r["frame"]): r for r in frames}
        evs, phu_them = [], []
        thap = _frame_ear_thap(L, clip)
        for e in L["events"].get(clip, []):
            s, t = int(e["start"]), int(e["end"])
            if t >= s:
                evs.append((e["event"], s, t, e["row"]))
            else:                            # end < start: dms_bang_su_kien đã cờ, ở đây chỉ dùng để phủ
                phu_them.append((e["event"], t, s, e["row"]))

        # (a) sự kiện -> nhãn frame
        for ten, s, t, row in evs:
            if ten not in NHAN_CUA_SU_KIEN:
                flag("dms", clip, f"{s}-{t}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"dòng {row}: sự kiện '{ten}' ngoài {SU_KIEN}")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU[ten]:
                continue                     # quá ngắn: dms_bang_su_kien đã cờ su_kien_qua_ngan
            cot, gt = NHAN_CUA_SU_KIEN[ten]
            trong = [nhan[f][cot] for f in range(s, t + 1) if f in nhan]
            if not trong:
                continue
            if ten == "eyes_closed":
                # frame eye=open mà EAR thấp là lỗi nhãn đã thuộc ear_vs_nhan, không cờ lại ở đây
                mo = sum(1 for f in range(s, t + 1) if f in nhan and nhan[f]["eye"] == "open" and f not in thap)
                if mo:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: eyes_closed có {mo}/{len(trong)} frame eye=open")
            elif trong.count(gt) * 2 < len(trong):
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                     f"dòng {row}: {ten} chỉ {trong.count(gt)}/{len(trong)} frame {cot}={gt}")

        # (b) nhãn frame -> thiếu sự kiện
        thu_tu = sorted(nhan)
        for ten, (cot, gt) in NHAN_CUA_SU_KIEN.items():
            toi_thieu = 16 if ten == "eyes_closed" else SO_FRAME_TOI_THIEU[ten]
            mang = [nhan[f][cot] == gt for f in thu_tu]
            for i, j in runs(mang):
                a, b = thu_tu[i], thu_tu[j]
                if b - a + 1 < toi_thieu:
                    continue
                phu = sum(_so_frame_phu(a, b, s, t) for n, s, t, _ in evs if n == ten) + sum(_so_frame_phu(a, b, s, t) for n, s, t, _ in phu_them if n == ten)
                if phu * 2 < b - a + 1:
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gt} liên tục {b-a+1} frame, sự kiện {ten} phủ {phu}")

        # nhãn frame ngoài GIA_TRI
        for cot, hop_le in GIA_TRI.items():
            mang = [nhan[f][cot] not in hop_le for f in thu_tu]
            for i, j in runs(mang):
                a, b = thu_tu[i], thu_tu[j]
                ls = sorted({nhan[f][cot] for f in thu_tu[i:j + 1]})
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"{cot} = {ls} ngoài {hop_le}")

        # hai sự kiện cùng loại chồng nhau
        for k, (n1, s1, t1, r1) in enumerate(evs):
            for n2, s2, t2, r2 in evs[k + 1:]:
                if n1 == n2 and _so_frame_phu(s1, t1, s2, t2):
                    flag("dms", clip, f"{max(s1, s2)}-{min(t1, t2)}", "chong_lan", "cao", "DMS",
                         f"{n1}: dòng {r1} ({s1}-{t1}) chồng dòng {r2} ({s2}-{t2})")


def _diem(L, clip, frame):
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"].get((clip, frame), []) if p["x"] != "" and p["outside"] == "0"}


def _doan_ear_thap(L, clip):
    """Trả list (mat, doan_idx, frame) cho từng frame eye=open có EAR < 45% mức mở; doan theo mắt."""
    frames = L["frames"][clip]
    thu_tu = [int(r["frame"]) for r in frames]
    eye = {int(r["frame"]): r["eye"] for r in frames}
    ear = {f: {m: ear_mat(_diem(L, clip, f), m) for m in ("mattrai", "matphai")} for f in thu_tu}
    out = []
    for mat in ("mattrai", "matphai"):
        mo = [ear[f][mat] for f in thu_tu if eye[f] == "open" and ear[f][mat] is not None]
        if not mo:
            continue
        muc_mo = statistics.median(mo)
        thap = [eye[f] == "open" and ear[f][mat] is not None and ear[f][mat] < 0.45 * muc_mo for f in thu_tu]
        for i, j in runs(thap):
            if j - i + 1 >= 5:
                tb = statistics.mean(ear[f][mat] for f in thu_tu[i:j + 1])
                for f in thu_tu[i:j + 1]:
                    out.append((mat, (thu_tu[i], thu_tu[j], tb, muc_mo), f))
    return out


def todo4(L, flag):
    """TODO-4: eye=open mà EAR < 45% mức mở của chính clip, đoạn >= 5 frame, từng mắt riêng."""
    for clip in L["frames"]:
        gom = {}
        for mat, (a, b, tb, muc_mo), _ in _doan_ear_thap(L, clip):
            gom[(mat, a, b)] = (tb, muc_mo)
        for (mat, a, b), (tb, muc_mo) in gom.items():
            flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                 f"{mat}: eye=open nhưng EAR~{tb:.2f} < 45% mức mở {muc_mo:.2f} của clip")
