# Bàn giao phần TA - Day 24 / N26

## Phần đã chuẩn bị

- `session.md`: N26, seed D20-AI20K và vai; đã chốt 30 frame theo seed với sự đồng ý của coach; SHA256 trong session.md.
- `TEAM.md`: giữ bí danh và phân công của nhóm.
- `checks_ta.py`: 3 luật starter + `rule_center_offset` cho E7. DG lấy hàm này ghép vào `checks.py` chung; đây chưa phải bộ ≥6 luật cuối cùng.
- `scripts/prepare_ta_session.py`: kiểm 30 frame hợp lệ, tồn tại trong dữ liệu, gọi công cụ gốc để tạo hai lịch và ghi SHA256 theo chuẩn LF của `session.py`.
- `tests/test_ta_e7.py`: ca tự tạo kiểm biên 0,3 m, hướng hộp, tâm tịnh tiến, đám điểm rỗng và điểm ngoài hộp. Không đưa kết quả này vào precision/recall thực hành.

## Quy ước E7 cần DG và nhóm xác nhận

Tâm cụm điểm là trung bình XY của các điểm hữu hạn nằm trong cuboid xoay; đo khoảng cách Euclid trên mặt phẳng đất. Ngưỡng >0,30 m, sai số tính toán 1e-9 m; không lấy độ lệch Z để tránh nhầm phân bố điểm theo chiều cao với lệch tâm ngang. Không có điểm thì không kết luận E7; R_PTS đã gắn cờ ít điểm. Điểm che khuất, mặt xe nhìn thấy và điểm nền có thể làm tâm điểm lệch dù hộp đúng: phải soi camera/BEV trước khi sửa. Nếu coach yêu cầu khoảng cách 3D hoặc cách tách cụm khác, thống nhất lại trước khi dùng số đo.

## Danh sách đã chốt với sự đồng ý của coach

Chạy từ gốc repo bằng Python có NumPy:

```powershell
python scripts/prepare_ta_session.py local/frames.txt --data-vf "DUONG_DAN_DATA_VF"
python -m unittest discover -s tests -p test_ta_e7.py -v
```

`local/frames.txt` có đúng 30 mã, theo thứ tự coach cấp. L1 là 6 mã đầu. Công cụ không suy ra danh sách từ seed.

TA làm T ở L1 cả hai vòng; vòng 1 K1 ở L5 và K2 ở L4; vòng 2 K1 ở L4 và K2 ở L5. Tạo task và pre-label bằng công cụ Day 14 sau khi có danh sách và CVAT chạy được. Sau mỗi lượt lưu rồi xuất đúng tên `r1_L<n>_T/K1/K2.csv` hoặc `r2_L<n>_T/K1/K2.csv`; giữ `r0_L<n>.csv`. Kiểm sau lưu, không sao chép một snapshot làm bằng chứng cho nhiều lượt.

## Nội dung TA cần đưa vào slide nhóm

Slide 1: bảng accept/edit/delete/missed thực đo từ r0 và kết quả K2, ghi rõ vòng và số hộp; chi phí = 0,3 × delete + 1 × missed + 0,5 × edit. Chưa có snapshot nên các giá trị hiện chưa xác định, không ghi 0 thay cho dữ liệu thiếu.

Slide 2: sơ đồ T → K1 → K2, bảng lịch hai vòng theo TEAM.md, mỗi phần 6 frame; vòng 2 đổi chỗ hai người kiểm. Chỉ dùng bảng/biểu đồ/sơ đồ trong PDF nhóm. Chờ DU/DG/TH cung cấp slide 3-5 có số thật rồi mới ghép `present.pdf`.

## Kiểm hồ sơ

Chạy `python -m labkit --checkpoint round-1`, `qc`, rồi `submit`. Kết quả hiện chưa thể đạt vì thiếu snapshot, audit và hồ sơ của các thành viên khác. Các file thiếu phải được bổ sung từ thực hành, không tạo dữ liệu giả để vượt kiểm tra.

Fork/collaborator, commit/push và nộp LMS cần thực hiện sau khi hồ sơ được kiểm. Yêu cầu làm lab này chưa phải lệnh mời người khác hay đăng bài lên LMS.
