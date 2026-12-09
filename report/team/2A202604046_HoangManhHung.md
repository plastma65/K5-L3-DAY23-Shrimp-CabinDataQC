# Báo cáo cá nhân · Day 23

- MSSV: 2A202604046
- Họ và tên: Hoàng Mạnh Hùng (hung096849)
- Tên nhóm: Shrimp · L3

## Phần việc và bằng chứng

Vai trò: TODO-7 (Bài 4, pose 17 điểm), điểm cộng `seat_theo_hong`, xác nhận mọi cờ OMS Bài 1 + Bài 4 mức cao.

| Việc | Bằng chứng |
| --- | --- |
| TODO-7: person không có skeleton; điểm vừa Occluded vừa Outside; < 6 điểm Visible (còn mốc đầu 1–5) mà không ghi `UNCERTAIN_SCOPE`; đảo L/R chỉ xét vai 6/7 và hông 12/13 (không xét cổ tay vì khoanh tay hợp lệ) | `src/qc_pose.py` · `todo7` → `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr` |
| (+) seat theo hông: trung điểm 12–13 nằm trong đúng một vùng ghế của `so_do_ghe.json` mà khác `seat` → cờ mức `tb`. Bỏ qua khi ghế đã có hai người lớn (checker `trung_ghe` đã hỏi) để không cờ lặp | `src/qc_pose.py` · `seat_theo_hong` |
| Xác nhận 9 cờ OMS trên CAB-B01 bằng `xem.py oms`, cắt ảnh làm bằng chứng | `ket-qua/issue_parts/2A202604046.csv` (I-080 … I-088), `ket-qua/issue/2A202604046_*.png` |

Lô luyện CAB-L01 (đủ module của nhóm hiện có): 32 cờ, 0 cờ nhầm, precision bắt buộc 100%, recall bắt buộc 80,8% (21/26). Phần của mình bắt đủ `pose_dao_lr` (ảnh 10), `pose_thieu_scope` (ảnh 12) và điểm cộng `seat_theo_dau` (ảnh 3); không cờ ảnh 11 (khoanh tay). Bản đầu của `seat_theo_hong` cờ thêm ảnh 2 ann=13, nhưng đó là lỗi `trung_ghe` đã có cờ đúng mã, nên mình thêm điều kiện loại trừ và cờ nhầm về 0.

Lô chấm CAB-B01: 9 cờ OMS (3 Bài 1 cơ bản, 4 TODO-7, 2 seat theo hông), cả 9 mở ảnh đều là lỗi thật.

## Điều rút ra

**Cờ cần kiểm tay: ảnh 38, ann=246 (I-088).** Người này nghiêng đầu hẳn sang vùng S4, box cũng kéo sang S4, nên người gán nhãn chọn `seat=S4`. Nếu nhìn theo đầu thì nhãn có vẻ đúng. Mình mở ảnh: hông, dây chéo #247 và dây hông #248 đều nằm trong S3, nên seat phải tính theo hông là S3. Script chỉ đưa ra câu hỏi (mức `tb`), quyết định là do người xem ảnh.

**Lỗi có thể bỏ lọt.**
- `pose_dao_lr` chỉ bắt khi cả vai lẫn hông có toạ độ; người bị che nửa thân (chỉ còn đầu) mà đảo L/R ở mốc mắt/tai sẽ lọt. Mình không kiểm mắt/tai vì đầu xoay ngang làm x(L) và x(R) gần nhau, dễ cờ nhầm.
- `seat_theo_hong` bỏ qua người có hông Outside hoặc ghế đã trùng hai người lớn; người lớn bế trẻ ngồi lệch ghế cũng không bị bắt.
- Ảnh 15: trẻ trong ghế trẻ em có `belt=unknown`. Đó có thể là đúng (dây ghế trẻ em khác dây xe), nên mình không tự sửa, chỉ ghi seat sai.

Cách xử lý: với lô lớn, lấy mẫu thêm vài ảnh có người ở ghế sau bị che để soát pose bằng mắt, và ghi phần này vào mục rủi ro Ô 4.
