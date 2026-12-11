# Công cụ của nhóm N26

Chạy mọi lệnh từ gốc repo. Không phải hồ sơ nộp; hồ sơ nằm trong `ket-qua/`.

| Tệp | Dùng để |
| --- | --- |
| `chay_cvat.ps1` | Tạo task CVAT, nạp pre-label, xuất snapshot |
| `sua_theo_gl.py` | Đề xuất sửa nhãn lượt tác giả theo guideline |
| `ap_dung_cvat.py` | Áp đề xuất vào task CVAT |
| `ve_anh_kiem.py` | Vẽ hộp lên camera + BEV để kiểm tay (ảnh để trong `local/`, không commit) |
| `gom_audit.py` | Gom và soát nhật ký audit |
| `member_report.py` | Dựng `member_report_v0.md`, `member_report_v1.md` |
| `de-xuat-luat/` | Đề xuất sửa luật R_TRUNG, R_NGUOC_DAU, R_MA_DAT, kèm kiểm thử, gửi Script lead |

Gom nhật ký vòng 1 (`ket-qua/audit_log_r1.csv` là tệp dùng chung nên phải đưa vào đầu vào):

```powershell
Copy-Item ket-qua\audit_log_r1.csv local\audit_r1_00_chung.csv
python cong-cu/gom_audit.py local/audit_r1_*.csv --round 1 --schedule ket-qua/schedule.csv --out ket-qua/audit_log_r1.csv
python cong-cu/member_report.py --audit ket-qua/audit_log_r1.csv --schedule ket-qua/schedule.csv --snapshots ket-qua/snapshots --out ket-qua/member_report_v0.md
```

Chốt mục tiêu của từng người trong `ket-qua/muc_tieu.csv` và commit **trước** vòng 2.
