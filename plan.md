# Kế hoạch nhóm Shrimp · Day 23 Cabin Data QC

- Lớp: L3 · Ngày lab: 09/12/2026
- Fork: https://github.com/plastma65/K5-L3-DAY23-Shrimp-CabinDataQC
- Lead: Trần Tuấn Anh (plastma65)
- Mục tiêu điểm script (Coach chạy lại trên CAB-B01): **recall ≥ 85%, precision ≥ 75%**.
  Trên lô luyện nhắm **recall ≥ 80%, precision ≥ 70%** trước khi chạy lô chấm.

Bản gốc trên lô luyện: 30 cờ, precision 26,7%, recall 30,8% (8/26), điểm script 0/40.

---

## 1. Phân công (chia ngẫu nhiên)

| Thành viên | MSSV | GitHub | Phần chính | Module của mình | Điểm cộng (tuỳ chọn) |
|---|---|---|---|---|---|
| Trần Tuấn Anh (lead) | 2A202603230 | plastma65 | TODO-1, TODO-2 (hồ sơ: phiếu, chia tập, ma trận) + tích hợp + Ô 4 | `src/qc_hoso.py` | `danh_tinh_*_nang_cao`, `danh_tinh_bien_so` |
| Doãn Tùng Lâm | 2A202603227 | doantunglam | TODO-3, TODO-4 (DMS: sự kiện ↔ frame, EAR theo clip) | `src/qc_dms.py` | `mar_vs_nhan`, `lech_kich_ban` |
| Nguyễn Đức Hạnh | 2A202603344 | duchanhdev | TODO-5 (Bài 3: cấu trúc 50 điểm mặt) + `ket-qua/prompt_ai.md` | `src/qc_bai3.py` | `diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc` |
| Nguyễn Tiến Thịnh | 2A202603354 | thinhnguyen83205 | TODO-6 (Bài 2: mặt nạ dây an toàn) | `src/qc_day.py` | `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre` |
| Hoàng Mạnh Hùng | 2A202604046 | hung096849 | TODO-7 (Bài 4: pose 17 điểm) + xác nhận cờ OMS Bài 1 có sẵn | `src/qc_pose.py` | `seat_theo_hong` |

Mọi người đều làm thêm:
- Xác nhận cờ phần của mình (mở ảnh/video bằng `src/xem.py`), ghi **≥ 5 issue** vào tệp riêng (mục 4).
- Báo cáo cá nhân `report/team/<MSSV>_<HoTen>.md` (theo `mau/bao_cao_ca_nhan.md`).
- Ô 5 tự chấm: `local/tu_cham_<MSSV>.csv`, **không commit** (git bỏ qua), nộp riêng trên LMS.
- Tự nộp URL fork public trên LMS bằng tài khoản cá nhân.

---

## 2. Cách viết code để không giẫm chân nhau

Mỗi người **chỉ sửa file module của mình**. Lead là người duy nhất sửa `src/kiem_cabin.py`
(nối các module vào, bỏ `hoso_thieu_phieu_co_ban` khỏi `main()` sau khi xong TODO-1).

Quy ước module: mỗi hàm nhận `(L, flag)`. `L` là dict trả về từ `nap_lo()`, `flag` là hàm ghi cờ của `kiem_cabin.py`.

```python
# src/qc_dms.py  (ví dụ của Lâm — mỗi người đổi tên file/hàm theo bảng)
from cabin_chuan import GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, ear_mat, runs

def todo3(L, flag):
    ...
    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS", "mô tả ngắn")

def todo4(L, flag):
    ...
```

Tên hàm cố định để lead nối:

| Module | Hàm bắt buộc | Hàm tuỳ chọn |
|---|---|---|
| `qc_hoso.py` | `todo1(L, flag)`, `todo2(L, flag)` | `danh_tinh_nang_cao(L, flag)` |
| `qc_dms.py` | `todo3(L, flag)`, `todo4(L, flag)` | `mar_kich_ban(L, flag)` |
| `qc_bai3.py` | `todo5(L, flag)` | `vi_tri(L, flag)` |
| `qc_day.py` | `todo6(L, flag)` | `oms_nang_cao(L, flag)` |
| `qc_pose.py` | `todo7(L, flag)` | `seat_theo_hong(L, flag)` |

- Cần `gop_frame` hoặc `diem_dung_duoc` thì import bên trong hàm: `from kiem_cabin import gop_frame`.
- Mã quy tắc, `phan`, định dạng `vi_tri` phải đúng [bảng mã QC](docs/ma-quy-tac.md), nếu không grader không cộng.
- Đọc docstring TODO của mình trong `src/kiem_cabin.py`. Đó là đặc tả.
- Chưa có module của ai thì `kiem_cabin.py` vẫn chạy (lead nối bằng try/except ImportError).

### Tự kiểm phần của mình trên lô luyện

```powershell
.\.venv\Scripts\python.exe src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
.\.venv\Scripts\python.exe src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
```

Đạt khi: mọi loại lỗi phần mình ở mục "Recall theo loại lỗi" đủ (x/x), và quy tắc của mình
không xuất hiện ở "Ca hợp lệ bị cờ nhầm" / "Cờ không khớp đáp án nào".

Chỉ tiêu lô luyện từng phần (lỗi bản gốc đang bỏ lọt):

| Người | Lỗi phải bắt được trên CAB-L01 | Bẫy không được cờ |
|---|---|---|
| Tuấn Anh | `phieu_da_rut` (P012), `phieu_thieu_muc` (C015), `synth_trong_test` ×2, `ro_ri_nguoi` (P003), `o_thieu` ×3 | 21 cờ thiếu phiếu cho synthetic (CAB-L01-039), "GPS" không có toạ độ (CAB-L01-032) |
| Lâm | `ngap_lech` (cab_9001), `nham_khong_su_kien` (cab_9002 80–123), `nhan_mat_sai` (cab_9004 142–159) | clip đeo kính: EAR thấp nhưng mắt mở |
| Hạnh | `dao_trai_phai` (cab_9002 160–190), `trung_point_id` (cab_9003 40–49), `occ_va_out` (cab_9003 300–310) | — |
| Thịnh | `that_day_khong_mask` (ảnh 8), `mask_phu_tay` (ảnh 9) | tay đặt trên dây là hợp lệ |
| Hùng | `pose_dao_lr` (ảnh 10), `pose_thieu_scope` (ảnh 12) | cổ tay bắt chéo (khoanh tay) là hợp lệ |

Chỉ dùng đáp án lô luyện để tự luyện. Không viết quy tắc "cứng" theo tên clip/ảnh: script phải chạy đúng trên CAB-B01.

---

## 3. Quy tắc commit (bắt buộc — mỗi người đều phải có commit)

1. Clone fork bằng tài khoản GitHub của mình, cấu hình tên/email đúng tài khoản đó:
   ```powershell
   git clone https://github.com/plastma65/K5-L3-DAY23-Shrimp-CabinDataQC.git
   cd K5-L3-DAY23-Shrimp-CabinDataQC
   git config user.name "<Họ tên>"
   git config user.email "<id>+<username>@users.noreply.github.com"
   ```
2. Làm trên `main`. **Luôn pull trước khi push**:
   ```powershell
   git pull --rebase origin main
   git push origin main
   ```
3. Mỗi người tối thiểu **3 commit**, chỉ chứa file của mình:
   - `[Day23][<MSSV>] <TODO-x>: ...` → `src/qc_<phan>.py`
   - `[Day23][<MSSV>] issue: ...` → `ket-qua/issue_parts/<MSSV>.csv` (+ ảnh `ket-qua/issue/<MSSV>_*.png`)
   - `[Day23][<MSSV>] bao cao ca nhan` → `report/team/<MSSV>_<HoTen>.md`
4. Không `git add .`: chỉ `git add <file của mình>`. Không commit `.venv/`, `r_luyen.csv`, ảnh `xem_*.png` ở gốc, `local/`.
5. Không sửa `kiem_cabin.py`, `cabin_chuan.py`, dữ liệu `lo/`, `luyen/`. Cần đổi gì thì nhắn lead.

---

## 4. Xác nhận cờ và issue list

Sau khi lead chạy lô chấm và push `ket-qua/report_CAB-B01.csv`, mỗi người lọc cờ phần mình và mở xem:

```powershell
.\.venv\Scripts\python.exe src/xem.py dms lo/CAB-B01 cab_1003 160   # frame có vẽ 50 điểm
.\.venv\Scripts\python.exe src/xem.py ear lo/CAB-B01 cab_1003       # EAR/MAR theo thời gian
.\.venv\Scripts\python.exe src/xem.py oms lo/CAB-B01 21             # ảnh + box, mặt nạ dây, pose
```

- Ghi vào `ket-qua/issue_parts/<MSSV>.csv`, **cùng header với `mau/issue_list.csv`**.
- Mã issue theo dải riêng để khỏi trùng:
  Tuấn Anh `I-001…019`, Lâm `I-020…039`, Hạnh `I-040…059`, Thịnh `I-060…079`, Hùng `I-080…099`.
- `quyet_dinh`: `loi_that` hoặc `hop_le` (cờ nhầm cũng ghi, đó là bằng chứng đã mở ảnh).
- `nguoi_xu_ly`: GitHub username của mình. `bai_phien_ban_dieu_khoan`: dẫn đúng guideline (Day21-DMS / Day22-OMS / Bài x).
- Ảnh cắt lưu `ket-qua/issue/<MSSV>_<doi_tuong>_<vi_tri>.png`, hoặc ghi toạ độ. Cờ hồ sơ: ghi tên bảng · khoá dòng · cột.
- **Bắt buộc:** mọi cờ OMS mức `cao` phải có issue → Thịnh (mặt nạ dây), Hùng (pose + Bài 1 có sẵn: `trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh`).
- Lead gộp các tệp `issue_parts/` thành `ket-qua/issue_list.csv` (≥ 20 dòng).

---

## 5. Việc riêng của lead

- [ ] Điền `TEAM.md` (tên nhóm, lớp, MSSV, phần việc, người kiểm chéo).
- [ ] Commit nối module vào `kiem_cabin.py` (try/except ImportError), push sớm để mọi người pull.
- [ ] TODO-1, TODO-2 trong `src/qc_hoso.py`, bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`.
- [ ] Khi đủ module: chạy lô luyện, rồi chạy lô chấm, commit `ket-qua/report_CAB-B01.csv`.
- [ ] Gộp issue list, điền Ô 4 `report/team/group_report.md`, quyết định Release / Hold / Rework.
- [ ] Soát fork: `git status`, chạy lại report để khớp với file đã commit, nhắc mọi người nộp LMS + Ô 5.

Người kiểm chéo (đọc code + chạy thử phần của người kia):
Tuấn Anh ↔ Lâm, Hạnh → Thịnh, Thịnh → Hùng, Hùng → Hạnh.

---

## 6. Mốc thời gian nội bộ (09/12)

| Mốc | Việc | Ai |
|---|---|---|
| Ngay khi nhận tin | Clone, tạo venv, chạy lô luyện bản gốc (thấy 30 cờ) | Cả nhóm |
| Sau khi lead push bản nối | Pull, tạo module của mình | Cả nhóm |
| **18:00** | Push module, phần mình đạt chỉ tiêu lô luyện | Cả nhóm |
| 19:00 | Lead push `report_CAB-B01.csv` lô chấm | Lead |
| **21:30** | Push issue (≥ 5 dòng/người) + báo cáo cá nhân | Cả nhóm |
| 22:30 | Gộp issue, Ô 4, chạy lại report, soát fork | Lead |
| **23:59** | Mỗi người tự nộp URL fork + Ô 5 trên LMS | Cả nhóm |

Kẹt quá 30 phút thì nhắn nhóm ngay, đừng ngồi một mình.
