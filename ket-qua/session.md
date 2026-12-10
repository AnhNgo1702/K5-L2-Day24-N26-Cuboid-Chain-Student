# Phiên Day 24 - N26

- Lớp: K5-L2; nhóm: N26; điều phối: TA.
- SEED do người học cung cấp: `D20-AI20K`.
- Bí danh theo thứ tự chia lượt: TA, DG, DU, VU, TH.
- Nguồn dữ liệu: Data-VF.zip do người học cung cấp; dữ liệu để ngoài hồ sơ nộp.
- Danh sách 30 frame theo thứ tự đã thống nhất: `s01f03 s01f04 s01f18 s01f30 s01f54 s01f58 s02f04 s02f05 s02f26 s02f36 s02f40 s02f44 s03f08 s03f15 s03f22 s03f26 s03f35 s03f45 s04f02 s04f25 s04f26 s04f31 s04f32 s04f36 s05f09 s05f11 s05f14 s05f32 s05f44 s05f46`.
- SHA256 danh sách frame: `e6e24c6785900f1cc27cbfc2dac9f45b26886b112bee115572ff209a6572d924`.
- Lịch hai vòng: đã tạo từ danh sách cung cấp; dùng `scripts/prepare_ta_session.py` để tạo từ danh sách thật.
- Snapshot, audit, số liệu sửa nhãn và gold: chưa cung cấp; chưa có kết quả thực hành để báo cáo.

## Vai của TA

| Vòng | Tác giả | K1 | K2 |
| --- | --- | --- | --- |
| 1 | L1 | L5 | L4 |
| 2 | L1 | L4 | L5 |

Giữ nguyên 6 frame của mỗi phần giữa hai vòng. Xuất snapshot sau khi lưu và trước khi chuyền máy; giữ r0 và mọi phiên bản. TA kiểm đủ tên snapshot, chạy labkit ở ba mốc và tổng hợp slide 1-2.

Theo xác nhận của TA ngày 10/12/2026, coach đồng ý nhóm tự chọn 30 frame từ Data-VF theo seed D20-AI20K. Chọn 6 frame mỗi sequence bằng scripts/select_seed_frames.py: xếp hạng SHA256 của UTF-8(seed + | + mã frame), lấy 6 giá trị nhỏ nhất; sắp tăng mã frame trong từng phần. L1 đến L5 lần lượt dùng sequence_01 đến sequence_05. Đây là quy tắc nhóm chọn được cho phép, không phải thuật toán coach đã phát. Không mặc định danh sách bao gồm frame khó, Truck/Bus hoặc dải 30-50 m; các điều kiện QC cần kiểm thực tế.
