"""qc_hoso.py — phần hồ sơ của nhóm Shrimp (Trần Tuấn Anh · 2A202603230).

Mỗi hàm nhận (L, flag): L từ nap_lo(), flag là hàm ghi cờ của kiem_cabin.py.
  danh_tinh          thay hoso_danh_tinh_co_ban: tên thật, toạ độ, biển số (Ô 2)
  todo1              TODO-1 · kiểm phiếu đồng ý (Ô 2)
  todo2              TODO-2 · chia tập + ma trận phủ (Ô 1, Ô 3)
Quy tắc lấy từ docstring TODO trong kiem_cabin.py và docs/ma-quy-tac.md.
"""
import re
from collections import Counter, defaultdict

# ---------------------------------------------------------------------
# Danh tính (Ô 2). Báo theo đúng cột chứa dấu vết: file hoặc ghi_chu.
# ---------------------------------------------------------------------
# Ho_Ten viết hoa nối bằng gạch dưới, ví dụ Nguyen_Van_An_ngap.mp4
TEN_HOA = re.compile(r"(?<![A-Za-z])[A-Z][a-z]+(?:_[A-Z][a-z]+){1,3}(?![a-z])")
# họ phổ biến viết thường, nối bằng . hoặc _, ví dụ tran.thi.binh_dms03.mp4
HO_PHO_BIEN = ("nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly|"
               "dinh|trinh|truong|mai|lam|doan|cao|luu|ta|ha|lai|chu|kieu")
TEN_THUONG = re.compile(rf"(?<![a-z])(?:{HO_PHO_BIEN})[._][a-z]+(?:[._][a-z]+)+")
# toạ độ thập phân "21.0285,105.8542" (có hoặc không có chữ GPS)
TOA_DO = re.compile(r"-?\d{1,3}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}")
# biển số VN: 30A-512.34, 51G-12345, 29AB-123.45
BIEN_SO = re.compile(r"(?<![\w.])\d{2}[A-Z]{1,2}\d?-\d{3}\.?\d{2}(?![\w])")


def danh_tinh(L, flag):
    """Bắt tên thật, toạ độ và biển số. Không cờ 'GPS tắt': không có toạ độ thì không lộ vị trí."""
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            text = r[cot]
            if not text:
                continue
            if TEN_HOA.search(text):
                flag("hoso", r["file"], cot, "danh_tinh_ten", "cao", "Ô 2",
                     f"tên thật dạng Ho_Ten trong {cot}: {TEN_HOA.search(text)[0]}")
            elif TEN_THUONG.search(text):
                flag("hoso", r["file"], cot, "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                     f"tên thật chữ thường trong {cot}: {TEN_THUONG.search(text)[0]}")
            if TOA_DO.search(text):
                ma = "danh_tinh_gps" if "gps" in text.lower() else "danh_tinh_gps_nang_cao"
                flag("hoso", r["file"], cot, ma, "cao", "Ô 2", f"toạ độ trong {cot}: {TOA_DO.search(text)[0]}")
            if BIEN_SO.search(text):
                flag("hoso", r["file"], cot, "danh_tinh_bien_so", "cao", "Ô 2",
                     f"biển số trong {cot}: {BIEN_SO.search(text)[0]}")


# ---------------------------------------------------------------------
# TODO-1 · phiếu đồng ý (Ô 2)
# ---------------------------------------------------------------------
O_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")


def todo1(L, flag):
    """Chỉ clip source=real cần phiếu. Phiếu phải tồn tại, đúng person_id, đủ 6 ô tick,
    người tham gia tự tick và chưa rút. Mỗi file manifest một cờ, doi_tuong = tên file."""
    for r in L["manifest"]:
        if r["source"] != "real":
            continue                                   # synthetic không có người thật
        f, cid, pid = r["file"], r["consent_id"], r["person_id"]
        if not cid:
            note = f" (ghi_chu: {r['ghi_chu']})" if r["ghi_chu"] else ""
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2", f"clip thật {pid} không có consent_id{note}")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"] != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} là phiếu của {p['person_id']}, clip của {pid}")
            continue
        ly_do = []
        thieu = [o for o in O_TICK if p.get(o, "").strip() != "1"]
        if thieu:
            ly_do.append("thiếu tick " + ",".join(thieu))
        if p.get("nguoi_tick") != "nguoi_tham_gia":
            ly_do.append(f"người tick = {p.get('nguoi_tick') or 'trống'} (không tự nguyện)")
        if p.get("trang_thai") == "da_rut":
            ly_do.append(f"đã rút {p.get('ngay_rut', '')}".strip())
        if ly_do:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"{cid}/{pid}: " + "; ".join(ly_do))


# ---------------------------------------------------------------------
# TODO-2 · chia tập (Ô 3) + ma trận phủ (Ô 1)
# ---------------------------------------------------------------------
def todo2(L, flag):
    """a) synthetic không ở test; một person_id không có clip ở cả train và test.
    b) đếm clip THẬT theo (phu_kien của người, light); ô < muc_tieu_moi_o -> o_thieu."""
    tap = L["chia_tap"]
    tap_cua_nguoi = defaultdict(lambda: defaultdict(list))
    for r in L["manifest"]:
        f, split = r["file"], tap.get(r["file"], "")
        if r["source"] != "real" and split == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", "dữ liệu synthetic nằm trong tập test")
        if r["person_id"] and split:
            tap_cua_nguoi[r["person_id"]][split].append(f)
    for pid, theo_tap in sorted(tap_cua_nguoi.items()):
        if "train" in theo_tap and "test" in theo_tap:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid}: {len(theo_tap['train'])} clip train, test = " + ";".join(theo_tap["test"]))

    mt = L["muc_tieu"]
    can, hang, cot = mt["muc_tieu_moi_o"], mt["hang"], mt["cot"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        nguoi = L["nguoi"].get(r["person_id"])
        if nguoi:
            dem[nguoi["phu_kien"], r["light"]] += 1
    for pk in hang:
        for light in cot:
            n = dem[pk, light]
            if n < can:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {light}: {n} clip thật < mục tiêu {can}")
