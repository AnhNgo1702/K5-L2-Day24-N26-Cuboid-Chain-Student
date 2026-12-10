# TEAM · Day 24

- Mã nhóm: N26
- Lớp: K5-L2

Dùng bí danh hoặc mã vai. Điền lịch theo từng vòng. T là tác giả, K1 và K2 là hai người kiểm khác nhau.

Bí danh trong hồ sơ: TA, DG, DU, VU, TH. Mỗi phần việc gồm 6 frame, tổng cộng 30 frame. Task CVAT nằm trên máy tác giả; K1 rồi K2 sang máy tác giả để kiểm và xuất snapshot ngay sau khi lưu, trước khi chuyền máy.

| Phần việc | T | K1 vòng 1 | K2 vòng 1 | K1 vòng 2 | K2 vòng 2 |
| --- | --- | --- | --- | --- | --- |
| L1 | TA | DG | DU | DU | DG |
| L2 | DG | DU | VU | VU | DU |
| L3 | DU | VU | TH | TH | VU |
| L4 | VU | TH | TA | TA | TH |
| L5 | TH | TA | DG | DG | TA |

| Trách nhiệm | Thành viên |
| --- | --- |
| Guideline và mã lỗi | VU: guideline v0/v1, mã lỗi E1–E8, ít nhất 3 đề xuất đổi quy tắc và changelog các đề xuất đã duyệt. |
| Gom audit và snapshot | DU: gom audit hai vòng, chạy báo cáo audit và viết báo cáo thành viên v0/v1. TA: kiểm tên và đủ snapshot sau mỗi lượt, tạo lịch hai vòng và chạy labkit ở các mốc. |
| Sprint script | DG chủ trì: chốt best_config.json, ghép checks.py, đánh giá hai vòng, viết script_report.md và vận hành cổng QC vòng 2. Mỗi người viết thêm một luật theo bảng dưới. |
| Nghiệm thu QC 5 | TH: lấy mẫu ít nhất 60 hộp, ít nhất 10 hộp mỗi phần việc, ít nhất 6 hộp ở frame khó, ít nhất 1 Truck/Bus, có dải 30–50 m và ghi seed; quét ít nhất 1 frame mỗi phần để tìm E5; viết decision.md và gold_report.md. |
| Điều phối và tổng hợp bài nộp | TA: quản lý fork và collaborator, viết session.md, canh giờ, ghép present.pdf, soát thay đổi trước commit cuối. |

## Phân công viết luật

Ba luật có sẵn: R_DAY, R_SIZE, R_PTS. Mỗi người bổ sung một hàm rule_*, DG ghép thành tổng 8 luật (yêu cầu ít nhất 6).

| Thành viên | Mã lỗi | Luật phụ trách |
| --- | --- | --- |
| TA | E7 | Lệch tâm: tâm cụm điểm lệch tâm hộp hơn 0,3 m. |
| DG | E1 + E3 | Lệch hướng so với trục chính cụm điểm (PCA, hơn 30°); nới ngưỡng cho Bus (rộng 2,90 m). |
| DU | E6 | Hộp trùng: hai hộp cùng frame có BEV-IoU lớn hơn 0,3. |
| VU | E1 | Ngược đầu: hộp quay khoảng 180° so với các hộp cùng nhóm, dùng ctx.neighbors. |
| TH | E6 | Hộp ma: ít điểm và điểm dồn sát mặt đất. |

## Phân công trình bày

| Slide | Nội dung | Phụ trách |
| --- | --- | --- |
| 1 | accept/edit/delete/missed | TA |
| 2 | Sơ đồ chuyền | TA |
| 3 | Điểm yếu và kết quả cải thiện | DU; VU góp số liệu |
| 4 | Script | DG |
| 5 | Quyết định và bài học từ gold | TH |

## Tự đánh giá sau thực hành

Mỗi người ghi một việc đã làm và một thay đổi sẽ thử ở vòng 2. Đưa phần tự đánh giá và số liệu vào báo cáo riêng của nhóm.

Chưa ghi nhận kết quả thực hành; từng thành viên bổ sung vào member_report_v0.md và member_report_v1.md trong ket-qua/ sau khi có bằng chứng và số liệu.
