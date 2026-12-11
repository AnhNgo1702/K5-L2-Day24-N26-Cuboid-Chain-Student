# Báo cáo điểm yếu v0 · Nhóm N26

> **Dữ liệu một phần.** Mới có lượt K1 của L4 (1/10 lượt kiểm vòng 1). "Chưa kiểm" nghĩa là chưa ai kiểm phần đó, không phải không có lỗi. Mới 2/5 thành viên (VU, TH) chốt mục tiêu cải thiện (TH tạm đo bằng cờ checks.py trên r1_L5_T.csv vì L5 chưa có lượt K1 từ TA).

Nguồn: `audit_log_r1.csv` (47 dòng: 47 dòng lượt 2, 0 dòng lượt 3), lịch `schedule.csv`.
Mẫu số "10 hộp": số hộp trong `r<vòng>_L<n>_T.csv` trong 50 m, giữ nguyên ở hai vòng.
Bảng xếp theo thứ tự phần việc L1…L5, không theo số lỗi.

## Bảng 1 · Mã lỗi × tác giả (vòng 1)

| Tác giả | E1 | E6 | E7 | E8 | Tổng | Hộp trong phần | Lỗi / 10 hộp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TA | chưa kiểm | chưa kiểm | chưa kiểm | chưa kiểm | chưa kiểm | 86 | chưa kiểm |
| DG | chưa kiểm | chưa kiểm | chưa kiểm | chưa kiểm | chưa kiểm | 49 | chưa kiểm |
| DU | chưa kiểm | chưa kiểm | chưa kiểm | chưa kiểm | chưa kiểm | 59 | chưa kiểm |
| VU | 1 | 3 | 2 | 3 | 9 | 88 | 1,02 |
| TH | chưa kiểm | chưa kiểm | chưa kiểm | chưa kiểm | chưa kiểm | 132 | chưa kiểm |
| **Phần đã kiểm** | 1 | 3 | 2 | 3 | 9 |  |  |

## Bảng 2 · Lỗi bị bỏ lọt × người kiểm 1

Chưa tính được: chưa có lượt K2 nào.

## Mỗi người một điểm yếu, một hành động

| Thành viên | Điểm yếu (có số) | Hành động đo được ở vòng 2 | Chỉ số kiểm tra | Vòng 1 | Mục tiêu |
| --- | --- | --- | --- | ---: | ---: |
| TA |  |  |  | — | — |
| DG |  |  |  | — | — |
| DU |  |  |  | — | — |
| VU | Lượt tác giả L4 còn 9 lỗi do tác giả trên 88 hộp: E6 hộp ma 3, E8 che khuất 3, E7 lệch tâm 2, E1 ngược đầu 1 | Trước khi Save: mở camera cho từng hộp để xóa hộp không có vật, đặt cờ occluded, xác nhận đầu xe; kiểm tâm ở view Top | `tg_10hop` | 1,02 | 0,5 |
| TH | L5 chưa có K1 từ TA; tự soát r1_L5_T.csv (132 hộp) bằng checks.py còn 17 cờ (1,29 cờ/10 hộp): 4 R_SIZE xe tải rộng 3,05–3,38 m (> 2,99 m), 2 R_DAY đáy lệch 0,32–0,36 m, 9 R_LECH_TAM (8 E3, 1 E7), 2 R_LECH_HUONG | Trước khi Save vòng 2: thu bề rộng Truck ≤ 2,99 m ở view Top/Front (R-N26-06), kéo cả hộp sát mặt đường ≤ 0,15 m ở Side (R-N26-04), chạy checks.py xử lý hết cờ thật trước khi chuyền (nếu TA chốt K1 L5 trước vòng 2 sẽ bổ sung tg_10hop) | `co_script_10hop` | 1,29 | 0,5 |

## Lỗi lặp lại (mới tính trên L4) → đề xuất đổi quy tắc đã gửi

| Mã lỗi | Số lần (vòng 1) | Quy tắc liên quan | Mã đề xuất đổi quy tắc |
| --- | ---: | --- | --- |
| E8 | 14 | R-N26-01 |  |
| E5 | 11 | R-N26-02 | ĐX-02 (cho_duyet), ĐX-03 (cho_duyet) |
| E6 | 6 | R-N26-02 | ĐX-02 (cho_duyet), ĐX-03 (cho_duyet) |
| E2 | 5 | R-N26-04 | ĐX-01 (cho_duyet) |
| E7 | 5 | R-N26-06 | ĐX-04 (cho_duyet) |
| E1 | 5 | R-N26-03 |  |
| E3 | 1 | R-N26-06 | ĐX-04 (cho_duyet) |

Số lần = số dòng nhật ký vòng 1 mang mã đó (cả lượt 2 và lượt 3).

## Lưu ý

Báo cáo này là phản hồi nghề nghiệp, không dùng để xếp hạng người gán hoặc người kiểm.
