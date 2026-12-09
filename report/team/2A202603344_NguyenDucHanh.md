# Báo cáo cá nhân · Day 23

- MSSV: 2A202603344
- Họ và tên: Nguyễn Đức Hạnh
- Tên nhóm: Shrimp

## Phần việc và bằng chứng

Phụ trách **TODO-5 (Bài 3 · cấu trúc 50 điểm mặt)** trong `src/qc_bai3.py` và `ket-qua/prompt_ai.md`,
kèm ba quy tắc tuỳ chọn `diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc`.

Quy tắc đã cài (`todo5`, `vi_tri`), mỗi hàm nhận `(L, flag)`:
- `trung_point_id`: Point ID lặp trong cùng `group` của một frame.
- `thieu_skeleton`: mọi điểm của một skeleton không có dòng nào.
- `occ_va_out`: điểm vừa `occluded=1` vừa `outside=1`.
- `dao_trai_phai`: trung bình `x` `mattrai` ≥ `matphai` (hoặc lông mày) — trái/phải tính theo ảnh.
- (+) `nhay_diem`: skeleton nhảy trung vị > 10% bề rộng mặt giữa hai frame liền (bỏ frame kề đoạn đảo).
- (+) `diem_ngoai_hop`: điểm có toạ độ nằm ngoài hộp mặt.
- (+) `thu_tu_doc`: thứ tự dọc mắt < mũi < miệng, chỉ xét `head=front`.

Kết quả trên lô luyện CAB-L01 (`cham_report`): phần Bài 3 bắt đủ cả 3 lỗi bắt buộc
(`dao_trai_phai`, `trung_point_id`, `occ_va_out` = 1/1 mỗi loại) và 2/2 lỗi điểm cộng
(`nhay_diem` cab_9001 f150, `diem_ngoai_hop` cab_9004 f260), 0 cờ nhầm. Toàn script:
precision 100%, recall bắt buộc 84,6% (22/26), 33/40 điểm.

Trên lô chấm CAB-B01 tôi đã xác nhận 7 cờ Bài 3 và ghi issue I-040…I-046
(`ket-qua/issue_parts/2A202603344.csv`), mỗi cờ kiểm bằng số liệu toạ độ thật trong dữ liệu:
- I-040 cab_1002 30-60 `dao_trai_phai` (f45: mean x mắt trái 703 > phải 593, head=front) — lỗi thật.
- I-041 cab_1005 200-209 `trung_point_id` (f205: Point ID 20 lặp, thiếu 21) — lỗi thật.
- I-042 cab_1006 20-80 `thieu_skeleton` (longmayphai không có dòng nào trong 61 frame) — lỗi thật.
- I-043 cab_1006 220-230 `occ_va_out` (điểm 27) — lỗi thật.
- I-044 cab_1001 180-181 `nhay_diem` (moingoai nhảy 45 px / 248 px bề rộng) — lỗi thật.
- I-045 cab_1007 f90 `diem_ngoai_hop` (điểm 11 ở x=851,9 > face_x2=774) — lỗi thật.
- I-046 cab_1006 122-188 `thu_tu_doc` với head=up — hợp lệ, giữ nguyên.

## Điều rút ra

**Ca cần kiểm tay:** cab_1006 122-188 có mắt thấp hơn mũi về trục dọc, nhưng cả đoạn đều
`head=up` (mặt ngửa về camera táp-lô). Đây là hình học hợp lệ chứ không phải lỗi Bài 3.
Ban đầu quy tắc cờ cả đoạn; sau khi đối chiếu cột `head` của `frames.csv` tôi giới hạn thứ tự dọc
ở `head=front`, nên không còn cờ nhầm.

**Lỗi có thể bỏ lọt:** `dao_trai_phai` chỉ đáng tin khi dùng trung bình cả cụm 8 điểm thay vì từng
điểm (lóa kính, điểm nhiễu một frame sẽ gây báo động giả). Vì vậy tôi so trung bình `x` của cả
`mattrai` với `matphai`, và với `nhay_diem` bỏ các frame kề đoạn đảo để một lỗi không bị đếm hai lần.
