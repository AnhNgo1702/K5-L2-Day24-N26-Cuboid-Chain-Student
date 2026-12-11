# Kiểm lại luật R_MA_DAT (E6 hộp ma mặt đất) · TH

Luật do DG viết trong `ket-qua/checks.py` (commit `152c30b` / `f763589`), TH kiểm lại theo phân công trong `TEAM.md` (`DG / TH`).

## Cách luật đang chạy

Với mỗi hộp có ít nhất 5 điểm (các hộp `< 5` điểm đã do `R_PTS` xử lý), luật lấy mặt sàn tham chiếu `floor = ground_z(box) + 0,3 m` (nếu `ground_z` là `None` thì dùng `bottom + 0,3 m`) và gắn cờ `E6` khi số điểm trong hộp có `z > floor` nhỏ hơn `MA_DAT_MIN_ABOVE_PTS = 5`.

## Kết quả trên 8 cảnh giả lập (`test_rule_ma_dat.py`)

> Lưu ý: Ca giả lập dùng để kiểm biên logic và **không** tính vào số đo mục 2 của `script_report.md`.

| Ca | Kỳ vọng | Bản hiện tại | Bản đề xuất |
| --- | --- | --- | --- |
| 1 · Hộp ma thuần mặt đường (40 điểm, `z ≈ 0`) | cờ 1 | ✓ | ✓ |
| 2 · Hộp ma chìm đáy 0,6 m (`ground = 0,0 m`) | cờ 1 | ✓ | ✓ |
| 3 · Hộp ma mặt đường dày + 8 điểm nhiễu vỉa hè (5,1%) | cờ 1 | ✗ bỏ sót | ✓ |
| 4 · Xe thật bị nhiễu `ground_z > nóc hộp` (tái hiện `r1_L1_T s01f18 #18317`) | không cờ | ✗ **cờ nhầm** | ✓ |
| 5 · Xe thật bị nhiễu `ground_z` nằm trong thân xe (`p5 < ground - 0,5 m`) | không cờ | ✗ **cờ nhầm** | ✓ |
| 6 · Xe thật bình thường trên đường phẳng (77% điểm trên đất) | không cờ | ✓ | ✓ |
| 7 · Người đi bộ thật trên đường phẳng (60% điểm trên đất) | không cờ | ✓ | ✓ |
| 8 · Hộp thưa `< 5` điểm (3 điểm) | không cờ (`R_PTS` lo) | ✓ | ✓ |
| **Tổng** | | **5/8** | **8/8** |

Ngoài ra, test 9 kiểm tra công tắc `MA_DAT_EGO_RADIUS` cho đề xuất `ĐX-02` (mặc định tắt `0.0` → `[]`; khi bật `2.5` → cờ `['99']` cho hộp cách LiDAR `1,10 m`).

## Kiểm chứng trên dữ liệu VF thật của nhóm N26

Đã chạy đối chiếu cả bản hiện tại và bản đề xuất trên toàn bộ snapshot hiện có (`r0_L1…L5` = 491 hộp, `r1_L1…L5_T` = 416 hộp, `r1_L4_K1` = 93 hộp; `RANGE_M = 50`):

1. **Loại bỏ 1 cờ nhầm xác nhận trên `r1_L1_T`:** hộp Car thật `s01f18 #18317` (`18,4 m`, `457` điểm trong hộp với `z ∈ [-1,41; -0,45] m`, `bottom = -1,76 m`, `top = -0,34 m`) có kết cấu cao trong vành 4 m nên `ground_z = +1,21 m > top`, làm bản hiện tại tính `0` điểm trên mặt đường và gắn cờ nhầm. Bản đề xuất đưa số cờ `R_MA_DAT` trên `r1_L1_T` từ `1` về `0`.
2. **Bắt thêm 1 hộp ma thật bị xóa trên `r0_L5`:** hộp `s05f46 #504` (`18,5 m`, `137` điểm trong hộp nhưng chỉ `27` điểm cao hơn mặt đường `19,7%`, bị tác giả xóa khi tạo `r1_L5_T`; hộp thật gần nhất trong `r1_L5_T` cách `20,7 m`).
3. **Giữ nguyên toàn bộ 6 cờ đúng trên `r0` và không sinh cờ nhầm mới trên `r1`:**
   - 6 hộp ma `r0` vẫn bị bắt đầy đủ: `r0_L1 s01f18 #18323`, `r0_L5 s05f44 #478`, `r0_L5 s05f46 #493, #500, #505, #507`.
   - Trên toàn bộ `416` hộp `r1_L1…L5_T` và `93` hộp `r1_L4_K1`, bản đề xuất không phát sinh thêm cờ nhầm nào (`r1_L3_T s03f22 #281` ở `32,5 m`, `7` điểm / `3` điểm trên đất vẫn được giữ cờ kiểm tra ở cả hai bản).

## Phát hiện

1. **`ground_z` bị vật cao ở vành 4 m làm nhiễu gây cờ nhầm xe thật (`r1_L1_T s01f18 #18317`).** Khi `ground_z >= top` hoặc `percentile(pts_z, 5) < ground_z - 0,5 m`, ước lượng mặt đường đang nằm phía trên thân xe thật. Sửa: hạ về `floor = bottom + MA_DAT_ABOVE` trong các trường hợp này.
2. **Ngưỡng cứng `< 5` điểm bỏ sót hộp ma mặt đường đông điểm hoặc lẫn vài điểm vỉa hè (`r0_L5 s05f46 #504`).** Sửa: bổ sung điều kiện tỷ lệ `n_above / len(pts) < 0,20` (`MA_DAT_MAX_ABOVE_RATIO = 0,20`).
3. **Bằng chứng bổ sung cho `ĐX-02` (hộp ma trên xe thu dữ liệu `< 2,5 m`):** trên 5 bản `r0_L1…L5` có tới **6** hộp ma nằm ngay trên xe thu (`r0_L4 s04f32 #10309` ở `1,06 m`, cùng 5 hộp ở `r0_L5`: `s05f09 #370` `0,65 m`, `s05f14 #421` `0,28 m`, `s05f32 #447` `1,40 m`, `s05f44 #474` `0,42 m`, `s05f46 #491` `0,42 m`), tất cả đều bị tác giả xóa. Để sẵn tham số `MA_DAT_EGO_RADIUS = 0,0` (tắt mặc định) và **chỉ bật `2,5`** nếu Coach duyệt `ĐX-02`.
4. **Giới hạn hình học giải thích recall `0/6` của `E6` trên L4 (`audit_log_r1.csv`):** cả 6 hộp `E6` của L4 (`#10248` xe đạp chia sẻ đỗ không người lái, `#10251` biển báo công trình, `#10265/#10272/#10318` hàng rào vàng, `#10290` nóc nhà chờ) đều là vật thể đứng cao `0,9–1,4 m` với `27–73` điểm (`58–80%`) nằm trên mặt đường. Luật theo độ cao điểm không thể phân biệt kết cấu đứng không phải xe với xe thật, nên vẫn bắt buộc soi camera theo `R-N26-02`. Ngoài ra, không dùng ngưỡng `z_span` đơn thuần để bắt hộp mặt đường vì các xe thật bị che chỉ trúng một tia LiDAR (`r1_L3_T s03f08 #245` có `z_span = 0,12 m`, `s03f15 #258` có `z_span = 0,01 m`) đều có 100% điểm nằm cao trên mặt đất.

## Đề xuất

DG là Script lead, nên DG quyết định có ghép thay đổi vào `ket-qua/checks.py` hay không (thay 2 hằng `MA_DAT_*` và hàm `rule_ma_dat` bằng nội dung tệp [rule_ma_dat_de_xuat.py](rule_ma_dat_de_xuat.py)). Trước khi chốt:

```sh
python cong-cu/de-xuat-luat/test_rule_ma_dat.py ket-qua/checks.py
python cong-cu/de-xuat-luat/test_rule_ma_dat.py ket-qua/checks.py cong-cu/de-xuat-luat/rule_ma_dat_de_xuat.py
python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --data-vf "DUONG_DAN_DATA_VF" --round 1 --out ket-qua/script_eval_r1.json
```

Ghi lại số cờ và precision trước/sau sửa vào `ket-qua/script_report.md` khi đủ audit vòng 1. Giữ cột "Viết / người kiểm lại" của `R_MA_DAT` là `DG / TH`.
