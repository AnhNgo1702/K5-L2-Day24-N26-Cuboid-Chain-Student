# Guideline v1 · Nhóm N26 · Day 24

> Quy tắc **giữ nguyên như v0**: chưa đề xuất nào trong `cr_form.csv` được Coach duyệt tại thời điểm nộp.

Phạm vi: cuboid **Shape** từng frame, vật trong **50 m** tính từ LiDAR (ưu tiên ≤ 30 m). Lớp cố định: **Car, Truck, Bus, Pedestrian, Cyclist** (định nghĩa Day 13). Kích thước tham chiếu: Bảng 4.3 Day 13. Mỗi hộp kiểm ở Top, Side, Front rồi đối chiếu ảnh camera.

| Rule ID | Chủ đề | Quy tắc (đo được) | Kiểm ở đâu | Vi phạm |
| --- | --- | --- | --- | --- |
| R-N26-01 | Che khuất | `occluded = 1` khi vật khác che ≥ 20% chiều dài hoặc chiều cao của vật (trên ảnh camera, hoặc phần cụm điểm bị khuyết ở view Top); dưới 20% thì `occluded = 0`. Hộp vẫn bao trọn phần suy luận được, kích thước theo Bảng 4.3. | Camera + Top | E8 |
| R-N26-02 | Thưa điểm | Vẽ hộp khi có ≥ 10 điểm LiDAR thuộc vật, hoặc 5–9 điểm và camera thấy rõ lớp (≈ quy tắc 15–20% thể tích của Day 13). Dưới 5 điểm và camera không rõ thì không vẽ, ghi `LOW_VISIBILITY` vào `ghi_chu`. Hộp vẽ trên < 5 điểm không có vật = hộp ma. | Top + camera | E5 / E6 |
| R-N26-03 | Hướng đầu | Trục +X (vạch đỏ) chỉ về **đầu xe**, xác nhận bằng camera (đèn pha, kính chắn gió hoặc đèn hậu). Yaw lệch ≤ 30° so với trục dài cụm điểm. Xe đứng yên: theo đầu xe. Pedestrian: hướng đi hoặc hướng mặt. Cyclist: hướng bánh trước. | Top + camera | E1 (lệch > 90° = nặng; 30–90° = chính) |
| R-N26-04 | Đáy chạm đường | \|đáy hộp − mặt đường quanh hộp\| ≤ 0,15 m; quá 0,3 m là lỗi. Sửa bằng cách **kéo cả hộp** ở Side (giữ `h`), không kéo riêng cạnh đáy. | Side | E2 |
| R-N26-05 | Ranh giới Car/Truck | Bán tải (thùng hở phía sau) → **Truck**. Van chở người (có cửa kính hai bên thân sau) → **Car**. Van chở hàng (thân sau kín, không cửa kính) → **Truck**. Xe không phải Bus mà dài > 6,2 m hoặc cao > 2,1 m → **Truck**. Không chắc thì chọn theo camera và ghi `UNCERTAIN_CLASS`. | Camera + kích thước | E4 |
| R-N26-06 | Kích thước, tâm | Mỗi chiều l, w, h lệch ≤ 15% so với vật và nằm trong Bảng 4.3 ± 15%. Tâm hộp lệch ≤ 0,3 m so với cụm điểm; không có điểm của vật nằm ngoài mép hộp. | Top, Side, Front | E3 / E7 |

## Bảng mã lỗi đã chốt (E1–E8, nhóm không thêm E9/E10)

| Mã | Lỗi | Mức |
| --- | --- | --- |
| E1 | Sai hướng: lệch > 90° (ngược đầu) / lệch 30–90° | nặng / chính |
| E2 | Đáy lơ lửng hoặc chìm > 0,3 m | chính |
| E3 | Kích thước lệch > 15% hoặc ngoài Bảng 4.3 | chính |
| E4 | Sai lớp (Pedestrian ↔ Cyclist là nặng) | nặng / chính |
| E5 | Thiếu vật trong 50 m | nặng nếu ≤ 30 m, còn lại chính |
| E6 | Hộp ma hoặc hộp trùng | chính |
| E7 | Lệch tâm > 0,3 m | chính |
| E8 | Sai `occluded` theo R-N26-01 | nhẹ |

Ghi nhật ký: mỗi lỗi một dòng, cột `ghi_chu` ghi **Rule ID + số đo**, ví dụ `R-N26-04: đáy cao 0,45 m ở Side`. Mọi thay đổi quy tắc phải qua `cr_form.csv` và chỉ áp dụng khi `trang_thai = da_duyet`.

## Changelog v0 → v1

Không có thay đổi quy tắc được áp dụng. Bốn đề xuất đang chờ duyệt:

| Đề xuất | Rule ID | Nội dung đề nghị | Căn cứ | Trạng thái |
| --- | --- | --- | --- | --- |
| ĐX-01 | R-N26-04 | Xe > 30 m: lấy mặt đường của hộp gần nhất cùng làn | Audit K1 của L4: 5 lỗi E2, 2/5 ở > 30 m | cho_duyet |
| ĐX-02 | R-N26-02 | Xóa hộp có tâm cách LiDAR < 2,5 m | Pre-label L4: 1/89 hộp chồng lên xe thu dữ liệu | cho_duyet |
| ĐX-03 | R-N26-02 | Bắt buộc xác nhận cụm điểm chưa có hộp trong 30 m | Audit K1 của L4: 11 lỗi E5, 6/11 có ≥ 60 điểm trong 30 m | cho_duyet |
| ĐX-04 | R-N26-06, phạm vi | Đơn A: 30 m; dung sai 5% / 10% | Chỉ dùng nếu Coach công bố Đơn A | cho_duyet |
