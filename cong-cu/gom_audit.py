"""Gom nhật ký kiểm của từng người thành audit_log_r1.csv / audit_log_r2.csv và soát lỗi nhập.

Nhóm N26 · Day 24 · Audit lead (DU).

Mỗi người ghi nhật ký riêng (cùng cột với templates/audit_log_r<n>.csv), Audit lead chạy:

    python gom_audit.py local/audit_r1_*.csv --round 1 --schedule ket-qua/schedule.csv --out ket-qua/audit_log_r1.csv
    python gom_audit.py local/audit_r2_*.csv --round 2 --schedule ket-qua/schedule_r2.csv --out ket-qua/audit_log_r2.csv

Script soát theo mục 8.2 của hướng dẫn lab:
  - đủ cột của mẫu, đúng giá trị round / luot / muc / da_sua / nguon_loi / ma_loi
  - lat có trong lịch, frame thuộc đúng phần việc, tác giả và người kiểm khớp lịch
    (lượt 2 = K1, lượt 3 = K2), nguon_loi = K1 chỉ ở lượt 3
  - box_id trống chỉ cho E5 (thiếu vật)
  - tỷ lệ dòng đủ mã lỗi + mức + bằng chứng (rubric cần >= 90%)
  - phần việc có lượt 3 trống (K2 phải soi lại ít nhất 3 hộp)
Dòng lỗi vẫn được ghi ra (để không mất dữ liệu) nhưng được liệt kê để sửa. Dòng trùng hệt nhau bị bỏ.
"""

import argparse
import csv
from collections import Counter
from pathlib import Path
import re
import sys

COLUMNS_R1 = "round,lat,frame,box_id,class,tac_gia,nguoi_kiem,luot,ma_loi,muc,da_sua,nguon_loi,ghi_chu".split(",")
COLUMNS_R2 = COLUMNS_R1 + ["co_bi_script_co"]
CLASSES = {"Car", "Truck", "Bus", "Pedestrian", "Cyclist", ""}
CODES = {f"E{i}" for i in range(1, 11)}  # E1–E8 chung + tối đa E9, E10 của nhóm
LEVELS = {"nang", "chinh", "nhe"}
YES_NO = {"co", "khong"}
SCRIPT_FLAG = {"co": "co", "có": "co", "khong": "khong", "không": "khong"}


def read_csv(path, required):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:  # tệp rỗng hẳn: người này không ghi dòng nào
            print(f"  ! {path.name}: tệp rỗng, bỏ qua", file=sys.stderr)
            return []
        missing = [c for c in required if c not in reader.fieldnames]
        if missing:
            raise ValueError(f"{path}: thiếu cột {', '.join(missing)}")
        return [(reader.line_num, row) for row in reader]


def load_schedule(path):
    rows = [row for _, row in read_csv(path, ["lat", "frames", "T", "K1", "K2"])]
    return {row["lat"].strip(): {"frames": set(row["frames"].split()), "T": row["T"].strip(),
                                 "K1": row["K1"].strip(), "K2": row["K2"].strip()} for row in rows}


def check_row(row, round_number, schedule):
    problems = []
    lat = row["lat"]
    part = schedule.get(lat)
    if row["round"] != str(round_number):
        problems.append(f"round={row['round']!r}, cần {round_number}")
    if part is None:
        problems.append(f"lat {lat!r} không có trong lịch")
    elif row["frame"] not in part["frames"]:
        problems.append(f"frame {row['frame']!r} không thuộc {lat}")
    if not re.fullmatch(r"s\d{2}f\d{2}", row["frame"]):
        problems.append(f"frame {row['frame']!r} sai dạng sSSfII")
    if row["luot"] not in {"2", "3"}:
        problems.append(f"luot={row['luot']!r}, cần 2 hoặc 3")
    if part is not None:
        if row["tac_gia"] != part["T"]:
            problems.append(f"tac_gia={row['tac_gia']!r}, lịch ghi {part['T']}")
        expected = {"2": part["K1"], "3": part["K2"]}.get(row["luot"])
        if expected and row["nguoi_kiem"] != expected:
            problems.append(f"nguoi_kiem={row['nguoi_kiem']!r}, lịch lượt {row['luot']} là {expected}")
    if row["ma_loi"] not in CODES:
        problems.append(f"ma_loi={row['ma_loi']!r}")
    if row["muc"] not in LEVELS:
        problems.append(f"muc={row['muc']!r}, cần nang/chinh/nhe")
    if row["da_sua"] not in YES_NO:
        problems.append(f"da_sua={row['da_sua']!r}, cần co/khong")
    if row["nguon_loi"] not in {"T", "K1", "PL"}:
        problems.append(f"nguon_loi={row['nguon_loi']!r}, cần T/K1/PL")
    elif row["nguon_loi"] == "K1" and row["luot"] != "3":
        problems.append("nguon_loi=K1 chỉ ghi ở lượt 3 (K2 phát hiện lỗi K1 gây ra)")
    if not row["box_id"] and row["ma_loi"] != "E5":
        problems.append("box_id trống nhưng không phải E5")
    if row["class"] not in CLASSES:
        problems.append(f"class={row['class']!r}")
    if not row["ghi_chu"]:
        problems.append("ghi_chu trống (cần bằng chứng ngắn, ví dụ 'đáy cao 0,45 m ở view bên')")
    if round_number == 2 and row["co_bi_script_co"] not in SCRIPT_FLAG:
        problems.append(f"co_bi_script_co={row['co_bi_script_co']!r}, cần co/khong")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("inputs", nargs="+", type=Path, help="Nhật ký riêng của từng người")
    parser.add_argument("--round", type=int, choices=(1, 2), required=True)
    parser.add_argument("--schedule", type=Path, required=True, help="schedule.csv (vòng 1) hoặc schedule_r2.csv")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--ghi-de", action="store_true", help="ghi đè cả khi tệp đích có dòng sẽ bị mất")
    args = parser.parse_args()
    columns = COLUMNS_R1 if args.round == 1 else COLUMNS_R2
    # PowerShell không tự bung "local/audit_r1_*.csv" như bash, nên tự bung ở đây
    inputs = []
    for item in args.inputs:
        found = sorted(item.parent.glob(item.name)) if any(ch in item.name for ch in "*?[") else [item]
        if not found:
            parser.exit(2, f"Không có tệp nào khớp {item}\n")
        inputs.extend(p for p in found if p.resolve() != args.out.resolve())
    args.inputs = inputs
    try:
        schedule = load_schedule(args.schedule)
        merged, seen, problems, dup = [], set(), [], 0
        for path in args.inputs:
            for line, raw in read_csv(path, columns):
                row = {c: (raw.get(c) or "").strip() for c in columns}
                if not any(row.values()):
                    continue
                if args.round == 2:
                    row["co_bi_script_co"] = SCRIPT_FLAG.get(row["co_bi_script_co"].lower(), row["co_bi_script_co"])
                key = tuple(row[c] for c in columns)
                if key in seen:
                    dup += 1
                    continue
                seen.add(key)
                merged.append(row)
                problems.extend(f"{path.name}:{line}: {p}" for p in check_row(row, args.round, schedule))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")

    def sort_key(row):
        return (row["lat"], row["luot"], row["frame"], int(row["box_id"]) if row["box_id"].isdigit() else 10**9,
                row["ma_loi"])

    # Không làm mất dòng người khác đã ghi thẳng vào tệp đích (tệp audit dùng chung của nhóm)
    if args.out.exists() and not args.ghi_de:
        lost = 0
        for _, raw in read_csv(args.out, columns):
            row = {c: (raw.get(c) or "").strip() for c in columns}
            if args.round == 2:
                row["co_bi_script_co"] = SCRIPT_FLAG.get(row["co_bi_script_co"].lower(), row["co_bi_script_co"])
            if any(row.values()) and tuple(row[c] for c in columns) not in seen:
                lost += 1
        if lost:
            parser.exit(2, f"DỪNG, chưa ghi gì: {args.out} đang có {lost} dòng không có trong các tệp đầu vào.\n"
                           f"Chép nó thành local/audit_r{args.round}_00_chung.csv rồi gom lại. "
                           f"Chỉ dùng --ghi-de khi chắc chắn muốn bỏ các dòng đó.\n")

    merged.sort(key=sort_key)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(merged)

    complete = sum(1 for r in merged if r["ma_loi"] and r["muc"] and r["ghi_chu"])
    per_part = Counter((r["lat"], r["luot"]) for r in merged)
    print(f"Đã ghi {args.out}: {len(merged)} dòng từ {len(args.inputs)} tệp, bỏ {dup} dòng trùng.")
    if merged:
        print(f"Dòng đủ mã lỗi + mức + bằng chứng: {complete}/{len(merged)} = {complete / len(merged):.0%} "
              f"(rubric cần >= 90%).")
    for lat in sorted(schedule):
        n2, n3 = per_part[(lat, "2")], per_part[(lat, "3")]
        note = "  <- lượt 3 trống: K2 phải soi lại ít nhất 3 hộp và ghi lỗi tìm được" if n3 == 0 else ""
        print(f"  {lat}: lượt 2 = {n2} dòng, lượt 3 = {n3} dòng{note}")
    if problems:
        print(f"\nCần sửa {len(problems)} chỗ:", file=sys.stderr)
        for p in problems:
            print(f"  ✗ {p}", file=sys.stderr)
        return 1
    print("Không phát hiện lỗi nhập.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
