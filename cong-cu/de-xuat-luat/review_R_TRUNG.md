# Kiểm lại luật R_TRUNG (E6 hộp trùng) · DU

Luật do DG viết trong `ket-qua/checks.py` (commit `152c30b`), DU kiểm lại theo phân công T4.

## Cách kiểm

1. Đối chiếu `bev_iou` với IoU tính bằng Monte Carlo (400 000 điểm) trên 5 cặp hộp có xoay. Hai cách lệch nhau tối đa 0,008, nên phần giao đa giác (Sutherland–Hodgman) tính đúng, kể cả khi hai hộp ngược hướng 180°.
2. Chạy luật trên 7 cảnh giả lập (`test_rule_trung.py`), rồi chạy thử trên đám điểm VF thật (s01f00) để chắc chắn không bị lỗi khi chạy.

| Ca | Kỳ vọng | Bản hiện tại | Bản đề xuất |
| --- | --- | --- | --- |
| 1 · Hai hộp trùng khít, ID 1 và 2 | cờ 2 | cờ 2 ✓ | cờ 2 ✓ |
| 2 · Hai hộp trùng khít, ID 9 và 10 | cờ 10 (hộp thêm sau) | **cờ 9 ✗** | cờ 10 ✓ |
| 3 · Lệch 1,5 m, IoU ≈ 0,5, hộp 2 ít điểm hơn | cờ 2 | ✓ | ✓ |
| 4 · Lệch 3 m, IoU < 0,3 | không cờ | ✓ | ✓ |
| 5 · Ba hộp chồng nhau | cờ 2 và 3 | ✓ | ✓ |
| 6 · Đơn B: hộp người nằm trong hộp xe máy | không cờ nếu Coach chọn Đơn B | cờ người | không cờ khi bật `TRUNG_BO_QUA_CAP` ✓ |
| 7 · Hai xe đỗ sát nhau, cách 2 m | không cờ | ✓ | ✓ |

## Phát hiện

1. **Lỗi tie-break theo ID (cần sửa).** Hai hộp trùng khít luôn có cùng số điểm, nên luật quyết định bằng ID. Code so ID dạng chuỗi: `"9" > "10"`, vì vậy với cặp 9 và 10 luật cờ hộp 9 (hộp cũ). Chú thích trong code lại nói sẽ cờ "hộp có ID lớn hơn". ID trong snapshot là ID shape của CVAT, luôn là số. `script_eval.py` ghép cờ với nhật ký theo `(frame, box_id, ma_loi)`. Nếu luật cờ nhầm hộp trong cặp, cùng một ca sẽ thành một cờ nhầm và một lỗi bỏ sót, làm giảm cả precision lẫn recall. Cách sửa: so ID theo số (`_id_key`).
2. **Đơn đổi yêu cầu B làm luật cờ nhầm hàng loạt.** Đơn B tách Cyclist thành hộp người và hộp xe. Hai hộp này chồng nhau với IoU khoảng 0,3–0,4, nên luật sẽ cờ hộp người là hộp trùng. Nếu phút 145 Coach chọn Đơn B, đặt `TRUNG_BO_QUA_CAP = {frozenset({"Pedestrian", "Cyclist"})}` và ghi thay đổi này vào `script_report.md` mục 5. Với Đơn A thì không cần đổi gì.
3. **Hạn chế đã biết, không sửa.**
   - Hộp nhỏ nằm lọt trong hộp lớn, ví dụ hộp Car trong hộp Truck quá to, có IoU ≈ 0,38 nên bị cờ. Luật cờ hộp ít điểm hơn (Car), trong khi hộp sai có thể là Truck. Vẫn nên mở BEV xem lại.
   - Hộp trùng nhưng co nhỏ (IoU < 0,3) sẽ lọt. Đây là cái giá của ngưỡng 0,3 mà hướng dẫn lab đặt ra.

## Đề xuất

Thay hàm `rule_trung` và hằng `TRUNG_IOU` trong `ket-qua/checks.py` bằng nội dung tệp [rule_trung_de_xuat.py](rule_trung_de_xuat.py). DG là Script lead, nên DG quyết định có ghép vào hay không. Sau khi ghép:

```sh
python cong-cu/de-xuat-luat/test_rule_trung.py ket-qua/checks.py                      # phải ra 6 dòng OK
python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --data-vf "Data-VF" --round 1 --out ket-qua/script_eval_r1.json
```

Ghi số cờ và precision của R_TRUNG trước và sau khi sửa vào `script_report.md`. Cột "Viết / người kiểm lại" của R_TRUNG giữ là `DG / DU`.
