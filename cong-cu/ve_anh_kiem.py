"""Vẽ ảnh 7 camera + BEV cho từng frame, dùng để kiểm tay các mục trong kiem_tay.csv.

Chạy từ gốc repo Day 24 (dùng công cụ vẽ của repo Day 14, cùng môi trường Python):
    python cong-cu/ve_anh_kiem.py local/sua_L4/de_xuat.csv --out local/anh_L4 --data-vf Data-VF \
        --kiem-tay local/sua_L4/kiem_tay.csv

Mỗi frame ra một ảnh <frame>.jpg. Hộp có trong kiem_tay.csv được đánh số theo ID CVAT để tìm nhanh.
ẢNH CHỨA ẢNH CAMERA: chỉ để xem trên máy, không commit, không chèn vào present.pdf (local/ đã nằm trong .gitignore).
"""

import argparse
import csv
import sys
from pathlib import Path

DAY14 = Path("V:/VinUni/K5-Day14")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("snapshot", type=Path)
    ap.add_argument("--data-vf", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--kiem-tay", type=Path, help="chỉ vẽ các frame có mục kiểm tay")
    ap.add_argument("--day14", type=Path, default=DAY14)
    args = ap.parse_args()
    sys.path.insert(0, str(args.day14))
    from scripts import vf_d14, vf_qa

    boxes = {}
    for r in csv.DictReader(args.snapshot.open(encoding="utf-8-sig")):
        boxes.setdefault(r["frame"], []).append(dict(
            label=r["class"], x=float(r["x"]), y=float(r["y"]), z=float(r["z"]), length=float(r["l"]),
            width=float(r["w"]), height=float(r["h"]), yaw=float(r["yaw"]),
            # ID CVAT là số (lấy 3 chữ số cuối); pre-label chưa nạp có ID dạng p<n> (lấy n)
            idx=int("".join(ch for ch in r["id"] if ch.isdigit()) or 0) % 1000))
    frames = sorted(boxes)
    if args.kiem_tay:
        wanted = {r["frame"] for r in csv.DictReader(args.kiem_tay.open(encoding="utf-8-sig"))}
        frames = [f for f in frames if f in wanted]
    rows = vf_d14.frame_rows(args.data_vf, frames)
    calibs = {}
    args.out.mkdir(parents=True, exist_ok=True)
    for row in rows:
        if row["seq"] not in calibs:
            calibs[row["seq"]] = vf_qa.load_calib(args.data_vf / f"sequence_{row['seq']:02d}")
        sheet, _ = vf_qa.render_frame(row, boxes[row["name"]], calibs[row["seq"]])
        sheet.save(args.out / f"{row['name']}.jpg", quality=88)
        print(f"{row['name']}: {len(boxes[row['name']])} hộp → {args.out / (row['name'] + '.jpg')}")
    print("Số trên hộp = 3 chữ số cuối của ID CVAT (ví dụ 10237 → 237).")


if __name__ == "__main__":
    main()
