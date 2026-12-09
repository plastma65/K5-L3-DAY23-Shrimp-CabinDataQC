"""gop_issue.py — gộp issue của từng thành viên thành ket-qua/issue_list.csv (nhóm Shrimp).

Chạy từ gốc repo:
  python src/gop_issue.py                 # kiểm + ghi ket-qua/issue_list.csv
  python src/gop_issue.py --check         # chỉ kiểm, không ghi
  python src/gop_issue.py --report ket-qua/report_CAB-B01.csv --parts ket-qua/issue_parts

Kiểm:
  - header mỗi tệp khớp mau/issue_list.csv, đủ số cột;
  - ma_issue không trùng giữa các tệp, nằm trong dải của người đó (plan.md mục 4);
  - phan, quyet_dinh hợp lệ; vi_tri OMS dạng ann=<id>; ô bắt buộc không trống;
  - đường dẫn ảnh cắt (nếu có) tồn tại;
  - tổng ≥ 20 issue và MỌI cờ OMS mức cao trong report đã có issue (SUBMISSION.md).
Lỗi -> in ra và thoát mã 1, KHÔNG ghi issue_list.csv. Cảnh báo -> vẫn ghi.
"""
import argparse, csv, glob, os, re, sys
from collections import Counter

MAU = os.path.join("mau", "issue_list.csv")
TOI_THIEU = 20
PHAN = {"hoso", "dms", "oms"}
QUYET_DINH = {"loi_that", "hop_le"}
BAT_BUOC = ("ma_issue", "phan", "doi_tuong", "anh_cat_hoac_toa_do", "bai_phien_ban_dieu_khoan",
            "quyet_dinh", "viec_can_lam", "nguoi_xu_ly", "quy_tac_script")
# dải mã issue theo plan.md mục 4
DAI_MA = {"2A202603230": (1, 19), "2A202603227": (20, 39), "2A202603344": (40, 59),
          "2A202603354": (60, 79), "2A202604046": (80, 99)}
MA = re.compile(r"I-(\d{3})")
ANN = re.compile(r"ann=(\d+(?:\s*;\s*\d+)*)")
DUOI_ANH = (".png", ".jpg", ".jpeg")


def doc(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def ann_ids(vi_tri):
    m = ANN.fullmatch(vi_tri.strip())
    return {x.strip() for x in m[1].split(";")} if m else set()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--parts", default=os.path.join("ket-qua", "issue_parts"))
    ap.add_argument("--report", default=os.path.join("ket-qua", "report_CAB-B01.csv"))
    ap.add_argument("--out", default=os.path.join("ket-qua", "issue_list.csv"))
    ap.add_argument("--check", action="store_true", help="chỉ kiểm, không ghi tệp")
    a = ap.parse_args()

    loi, canh_bao = [], []
    header = doc(MAU)[0]
    tep = sorted(glob.glob(os.path.join(a.parts, "*.csv")))
    if not tep:
        sys.exit(f"Không có tệp nào trong {a.parts}/")

    rows, nguon = [], {}
    for path in tep:
        mssv = os.path.splitext(os.path.basename(path))[0]
        data = doc(path)
        if not data or data[0] != header:
            loi.append(f"{path}: header khác mau/issue_list.csv")
            continue
        dai = DAI_MA.get(mssv)
        if dai is None:
            canh_bao.append(f"{path}: tên tệp không phải MSSV trong plan.md")
        for i, r in enumerate(data[1:], start=2):
            vt = f"{path}:{i}"
            if not any(c.strip() for c in r):
                continue
            if len(r) != len(header):
                loi.append(f"{vt}: {len(r)} cột, cần {len(header)}")
                continue
            d = {k: v.strip() for k, v in zip(header, r)}
            for k in BAT_BUOC:
                if not d[k]:
                    loi.append(f"{vt}: thiếu {k}")
            m = MA.fullmatch(d["ma_issue"])
            if not m:
                loi.append(f"{vt}: ma_issue '{d['ma_issue']}' phải dạng I-001")
            elif dai and not dai[0] <= int(m[1]) <= dai[1]:
                canh_bao.append(f"{vt}: {d['ma_issue']} ngoài dải I-{dai[0]:03d}…I-{dai[1]:03d} của {mssv}")
            if d["ma_issue"] in nguon:
                loi.append(f"{vt}: {d['ma_issue']} trùng với {nguon[d['ma_issue']]}")
            nguon[d["ma_issue"]] = vt
            if d["phan"] not in PHAN:
                loi.append(f"{vt}: phan '{d['phan']}' không thuộc {sorted(PHAN)}")
            if d["quyet_dinh"] not in QUYET_DINH:
                loi.append(f"{vt}: quyet_dinh '{d['quyet_dinh']}' phải là loi_that hoặc hop_le")
            if d["phan"] == "oms" and not ann_ids(d["vi_tri"]):
                loi.append(f"{vt}: OMS cần vi_tri dạng ann=<id> hoặc ann=<id>;<id>")
            anh = d["anh_cat_hoac_toa_do"]
            if anh.lower().endswith(DUOI_ANH) and not os.path.exists(anh):
                loi.append(f"{vt}: không thấy ảnh {anh} (ghi đường dẫn tương đối từ gốc repo)")
            rows.append((d, mssv))

    # mọi cờ OMS mức cao phải có issue
    if os.path.exists(a.report):
        with open(a.report, encoding="utf-8-sig", newline="") as f:
            co_cao = [c for c in csv.DictReader(f) if c["phan"] == "oms" and c["muc"] == "cao"]
        oms_issue = [d for d, _ in rows if d["phan"] == "oms"]
        thieu = [c for c in co_cao
                 if not any(d["doi_tuong"] == c["doi_tuong"] and ann_ids(d["vi_tri"]) & ann_ids(c["vi_tri"])
                            for d in oms_issue)]
        for c in thieu:
            loi.append(f"thiếu issue cho cờ OMS cao: ảnh {c['doi_tuong']} {c['vi_tri']} {c['quy_tac']}")
        print(f"Cờ OMS mức cao trong {a.report}: {len(co_cao)}, đã có issue: {len(co_cao) - len(thieu)}")
    else:
        canh_bao.append(f"chưa có {a.report}: chưa kiểm được cờ OMS mức cao")

    if len(rows) < TOI_THIEU:
        loi.append(f"mới có {len(rows)} issue, cần ít nhất {TOI_THIEU}")

    print(f"Đọc {len(tep)} tệp, {len(rows)} issue")
    for mssv, n in sorted(Counter(m for _, m in rows).items()):
        print(f"  {mssv}: {n}")
    for (p, q), n in sorted(Counter((d["phan"], d["quyet_dinh"]) for d, _ in rows).items()):
        print(f"  {p:5s} {q:9s} {n}")
    for x in canh_bao:
        print("CẢNH BÁO:", x)
    for x in loi:
        print("LỖI:", x)
    if loi:
        sys.exit(f"{len(loi)} lỗi -> chưa ghi {a.out}")
    if a.check:
        print("Kiểm xong, không lỗi (--check: không ghi tệp)")
        return
    rows.sort(key=lambda x: x[0]["ma_issue"])
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(d for d, _ in rows)
    print(f"Đã ghi {len(rows)} issue -> {a.out}")


if __name__ == "__main__":
    main()
