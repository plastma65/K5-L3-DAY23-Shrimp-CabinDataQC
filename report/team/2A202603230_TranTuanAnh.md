# Báo cáo cá nhân · Day 23

- MSSV: 2A202603230
- Họ và tên: Trần Tuấn Anh (plastma65)
- Tên nhóm: Shrimp · L3

## Phần việc và bằng chứng

Vai trò: trưởng nhóm, phụ trách phần hồ sơ (Ô 1, Ô 2, Ô 3) và tích hợp script.

| Việc | Bằng chứng |
| --- | --- |
| Lập kế hoạch, chia việc 5 người, quy ước module và commit | `plan.md`, `TEAM.md` |
| Nối module của nhóm vào script: `goi_module` + `MODULE_NHOM`, module chưa có thì bỏ qua, lỗi import bên trong vẫn báo ra | `src/kiem_cabin.py` |
| TODO-1 kiểm phiếu đồng ý: chỉ clip `real` cần phiếu; phiếu phải tồn tại, đúng người, đủ 6 ô tick, người tham gia tự tick, chưa rút | `src/qc_hoso.py` · `todo1` → `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` |
| TODO-2 chia tập và ma trận phủ: synthetic ở test, một người ở cả train và test, ô (phụ kiện × ánh sáng) dưới mục tiêu | `src/qc_hoso.py` · `todo2` → `synth_trong_test`, `ro_ri_nguoi`, `o_thieu` |
| Thay checker danh tính cơ bản: tên `Ho_Ten` và tên chữ thường, toạ độ có/không chữ GPS, biển số; không cờ "GPS tắt" | `src/qc_hoso.py` · `danh_tinh` |
| Xác nhận 19 cờ hồ sơ trên CAB-B01 bằng cách mở bảng gốc | `ket-qua/issue_parts/2A202603230.csv` (I-001 … I-019) |

Kết quả trên lô luyện CAB-L01 sau phần hồ sơ (các TODO khác chưa nối):

| | Bản gốc | Sau TODO-1, TODO-2 |
| --- | --- | --- |
| Số cờ | 30 | 24 (16 trúng, 8 trùng, 0 nhầm) |
| Precision bắt buộc | 26,7% | 100% |
| Recall bắt buộc | 30,8% | 61,5% (16/26) |

Cả 8 loại lỗi hồ sơ của lô luyện đều bắt đủ. 22 cờ nhầm của bản gốc biến mất: 21 cờ "thiếu phiếu" cho ảnh synthetic (CAB-L01-039) và 1 cờ "GPS tắt" (CAB-L01-032).

Trên CAB-B01, phần hồ sơ ra 30 cờ, gom thành 18 lỗi thật: 2 clip thiếu phiếu, 3 phiếu lỗi (C021 đã rút, C026 thiếu tick `rut_lai`, C045 nhân viên tick hộ) phủ 14 clip, 1 phiếu sai người, 5 dấu vết danh tính, 3 ảnh synthetic ở test, 1 người rò rỉ train/test, 3 ô ma trận thiếu. I-019 là mẫu hợp lệ kiểm ngoài cờ.

## Điều rút ra

**Cờ cần kiểm tay: `cab_2094.mp4` (I-006).** Script báo `phieu_sai_nguoi` vì manifest ghi `person_id = P002` nhưng `consent_id = C001`, mà C001 là phiếu của P001. Script không biết bên nào sai: có thể nhập nhầm mã phiếu (clip đúng là P002, sửa thành C002), cũng có thể nhập nhầm người (clip là P001). Hai cách sửa dẫn tới hệ quả khác nhau: nếu clip là P001 thì cờ rò rỉ train/test của P002 (I-015) cũng phải tính lại, vì 5 clip test của P002 khi đó còn 4. Mình ghi việc cần làm là mở clip xác định người trước, rồi mới sửa manifest và chia tập. Không sửa hàng loạt theo cờ.

**Lỗi có thể bỏ lọt.** Quy tắc danh tính dựa trên mẫu chữ:
- Tên thật chữ thường chỉ bắt được khi bắt đầu bằng họ trong danh sách họ phổ biến; tên có dấu, tên viết liền (`nguyenvanan`) hoặc họ hiếm sẽ lọt.
- Toạ độ chỉ bắt dạng thập phân `21.0285,105.8542`; dạng độ-phút-giây hay địa chỉ chữ ("số 12 Láng Hạ") sẽ lọt.
- Phiếu chỉ kiểm theo bảng: script không biết chữ ký trên phiếu giấy có thật không.

Cách xử lý: khi gộp issue, mình xem tay thêm toàn bộ cột `ghi_chu` khác trống (chỉ 6 dòng) và mọi tên file không theo mẫu `cab_xxxx.mp4` / `syn_xxxx.png`. Với lô lớn hơn, nên thêm bước rà soát tay một mẫu ngẫu nhiên tên file và ghi chú, và ghi rõ phần này trong mục rủi ro của Ô 4.
