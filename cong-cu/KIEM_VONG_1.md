# Lượt kiểm còn lại của vòng 1

Người kiểm làm trên **máy của tác giả**. Xong thì Save, xuất snapshot ngay, rồi mới chuyền máy.

## Làm được ngay

| Người kiểm | Lượt | Máy của | Task | Đầu vào | Xuất ra |
| --- | --- | --- | --- | --- | --- |
| DG | K1 L1 | TA | 28 | `r1_L1_T` | `r1_L1_K1` |
| DU | K1 L2 | DG | 24 | `r1_L2_T` | `r1_L2_K1` |
| VU | K1 L3 | DU | 6 | `r1_L3_T` | `r1_L3_K1` |
| TA | K2 L4 | VU | 80 | `r1_L4_K1` | `r1_L4_K2` |
| TA | K1 L5 | TH | (hỏi TH) | `r1_L5_T` | `r1_L5_K1` |

## Chờ K1 xong

| Người kiểm | Lượt | Máy của | Task | Xuất ra |
| --- | --- | --- | --- | --- |
| DU | K2 L1 | TA | 28 | `r1_L1_K2` |
| VU | K2 L2 | DG | 24 | `r1_L2_K2` |
| TH | K2 L3 | DU | 6 | `r1_L3_K2` |
| DG | K2 L5 | TH | (hỏi TH) | `r1_L5_K2` |

## Cách kiểm
- Từng hộp: xem Top, Side, Front và ảnh camera, đối chiếu `ket-qua/guideline_v0.md`. Tìm cả vật chưa có hộp.
- Kiểm bằng mắt. Vòng 1 là mốc để chấm script, nên không dùng cờ của script để tìm lỗi.
- K2 phải soi lại ít nhất 3 hộp, kể cả hộp K1 đã sửa.
- Muốn có ảnh định vị hộp: `python cong-cu/ve_anh_kiem.py ket-qua/snapshots/<đầu vào>.csv --data-vf Data-VF --day14 <repo Day 14> --out local/anh_<phần>`

## Ghi nhật ký
Mỗi lỗi một dòng trong `ket-qua/audit_log_r1.csv`:
- `luot`: 2 nếu là K1, 3 nếu là K2
- `ma_loi`: E1–E8; `muc`: `nang` / `chinh` / `nhe`; `da_sua`: `co` / `khong`
- `nguon_loi`: `T` (tác giả), `PL` (pre-label chưa ai sửa), `K1` (K1 làm hỏng, chỉ ghi ở lượt 3)
- `ghi_chu`: Rule ID và bằng chứng đo được
- `box_id` chỉ để trống khi lỗi là E5

## Xuất và push
Ở gốc repo trên máy tác giả:
```
python scripts/export_snapshot.py --host http://localhost:8080 --user <tên CVAT> --task <ID> --out ket-qua/snapshots/<xuất ra>.csv
```
