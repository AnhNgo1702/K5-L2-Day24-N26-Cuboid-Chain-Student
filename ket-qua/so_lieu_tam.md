# Số liệu tạm · Nhóm N26

Tính từ dữ liệu đã có khi vòng 1 **chưa xong**. Tính lại sau khi đủ K1, K2.

## 1 · Pre-label so với lượt tác giả (r0 → r1_T), cho slide 1

| Phần | Pre-label | Sau lượt T | Giữ | Sửa | Xóa | Thêm | Tiết kiệm công |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L1 | 89 | 88 | 67 | 9 | 13 | 12 | 77% |
| L2 | 68 | 49 | 46 | 1 | 21 | 2 | 82% |
| L3 | 81 | 59 | 52 | 6 | 23 | 1 | 82% |
| L4 | 89 | 88 | 75 | 13 | 1 | 0 | 92% |
| L5 | 164 | 132 | 53 | 34 | 77 | 45 | 36% |
| **Tổng** | 491 | 416 | 293 | 63 | 135 | 60 | 68% |

Tính bằng `scripts/prelabel.py cost`; chi phí sửa = 0,3 × xóa + 1 × thêm + 0,5 × sửa, so với vẽ từ đầu.

## 2 · Script so với audit, mới có L4 lượt K1

Recall 9/36 = 25%. Precision tối thiểu 9/21 = 43%. 11 lỗi thiếu hộp (E5) nằm ngoài phép đo.

| Mã lỗi | Lỗi trong audit | Số cờ | Cờ khớp | Recall |
| --- | ---: | ---: | ---: | ---: |
| E1 ngược đầu | 5 | 0 | 0 | 0% |
| E2 đáy | 5 | 5 | 5 | 100% |
| E3 kích thước | 1 | 4 | 1 | 100% |
| E6 hộp ma | 6 | 0 | 0 | 0% |
| E7 lệch tâm | 5 | 12 | 3 | 60% |
| E8 che khuất | 14 | 0 | 0 | không có cờ nào cho mã này |

Precision ở đây bị kéo thấp vì bản K1 cũng được chạy script nhưng chưa có audit lượt K2 để đối chiếu.
