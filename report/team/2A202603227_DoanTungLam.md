# Báo cáo cá nhân · Day 23

- MSSV: 2A202603227
- Họ và tên: Doãn Tùng Lâm (doantunglam)
- Tên nhóm: Shrimp · L3

## Phần việc và bằng chứng

Phụ trách phần DMS: đối chiếu sự kiện với nhãn frame (TODO-3) và EAR theo từng clip (TODO-4).

| Việc | Bằng chứng |
| --- | --- |
| TODO-3: sự kiện ↔ nhãn frame hai chiều. Sự kiện eyes_closed có frame eye=open; yawn/phone dưới một nửa frame đúng nhãn; đoạn eye=closed ≥16, mouth=yawn ≥30, gaze=phone ≥30 frame không có sự kiện phủ một nửa; nhãn ngoài `GIA_TRI`; hai sự kiện cùng loại chồng nhau | `src/qc_dms.py` · `todo3` → `su_kien_vs_frame`, `frame_thieu_su_kien`, `gia_tri_khong_hop_le`, `chong_lan` |
| TODO-4: EAR từng mắt so với mức mở của chính clip (trung vị EAR ở frame eye=open); cờ đoạn ≥5 frame có EAR < 45% mức mở mà nhãn là open | `src/qc_dms.py` · `todo4` → `ear_vs_nhan` |
| Xác nhận 10 cờ DMS trên CAB-B01 bằng `xem.py` (biểu đồ EAR/MAR và frame có 50 điểm) | `ket-qua/issue_parts/2A202603227.csv` (I-020 … I-029), ảnh trong `ket-qua/issue/2A202603227_*.png` |

Kết quả phần DMS trên lô luyện CAB-L01: bắt đủ `ngap_lech` (cab_9001), `nham_khong_su_kien` (cab_9002, 80–123) và `nhan_mat_sai` (cab_9004, 142–159). Phần DMS không có cờ nhầm, và clip đeo kính cab_9002 không bị cờ.

Hai chỗ đã chỉnh sau lần chạy đầu để bớt cờ trùng với lỗi gốc:
- Sự kiện có `end < start` đã bị cờ `end_nho_hon_start`. Ở TODO-3 tôi chỉ dùng nó (đổi chỗ hai đầu) để tính phần phủ, nên không phát sinh thêm cờ `frame_thieu_su_kien`.
- Sự kiện đã quá ngắn thì bỏ qua ở TODO-3. Frame eye=open mà EAR đã thấp thì để TODO-4 báo, TODO-3 không đếm lại.

Trên CAB-B01, 10 cờ DMS của tôi quy về 8 lỗi gốc (I-022/I-023 và I-026/I-027 mỗi cặp là một lỗi). Sáu lỗi gốc là lỗi thật ở sự kiện hoặc nhãn: cab_1002, cab_1005, cab_1001, cab_1003 (230–277), cab_1004 (gaze trống, 300–304), cab_1007. Một lỗi nhãn do EAR (cab_1004, 92–109) và một lỗi điểm Bài 3 (cab_1003, 154–171).

## Điều rút ra

Cờ `ear_vs_nhan` ở cab_1003, frame 154–171 là ca cần mở ảnh mới quyết được. EAR mắt trái chỉ khoảng 0,04 trong khi nhãn là `eye=open`, nên nhìn con số dễ kết luận nhãn sai. Mở frame 160 thì thấy clip đeo kính, kính trái có vệt lóa trắng, còn mắt phải mở bình thường với EAR vẫn cao. Vì vậy nhãn `open` đúng và lỗi nằm ở các điểm mắt trái của Bài 3. Tôi ghi issue I-028 là sửa điểm, giữ nguyên nhãn.

Ngược lại, cờ cùng loại ở cab_1004 (92–109) là lỗi nhãn thật: cả hai mắt cùng EAR khoảng 0,05, cùng một sự kiện eyes_closed 70–109 mà nhãn chỉ `closed` tới khoảng frame 91. Quy tắc `ear_vs_nhan` mới chỉ nói có chuyện lệch. Việc phân biệt hai ca chỉ làm được ở bước mở ảnh và nhìn từng mắt.

Chỗ có thể bỏ lọt:
- TODO-4 chỉ xét frame đang gán `eye=open`. Nếu mắt mở thật nhưng nhãn là `closed` thì script không bắt.
- Mức mở lấy theo trung vị cả clip. Clip mà phần lớn thời gian mắt nhắm hoặc nửa nhắm sẽ có mức mở thấp, ngưỡng 45% cũng thấp theo và dễ bỏ sót.
- TODO-3 dùng ngưỡng cứng 16/30/30 frame. Các đoạn sát ngưỡng có thể bị bỏ qua hoặc cờ nhầm.
- Tôi chưa có issue `hop_le` nào cho phần DMS, vì mọi cờ trên CAB-B01 đều là lỗi thật.
