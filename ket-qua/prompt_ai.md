# Quy tắc nhờ AI viết · Nguyễn Đức Hạnh (2A202603344)

## 1. Dữ liệu vào
- Tệp `dms/face_points.csv`, cột: `clip, frame, group, skeleton, point_id, x, y, occluded, outside`.
- Tệp `dms/frames.csv`, cột: `clip, frame, face_x1, face_y1, face_x2, face_y2, head, …`.
- 50 điểm mỗi frame chia 7 skeleton: `longmaytrai 0–4`, `longmayphai 5–9`, `songmui 10–13`,
  `mattrai 14–21`, `matphai 22–29`, `moingoai 30–41`, `moitrong 42–49`.
- Toạ độ là pixel; `x` rỗng hoặc `outside=1` nghĩa là không có toạ độ dùng được.

## 2. Quy tắc (chép từ guideline Day 21 · Bài 3, không để AI đoán)
- **Trùng Point ID**: trong cùng một `group` ở một frame, mỗi `point_id` chỉ xuất hiện một lần.
- **Thiếu skeleton**: nếu mọi điểm của một skeleton không có dòng nào ở frame đó -> thiếu hẳn.
- **Occluded + Outside**: một điểm không được vừa `occluded=1` vừa `outside=1`.
- **Trái/phải THEO ẢNH**: trung bình `x` của `mattrai` (14–21) phải nhỏ hơn `matphai` (22–29);
  `longmaytrai` (0–4) nhỏ hơn `longmayphai` (5–9). Trái ảnh là số nhỏ hơn, không theo vai người.
- **Gộp đoạn**: các frame liền nhau cùng lỗi gộp thành một cờ, `vi_tri = "a-b"` (tính cả hai đầu).
- **(+) Nhảy điểm**: một skeleton nhảy trung vị > 10% bề rộng mặt (`face_x2-face_x1`) giữa hai frame liền.
- **(+) Ngoài hộp**: điểm có toạ độ nằm ngoài `[face_x1, face_x2] × [face_y1, face_y2]`.
- **(+) Thứ tự dọc**: trung bình `y` mắt < mũi < miệng, chỉ khi `head=front` (mặt ngửa hợp lệ).

## 3. Kết quả ra
Thêm dòng vào `ket-qua/report_CAB-B01.csv` với cột
`phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`:
- `phan=dms`, `doi_tuong=<mã clip>`, `vi_tri="a-b"` (một đoạn, đúng định dạng),
  `quy_tac` một trong `trung_point_id, thieu_skeleton, occ_va_out, dao_trai_phai, nhay_diem, diem_ngoai_hop, thu_tu_doc`,
  `bai="Bài 3"`, `chi_tiet` mô tả ngắn.

## 4. Ràng buộc
- Chỉ thư viện chuẩn (`statistics`, `csv`, `collections`).
- Dưới 15 dòng mỗi quy tắc; không đọc ảnh/video.
- Không dán ảnh mặt hay video vào trợ lý AI.

## Thử trước khi tin (trên lô luyện CAB-L01, đáp án che tới khi kiểm)

| Bộ thử | Kỳ vọng | Kết quả script |
| --- | --- | --- |
| 5 đoạn SAI cố ý | đủ 5 cờ | 5/5: `dao_trai_phai` cab_9002 160-190, `trung_point_id` cab_9003 40-49, `occ_va_out` cab_9003 300-310, `nhay_diem` cab_9001 150, `diem_ngoai_hop` cab_9004 260 |
| 5 đoạn ĐÚNG | 0 cờ | 0: các frame mắt mở bình thường, lông mày đúng thứ tự, khẩu trang Outside hợp lệ |

**Chỗ phải sửa code AI viết:** bản nháp cờ mọi frame có điểm nhảy mỗi điểm riêng -> quá nhiều cờ
trùng (24 cờ cho cùng một sự kiện ở cab_9001 f180). Sửa: gộp theo skeleton + trung vị, chỉ cờ khi
trung vị > 10% bề rộng mặt, và bỏ các frame kề đoạn `dao_trai_phai` (điểm nhảy về chỗ cũ là hệ quả, không phải lỗi mới).
