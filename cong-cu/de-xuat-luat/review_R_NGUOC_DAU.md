# Kiểm lại luật R_NGUOC_DAU (E1 ngược đầu) · VU

Luật do DG viết trong `ket-qua/checks.py` (commit `152c30b`), VU kiểm lại theo phân công T4.

## Cách luật đang chạy

Với mỗi xe (Car, Truck, Bus), luật lấy các xe **song song** (trục lệch ≤ 20°) và **cùng làn** (lệch ngang ≤ 2,5 m) trong bán kính 12 m. Luật cờ E1 khi có ít nhất 2 xe như vậy và hộp ngược chiều với **tất cả** các xe đó.

## Kết quả trên 10 cảnh giả lập (`test_rule_nguoc_dau.py`)

| Ca | Kỳ vọng | Bản hiện tại | Bản đề xuất |
| --- | --- | --- | --- |
| A · Làn 3 xe cách 7 m, xe giữa ngược | cờ 2 | ✓ | ✓ |
| B · Làn 4 xe, **xe đầu hàng** ngược | cờ 1 | ✗ bỏ sót (chỉ 1 xe trong 12 m) | ✓ |
| C · Hai làn ngược chiều cách 3,5 m | không cờ | ✓ | ✓ |
| F · Đường hẹp, làn ngược cách 2,4 m | không cờ | ✗ **cờ nhầm xe đúng** | ✓ |
| F2 · Làn ngược cách 2,0 m | không cờ | ✗ cờ nhầm | ✓ |
| H · Làn xe thưa cách 13 m, xe giữa ngược | cờ 2 | ✗ bỏ sót | ✓ |
| I · Làn 6 xe, **2 xe ngược liền nhau** | cờ 3 và 4 | ✗ **cờ xe 5 (đúng), sót cả 3 và 4** | ✓ |
| J · Làn chỉ 2 xe | không cờ | ✓ | ✓ |
| K · 2 xe cuối hàng cùng quay đầu kia | mơ hồ | không cờ | không cờ |
| L · Xe lệch nhẹ 15° vẫn cùng chiều | không cờ | ✓ | ✓ |
| **Tổng** | | **4/10** | **9/10** |

Bản ghép đề xuất vào `checks.py` cũng đã chạy được trên đám điểm VF thật (s01f00), không lỗi.

## Phát hiện

1. **Điều kiện "ngược với tất cả" vừa bỏ sót vừa cờ nhầm (ca I).** Khi pre-label có 2 xe ngược liền nhau, mỗi xe sai đều thấy một xe cùng chiều với mình, nên không bị cờ. Trong khi đó, xe đúng ở cuối hàng lại thấy cả 2 xe sai ngược chiều, nên bị cờ. PointPillars hay mắc lỗi ngược đầu theo cụm, nên ca này có thể gặp thật. Sửa: cờ khi **≥ 2 xe** và **≥ 75%** xe cùng làn ngược với hộp.
2. **Ngưỡng cùng làn 2,5 m quá rộng (ca F, F2).** Tâm hai xe ở hai làn ngược chiều trên đường hẹp chỉ cách nhau 2–3 m, nên xe đúng bị cờ. Xe cùng làn thường lệch ngang dưới 1 m. Sửa: `NGUOC_DAU_LANE` từ 2,5 xuống 1,5 m.
3. **Bán kính 12 m quá ngắn (ca B, H).** Với khoảng cách xe từ 7 m trở lên, xe đầu hoặc cuối hàng chỉ có 1 xe trong 12 m nên không bao giờ bị xét. Sửa: `NGUOC_DAU_RADIUS` từ 12 lên 20 m. Ngưỡng làn 1,5 m giữ cho bán kính lớn không kéo theo làn bên cạnh.
4. **Hạn chế còn lại, không sửa được bằng luật hình học.**
   - Bãi đỗ: xe đỗ cạnh nhau lệch ngang 2,5–3 m nên không bao giờ "cùng làn". Luật không bắt ngược đầu ở bãi đỗ, và cũng không nên bắt, vì xe đỗ lùi vào chỗ là chuyện bình thường. Các ca này phải kiểm bằng camera theo R-N26-03 (đề xuất ĐX-02).
   - Ca K: một nhóm xe cuối hàng cùng quay đầu kia có thể là xe đỗ thật, nên luật bỏ qua là chấp nhận được.

## Đề xuất

Thay 4 hằng `NGUOC_DAU_*` và hàm `rule_nguoc_dau` trong `ket-qua/checks.py` bằng nội dung tệp [rule_nguoc_dau_de_xuat.py](rule_nguoc_dau_de_xuat.py). Hằng `NGUOC_DAU_MIN_NEIGHBORS` được thay bằng `NGUOC_DAU_MIN_OPPOSITE` và `NGUOC_DAU_SHARE`. DG là Script lead, nên DG quyết định có ghép vào hay không. Trước khi chốt:

1. Chạy lại bộ thử: `python cong-cu/de-xuat-luat/test_rule_nguoc_dau.py ket-qua/checks.py`. Kết quả phải là 9/10.
2. DG chạy lại phép thử trên dữ liệu Day 14 (`ref` và `pred`) như trong `script_report.md`. Bản hiện tại cho 0 cờ trên cả hai. Ghi số cờ mới và số cờ trúng hộp lỗi.
3. Sau T3, đo trên dữ liệu thật bằng `script_eval.py` và so precision của R_NGUOC_DAU giữa hai bản. Chỉ giữ bản đề xuất nếu precision không giảm. Ghi cả hai con số vào `script_report.md`, vì kết quả trên cảnh giả lập không tính vào số đo.

Ghi chú cho DG về ĐX-04 (Đơn A): `SIZE_TOL` đang dùng một giá trị chung cho mọi lớp. Đơn A cần 5% cho Car, Truck, Bus và 10% cho Pedestrian, Cyclist, nên `size_range` phải nhận dung sai theo lớp.
