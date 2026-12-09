# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Trần Tuấn Anh (lead nhóm Shrimp · L3)   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Report: `ket-qua/report_CAB-B01.csv`, sinh bằng `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` ở cùng commit với tệp này (chạy hai lần cho kết quả giống hệt). Issue: `ket-qua/issue_list.csv` (57 dòng, gộp bằng `src/gop_issue.py` từ `ket-qua/issue_parts/<MSSV>.csv`).

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest · 56 phiếu · 110 người · 354 dòng chia tập · 15 ô ma trận | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2 880 frame · 11 sự kiện · 143 695 dòng điểm mặt | 17 | 15 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn (97 person, 10 child_seat, 7 item, 150 mặt nạ dây) · 1 632 dòng pose | 19 | 10 |
| **Tổng** | | **65** | **51** (9 `tb`, 5 `thap`) |

Quy tắc chạy:
- Hồ sơ (`src/qc_hoso.py`): danh tính (tên, toạ độ, biển số), TODO-1 phiếu đồng ý, TODO-2 chia tập + ma trận.
- DMS: `src/qc_dms.py` (TODO-3 sự kiện ↔ frame, TODO-4 EAR theo ngưỡng từng clip) và `src/qc_bai3.py` (TODO-5 cấu trúc 50 điểm, + điểm ngoài hộp, nhảy điểm, thứ tự dọc).
- OMS: Bài 1 có sẵn, `src/qc_day.py` (TODO-6 mặt nạ dây, + dây thiếu căn cứ, ghế trẻ em), `src/qc_pose.py` (TODO-7 pose, + seat theo hông).

Kiểm trên lô luyện CAB-L01 trước khi chạy lô chấm: precision bắt buộc 100%, recall bắt buộc 100% (26/26), điểm cộng recall 5/5, precision 71,4%.

## 2. Người xem gì
- Đã mở ảnh/video/bảng: **65/65 cờ** (cách chọn: mở tất cả, vì lô nhỏ; ưu tiên toàn bộ 10 cờ OMS mức cao). Mỗi người xác nhận cờ của quy tắc mình viết bằng `src/xem.py` (OMS, frame DMS, biểu đồ EAR/MAR) hoặc mở bảng hồ sơ theo khoá dòng; ảnh cắt ở `ket-qua/issue/`. Nhiều cờ cùng một lỗi được gom một issue (ví dụ 14 cờ phiếu → I-003, I-004, I-005; 2 cờ EAR hai mắt cab_1004 → I-029).
- Trong số đã mở: **61 cờ lỗi thật, 4 cờ hợp lệ** -> precision ước lượng = 61/65 ≈ **94%**. Cả 4 cờ hợp lệ là `ghe_tre_khong_tre` mức `thap` (ghế trẻ em trống thật: I-068 … I-071); quy tắc này cố ý là câu hỏi. Mọi cờ mức `cao` và `tb` đều là lỗi thật.
- Mẫu kiểm tay ngoài cờ (mục KHÔNG bị cờ): **4 mục, thấy 0 lỗi** -> chưa thấy lỗi lọt, nhưng mẫu nhỏ nên chỉ là tín hiệu, không phải ước lượng chắc:
  - I-019 `cab_2019.mp4` ghi chú "GPS tắt khi thu": không có toạ độ, hợp lệ.
  - I-046 `cab_1006` 122–188, mặt ngửa (head=up) với camera táp-lô: thứ tự dọc mắt/mũi/miệng đảo là hợp lệ.
  - I-063 ảnh 22, I-064 ảnh 24: tay đặt trên dây, mặt nạ đã cắt quanh tay, hợp lệ.
  - Rà thêm toàn bộ 6 dòng `ghi_chu` khác trống và 2 tên file khác mẫu `cab_xxxx` / `syn_xxxx`: đều đã bị cờ hoặc là I-019.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được:
  - OMS: box lỏng/lệch, box thiếu hẳn cho người không ngồi trong ghế trẻ em, `age`/`belt` sai nhưng vẫn nằm trong tập giá trị hợp lệ, mặt nạ dây lẹm ra ngoài dây.
  - DMS: nhãn `head`/`gaze` sai nhưng nhất quán với sự kiện; điểm Bài 3 lệch nhẹ (< 10% bề rộng mặt) hoặc lệch đều cả skeleton; ngáp không có sự kiện khi `mouth` cũng gán sai (chưa có quy tắc MAR, chưa đối chiếu số sự kiện với `kich_ban.csv`).
  - Hồ sơ: tên thật viết liền hoặc họ hiếm, toạ độ dạng độ-phút-giây hoặc địa chỉ chữ; phiếu chỉ kiểm theo bảng, không kiểm được chữ ký trên phiếu giấy.
- Quy tắc còn báo nhầm nhiều:
  - `ghe_tre_khong_tre`: 4/5 cờ là ghế trống thật. Giữ ở mức `thap` vì cờ còn lại (I-067) là trẻ bị thiếu nhãn person; muốn bớt nhầm cần thêm đặc trưng ảnh, script nhãn không phân biệt được.
  - `ear_vs_nhan`: cờ đúng cả 2 nhưng nguyên nhân khác nhau: cab_1003 là lóa kính làm sai điểm mắt (I-028, sửa điểm, giữ nhãn), cab_1004 là nhãn mắt sai (I-029). Mỗi cờ EAR phải mở video, không sửa hàng loạt theo một hướng.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: **Hold** (chưa gửi khách), kèm danh sách Rework nhãn cho người gán.
- Lý do (dẫn mã issue):
  - Đồng ý (pháp lý, chặn giao): P021 đã rút đồng ý nhưng 5 clip còn trong lô (I-003); 14 clip khác vướng phiếu: thiếu phiếu (I-001, I-002), phiếu thiếu tick `rut_lai` (I-004), nhân viên tick hộ (I-005), phiếu sai người (I-006).
  - Danh tính lộ trong tên file/ghi chú: tên thật (I-007, I-008), toạ độ (I-009, I-010), biển số (I-011).
  - Chia tập sai làm hỏng đánh giá model: synthetic trong test (I-012 … I-014), P002 rò rỉ train/test (I-015, phụ thuộc I-006).
  - Lỗi nhãn cần sửa: DMS sự kiện/frame (I-020 … I-027, I-029), điểm Bài 3 (I-028, I-040 … I-045), mặt nạ dây (I-060 … I-062), OMS Bài 1/nâng cao (I-065 … I-067, I-080 … I-083, I-088), pose (I-084 … I-087).
  - Không chọn Release vì còn dữ liệu của người đã rút đồng ý. Không trả cả lô Rework vì 49 lỗi thật tập trung ở số ít clip/ảnh; phần còn lại sạch theo script và mẫu kiểm tay.
- Việc phải xong trước khi gửi khách:
  1. Xoá 5 clip + nhãn của P021, ghi log xoá, báo team model (I-003). Tạm giữ ngoài lô các clip của I-001, I-002, I-004, I-005 cho tới khi có phiếu hợp lệ; mở `cab_2094.mp4` xác định người rồi sửa I-006, sau đó chia lại tập P002 (I-015).
  2. Đổi tên file và xoá toạ độ/biển số khỏi `ghi_chu` (I-007 … I-011); chuyển 3 ảnh synthetic về train (I-012 … I-014).
  3. Người gán sửa nhãn theo cột `viec_can_lam` của các issue lỗi nhãn ở trên; mở ảnh/video trước khi sửa, không sửa hàng loạt theo cờ.
  4. Chạy lại `src/kiem_cabin.py` trên lô đã sửa: không còn cờ mức `cao`; cờ còn lại chỉ là `ghe_tre_khong_tre` mức `thap` đã xác nhận hợp lệ.
  5. Ma trận phủ thiếu 15 clip thật người đeo khẩu trang (`nang_gat` 0/10, `dem_ir` 7/10, `ham` 8/10: I-016 … I-018). Không chặn giao lô này nhưng ghi vào yêu cầu thu lô sau và báo khách biết độ phủ.
