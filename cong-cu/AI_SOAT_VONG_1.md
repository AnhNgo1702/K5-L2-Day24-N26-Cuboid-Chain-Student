# Chỗ nghi lỗi do AI soát ảnh · Vòng 1 · Nhóm N26

> **Đây không phải lượt kiểm K1 hay K2.** Một trợ lý AI xem ảnh camera và ảnh nhìn từ trên (BEV) đã thu nhỏ, **không** xem đám mây điểm hay 4 view trong CVAT. Sẽ có chỗ sai và chỗ sót. Chỉ ghi vào `audit_log_r1.csv` những lỗi mà người kiểm đã tự thấy và xác nhận trong CVAT. Vẫn phải kiểm hết các hộp khác.

"Chắc" là mức tự đánh giá khi nhìn ảnh: cao, vừa, thấp. ID trên ảnh trong gói kiểm chỉ là 3 chữ số cuối.

## L1 · người kiểm: DG (đầu vào `r1_L1_T`)

| Frame | Chỗ cần kiểm | Nghi | Chắc |
| --- | --- | --- | --- |
| s01f03 | 18382 và 18383: hai hộp Pedestrian gần như trùng một chỗ | E6 | cao |
| s01f18 | Xe buýt trắng xanh phía trước bên trái (cam01, cam03) không có hộp | E5 | cao |
| s01f58 | 18368 (Pedestrian) nằm trên khung giá màu xanh, không giống người | E6 | cao |
| s01f04 | Xe buýt phía sau bên phải (cam08, cam09) không có hộp, trong khi s01f03 có (18379). Kiểm có trong 50 m không | E5 | vừa |
| s01f30 | 18337, 18338, 18340 (Cyclist, khoảng 31 m bên trái) nằm sau dải cây, ảnh không thấy ai | E6 | vừa |
| s01f54 | Người đứng cạnh xe đạp trên vỉa hè bên phải (cam07) không có hộp | E5 | vừa |

## L2 · người kiểm: DU (đầu vào `r1_L2_T`)

| Frame | Chỗ cần kiểm | Nghi | Chắc |
| --- | --- | --- | --- |
| s02f04 | 2067 ghi Truck nhưng là xe buýt (cam05, cam09); hộp cao 4,1 m | E4, E3 | cao |
| s02f05 | 2068 (Truck) bao quanh cột đèn và dải phân cách, không thấy xe bên trong | E6 hoặc E7 | cao |
| s02f05 | Xe buýt phía sau (cam05, cam09) không có hộp đúng chỗ | E5 | cao |
| s02f36 | Người đi xe máy bên đường phía trước bên phải (cam03) không có hộp | E5 | cao |
| s02f40 | 2057 (Car) nằm trong bụi cây bên phải (cam07, cam08) | E6 | cao |
| s02f36 | 2045 (Car) nằm trên vỉa hè, không thấy xe | E6 | vừa |
| s02f26 | Người đẩy xe nôi ở nhà chờ bên phải (cam07) không có hộp | E5 | vừa |
| s02f40 | Người đi xe máy phía sau (cam09) không có hộp | E5 | vừa |
| s02f44 | Hai người đi bộ phía sau bên phải (cam08, cam09) không có hộp. Kiểm khoảng cách | E5 | vừa |

## L3 · người kiểm: VU (đầu vào `r1_L3_T`)

| Frame | Chỗ cần kiểm | Nghi | Chắc |
| --- | --- | --- | --- |
| s03f15 | Xe van xám xanh có quảng cáo đỏ, sát bên trái xe thu (cam05, cam06), không có hộp | E5 | cao |
| s03f15 | 257: xe tải nhỏ thùng hở nhưng ghi Car; hộp chưa bao hết thùng | E4, E3 | cao |
| s03f35 | Người đi xe máy trắng sát bên phải (cam07, cam08) không có hộp | E5 | cao |
| s03f35 | 296 và 298 nằm trên bãi cỏ, không thấy xe hay người | E6 | vừa |
| s03f35 | 299 (Pedestrian) nằm giữa bụi cây | E6 | vừa |
| s03f26 | 290 (Pedestrian) sát tường nhà chờ, có thể là cột | E6 | vừa |
| s03f26 | Xe buýt đỏ phía trước bên phải không có hộp. Kiểm có trong 50 m không | E5 | thấp |

## L4 · người kiểm: TA, lượt K2 (đầu vào `r1_L4_K1`)

| Frame | Chỗ cần kiểm | Nghi | Chắc |
| --- | --- | --- | --- |
| s04f36 | Người đi xe máy ở chiều ngược lại bên trái (cam06) không có hộp | E5 | cao |
| s04f02 | Người ở góc cây xăng bên phải (cam07) không có hộp | E5 | vừa |
| s04f32 | Xe van trắng chiều ngược lại phía trước (cam03) không có hộp. Kiểm khoảng cách | E5 | thấp |

## L5 · người kiểm: TA (đầu vào `r1_L5_T`)

| Frame | Chỗ cần kiểm | Nghi | Chắc |
| --- | --- | --- | --- |
| s05f44 | 457, 464 ghi Truck nhưng trên ảnh giống xe buýt (cam07, cam08) | E4 | vừa |
| s05f09, s05f11, s05f14 | 511, 513, 516: xe lớn phía sau ghi Truck dài 6,5 m, có thể là xe buýt và hộp bị ngắn | E4, E3 | vừa |
| s05f46 | 525 (Car) chồng lên 483 (Truck) | E6 | vừa |
| s05f32 | 544, 545 (Pedestrian) ở chỗ biển quảng cáo nhà chờ | E6 | vừa |
| s05f14 | Xe van trắng làn đối diện (cam01, cam03): hộp nhỏ hơn xe nhiều | E3 | vừa |
| s05f44, s05f46 | 518, 523: xe van xanh ghi Truck. Nếu có cửa kính hai bên thân sau thì là Car (R-N26-05) | E4 | thấp |
| s05f32 | Xe van xanh phía trước (cam03) không có hộp. Kiểm khoảng cách | E5 | thấp |
