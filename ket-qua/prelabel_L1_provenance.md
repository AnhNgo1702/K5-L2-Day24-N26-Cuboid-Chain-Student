# Pre-label L1 - PointPillars

- Task: DAY24-N26-L1-TA, ID 28; job 28.
- Nguồn công cụ: https://github.com/VinUni-AI20k/K5-L23-Day14-PointPillars-Prelabel (bản main tải ngày 10/12/2026).
- Mô hình: zhulf0804/PointPillars, upstream commit `620e6b0d07e4cb37b7b0114f26b934e8be92a0ba`, weights KITTI `epoch_160.pth`.
- SHA256 weights: `482dfcf63b932cc5ccf012b4bbdad52aa51aa33becf87d0a39d61c39b377b5b1`.
- Môi trường: Python 3.13.7, PyTorch 2.15.0+cpu; bản CPU của lab, không biên dịch CUDA. Self-test: voxelization, rotated IoU và nạp model đều đạt.
- Cấu hình hiện dùng: `d14_2A202604053/best_config.json` từ repo Day14 của TA; passes=4, score_thr=0.5, range_m=50, min_points=0. Bản đầy đủ ở local/prelabel_config_L1.json, bản sao nguồn ở local/day14_best_config.json. Đây là cấu hình tune Day14, chưa phải kết quả tune trên L1 Day24.
- Theo yêu cầu TA (chưa sửa tay), chạy lại và thay 204 dự đoán mặc định bằng 89 cuboid dạng Shape, source=auto. Đã xác minh 204 hộp cũ khớp r0 trước khi thay; đọc lại toàn bộ tọa độ và xuất `snapshots/r0_L1.csv` mới với ID thật của CVAT.
- Bản r0, dự đoán, cấu hình và annotation CVAT cũ nằm ở `local/backups/before_day14_best/`. Không trộn ID của r0 cũ với audit của bản mới.

| Frame | Hộp dự đoán |
| --- | ---: |
| s01f03 | 17 |
| s01f04 | 13 |
| s01f18 | 15 |
| s01f30 | 11 |
| s01f54 | 17 |
| s01f58 | 16 |

Các số trên là số dự đoán, không phải số vật thật hay số đo chất lượng. Giảm số hộp không chứng minh giảm lỗi trên L1; cần kiểm thừa/thiếu/sai lớp, tâm, hướng, đáy và kích thước bằng LiDAR và camera. Không dùng r0 như kết quả tác giả đã sửa.

Giữ nguyên r0. Sau khi TA sửa và lưu trên CVAT, xuất r1_L1_T.csv; sau đó DG kiểm K1 và DU kiểm K2, ghi audit và xuất snapshot sau mỗi lượt. Khi nhóm chọn cấu hình khác, cần thống nhất trước khi thay pre-label đã sửa.
