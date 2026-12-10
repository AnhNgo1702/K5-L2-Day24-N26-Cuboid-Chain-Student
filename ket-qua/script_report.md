# Báo cáo sprint script · Nhóm N26 · Day 24

Script: `ket-qua/checks.py` (9 hàm luật, 8 luật đang bật; R_CENTER_OFFSET tắt, lý do ở mục 1). Đo bằng `scripts/script_eval.py` trên snapshot `_T` (dòng audit lượt 2) và `_K1` (dòng audit lượt 3) của L1–L5. Không đo trên `_K2`.

```sh
python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --data-vf "DUONG_DAN_DATA_VF" --round 1 --flags-out ket-qua/flags_eval_r1.csv --out ket-qua/script_eval_r1.json
```

## 1 · Các luật

| Luật | Mã lỗi | Viết / người kiểm lại | Ý tưởng | Ngưỡng |
| --- | --- | --- | --- | --- |
| R_DAY | E2 | starter | Khoảng hở đáy so với mặt đường quanh hộp | > 0,3 m |
| R_SIZE | E3 | starter | Kích thước ngoài khoảng Bảng 4.3 | ± `SIZE_TOL` = 15% |
| R_PTS | E6 | starter | Quá ít điểm LiDAR trong hộp | < 5 điểm |
| R_NGUOC_DAU | E1 | DG / VU | Hộp xe ngược chiều với **mọi** xe song song cùng làn/hàng đỗ | 12 m, song song ≤ 20°, lệch ngang ≤ 2,5 m, ≥ 2 xe |
| R_LECH_HUONG | E1 | DG / | Trục dài cụm điểm (PCA, đã bỏ điểm của hộp khác) lệch yaw hộp | > 30°, ≥ 30 điểm, tỉ số trị riêng ≥ 3, độ dài cụm 0,5–1,2 × l, bỏ hộp trong 3 m quanh xe thu |
| R_TRUNG | E6 | DG / DU | Hai hộp cùng frame chồng nhau, cờ hộp ít điểm hơn | BEV-IoU > 0,3 |
| R_MA_DAT | E6 | DG / TH | Hộp có điểm nhưng gần như toàn điểm mặt đường | < 5 điểm cao hơn mặt đường 0,3 m |
| R_CENTER_OFFSET | E7 | TA | Tâm XY cụm điểm trong hộp lệch tâm hộp. **Đang tắt** (`USE_CENTER_OFFSET = False`): trên nhãn đúng Day 14 trung vị độ lệch ≈ 1,0 m vì LiDAR chỉ thấy mặt gần của xe | > 0,30 m |
| R_LECH_TAM | E7 / E3 | DG / TA | Điểm vật tràn ra vành 0,6 m ngoài hộp; tràn một phía = E7, hai phía đối diện = E3 | ≥ 10 điểm và > 12% số điểm trong hộp |

Kiểm thử trên cảnh giả lập (mặt đường phẳng + 7 xe): mỗi luật mới bắt đúng ca được cài sẵn, các hộp đúng không bị cờ. Ca giả lập **không** tính vào số đo ở mục 2.

### Thử trước trên dữ liệu VF của Day 14 (không tính vào số đo ở mục 2)

Chạy `checks.py` trên nhãn đã sửa của DG ở Day 14 (`ref`, 132 hộp, 15 frame) và pre-label PointPillars cùng các frame đó (`pred`, 265 hộp). Ghép `pred` với `ref` bằng BEV-IoU ≥ 0,5: 143/265 hộp `pred` không ghép được (hộp ma hoặc lệch nặng), tức 54% hộp `pred` có lỗi.

| Luật | Cờ trên `ref` (132 hộp) | Cờ trên `pred` (265 hộp) | Cờ `pred` trúng hộp có lỗi |
| --- | ---: | ---: | ---: |
| R_DAY | 27 | 83 | 60/83 |
| R_SIZE | 9 | 0 | — |
| R_PTS | 1 | 2 | 2/2 |
| R_NGUOC_DAU | 0 | 0 | — |
| R_LECH_HUONG | 2 | 4 | 2/4 |
| R_TRUNG | 0 | 0 | — |
| R_MA_DAT | 1 | 8 | 7/8 |
| R_LECH_TAM | 13 | 86 | 73/86 |
| R_CENTER_OFFSET (khi bật) | 121 | 195 | 82/195 |

Đã chỉnh hai luật sau lần chạy đầu: R_NGUOC_DAU từ 11 cờ (2/11 trúng hộp lỗi) xuống 0 nhờ thêm điều kiện cùng làn; R_LECH_HUONG từ 16 cờ trên `pred` và 8 cờ trên `ref` xuống 4 và 2 nhờ bỏ điểm của hộp khác và giới hạn độ dài cụm điểm. R_CENTER_OFFSET cờ 121/132 hộp `ref` (92%) và chỉ 82/195 cờ trên `pred` trúng hộp lỗi (42%, thấp hơn tỉ lệ lỗi nền 54%), nên nhóm tắt luật này để cổng QC vòng 2 không bị ngập cờ; R_LECH_TAM bắt E7 bằng điểm tràn mép thay thế. `ref` là nhãn sửa nhanh của một người nên cờ trên `ref` chưa chắc là cờ nhầm.

## 2 · Kết quả vòng 1 (từ `script_eval_r1.json`)

| Chỉ số | Tử số | Mẫu số | Giá trị |
| --- | ---: | ---: | ---: |
| Recall (lỗi audit được cờ) | | | |
| Precision tối thiểu (cờ khớp audit) | | | |

### Theo mã lỗi

| Mã | Audit | Cờ | Khớp | Recall | Precision tối thiểu |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1 | | | | | |
| E2 | | | | | |
| E3 | | | | | |
| E6 | | | | | |
| E7 | | | | | |

`null` = mẫu số bằng 0 (không có dòng audit hoặc không có cờ). Ghi lý do cạnh từng ô `null`.

### Theo luật

| Luật | Cờ | Khớp | Precision tối thiểu | Nhận xét |
| --- | ---: | ---: | ---: | --- |
| R_DAY | | | | |
| R_SIZE | | | | |
| R_PTS | | | | |
| R_NGUOC_DAU | | | | |
| R_LECH_HUONG | | | | |
| R_TRUNG | | | | |
| R_MA_DAT | | | | |
| R_LECH_TAM | | | | |

## 3 · Ví dụ (đã mở bằng `bev_viz.py` trên đúng snapshot ghi trong cột `snapshot`)

Cờ đúng (tối đa 3):

| Luật | Snapshot | Frame | Box | Vì sao đúng |
| --- | --- | --- | --- | --- |
| | | | | |

Cờ nhầm (tối đa 2):

| Luật | Snapshot | Frame | Box | Vì sao nhầm |
| --- | --- | --- | --- | --- |
| | | | | |

## 4 · Hạn chế đã biết

- R_NGUOC_DAU có thể cờ nhầm xe đi một mình ở làn ngược chiều khi quanh nó chỉ có xe chiều kia.
- R_LECH_HUONG chỉ tin trục PCA khi cụm điểm đủ dài. Xe chỉ thấy một mặt (dạng chữ L) có thể cho trục sai.
- R_LECH_TAM cần vật có điểm rõ quanh mép; xe đỗ sát nhau đã được trừ điểm thuộc hộp khác, nhưng vật chưa có hộp (E5) vẫn có thể gây cờ.
- R_PTS và R_MA_DAT có thể cờ vật thật bị che khuất nặng.

## 5 · Thay đổi ngưỡng và cổng QC vòng 2

| Thời điểm | Thay đổi | Lý do (có số) |
| --- | --- | --- |
| Phút 145 | Đơn đổi yêu cầu: ... (ví dụ `RANGE_M = 30` nếu là đơn A) | |

Vòng 2: chạy `checks.py` trên phần vừa sửa trước khi chuyền. Số cờ / đã sửa / giữ lại kèm lý do ghi ở `co_bi_script_co` trong `audit_log_r2.csv`.
