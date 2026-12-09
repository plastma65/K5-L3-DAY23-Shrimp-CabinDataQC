# Báo cáo cá nhân · Day 23

- MSSV: 2A202603354
- Họ và tên: Nguyễn Tiến Thịnh (thinhnguyen83205)
- Tên nhóm: Shrimp · L3

## Phần việc và bằng chứng

Phụ trách Bài 2 (mặt nạ dây an toàn, TODO-6) và nhóm OMS nâng cao tuỳ chọn.

| Việc | Bằng chứng |
| --- | --- |
| TODO-6a: person `belt=fastened` mà ghế không có mặt nạ `part=diagonal`. Ghế xét theo seat đã gán và ghế chứa trung điểm hông (pose 12–13, `so_do_ghe.json`), để seat gán sai không sinh cờ thiếu mặt nạ giả. Hai vai đều không Visible thì dây chéo không nhìn thấy được, nên không đòi mặt nạ | `src/qc_day.py` · `todo6` → `thieu_mat_na` |
| TODO-6b: vẽ polygon mặt nạ dây chéo ra ảnh nhị phân (PIL + numpy). Cổ tay 10/11 Visible rơi vào pixel mặt nạ thì cờ mặt nạ phủ tay | `todo6` → `mat_na_phu_tay` (vi_tri `ann=<mặt nạ>;<person>`) |
| TODO-6c: hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn | `todo6` → `mat_na_trung` |
| (+) `belt=fastened` mà hai vai không Visible và ghế không có mặt nạ dây nào; person nằm trong box child_seat nhưng khác seat; child_seat không có trẻ (mức thấp) | `oms_nang_cao` → `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre` |
| Mở 12 ảnh OMS trên CAB-B01 bằng `xem.py`: 3 cờ mức cao, 7 cờ tuỳ chọn, 2 mẫu hợp lệ đối chứng ngoài cờ | `ket-qua/issue_parts/2A202603354.csv` (I-060 … I-071), ảnh `ket-qua/issue/2A202603354_*.png` |

Kết quả trên lô luyện CAB-L01: bắt đủ `that_day_khong_mask` (ảnh 8) và `mask_phu_tay` (ảnh 9). Phần bắt buộc của tôi không có cờ nhầm. Ảnh 11 (tay đặt trên dây, mặt nạ đã tách hai mảnh) không bị cờ. Phần tuỳ chọn bắt được `belt_doan` (ảnh 13) và `thieu_tre` (ảnh 15). Ảnh 14 (bị che nhưng vẫn thấy dây) không bị cờ.

Trước khi chọn ngưỡng 30%, tôi đo độ trùng của mọi cặp mặt nạ ở cả hai lô. Dây chéo và dây ngang cùng ghế luôn chạm nhau ở khoá, khoảng 8–16% diện tích mặt nạ nhỏ hơn. Ca trùng thật duy nhất là ảnh 19 của CAB-B01, trùng 92%. Ngưỡng 30% của đặc tả tách được hai nhóm này.

Trên CAB-B01, phần của tôi ra 3 cờ mức cao và cả 3 là lỗi thật: ảnh 17 thiếu mặt nạ dây chéo S2 (I-060), ảnh 19 có hai mặt nạ lap S1 vẽ chồng (I-061), ảnh 21 mặt nạ dây chéo tô qua bàn tay tài xế (I-062). Trong 7 cờ tuỳ chọn có 3 lỗi thật (I-065, I-066, I-067) và 4 cờ ghế trẻ em trống, đều hợp lệ (I-068 … I-071).

## Điều rút ra

Cờ `ghe_tre_khong_tre` không thể quyết nếu chỉ nhìn nhãn. Trên CAB-B01 có 5 child_seat không có person nào. Năm cờ này giống hệt nhau trong report, nhưng mở ảnh thì chỉ ảnh 36 có một trẻ ngồi trong ghế mà thiếu box person (I-067, lỗi thật). Bốn ghế còn lại trống thật (I-068 … I-071). Vì vậy tôi để quy tắc này ở mức `thap`, coi nó là hàng chờ người mở ảnh, và không gộp nó vào `thieu_mat_na` hay `trung_ghe`.

Cờ mặt nạ phủ tay có điều ngược lại: bản thân "tay chạm dây" không phải lỗi. Ảnh 22 và 24 có tay vắt qua dây, nhưng mặt nạ đã được cắt quanh tay nên hợp lệ. Tôi ghi hai ca này làm mẫu đối chứng (I-063, I-064). Quy tắc chỉ cờ khi pixel mặt nạ thực sự nằm dưới cổ tay Visible.

Chỗ có thể bỏ lọt:
- Quy tắc phủ tay chỉ thử điểm cổ tay. Mặt nạ phủ cẳng tay hay ngón tay mà không chạm đúng pixel cổ tay thì script không bắt. Cổ tay bị Occluded hoặc pose thiếu điểm cũng không được xét.
- Quy tắc thiếu mặt nạ bỏ qua người có hai vai không Visible. Nếu pose gán Occluded sai thì một ca thiếu mặt nạ thật sẽ bị bỏ lọt, và lúc đó chỉ còn cờ `belt_khong_can_cu` báo.
- Tôi chưa kiểm thiếu mặt nạ `lap`, vì đặc tả chỉ đòi dây chéo.
