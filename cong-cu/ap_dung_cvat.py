"""Áp đề xuất của sua_theo_gl.py vào task CVAT (cập nhật hộp theo ID, xóa hộp bị bỏ).

Chạy từ gốc repo Day 24 (mật khẩu lấy từ biến CVAT_PASSWORD hoặc được hỏi khi chạy):
    python cong-cu/ap_dung_cvat.py --task 80 --user <tên CVAT> --goc ket-qua/snapshots/r0_L4.csv --de-xuat local/sua_L4/de_xuat.csv --thu
    python cong-cu/ap_dung_cvat.py --task 80 --user <tên CVAT> --goc ket-qua/snapshots/r0_L4.csv --de-xuat local/sua_L4/de_xuat.csv

--thu: chỉ in sẽ đổi gì, không ghi vào CVAT.
An toàn: hộp nào trong CVAT đã khác bản gốc (--goc) — tức đã sửa tay — thì BỎ QUA, không ghi đè.
Chỉ đụng tới hộp có ID trong bản gốc; hộp thêm mới trong CVAT giữ nguyên.
Sau khi áp: mở task, xem lại, làm các mục trong kiem_tay.csv, bấm Save rồi xuất r1_<lat>_T.
"""

import argparse
import csv
import getpass
import math
import os
from pathlib import Path

KEYS = ("x", "y", "z", "l", "w", "h", "yaw")


def read(path):
    return {r["id"]: r for r in csv.DictReader(Path(path).open(encoding="utf-8-sig"))}


def same(points, row, tol=1e-3):
    x, y, z, _, _, yaw, l, w, h = points[:9]
    cur = dict(x=x, y=y, z=z, l=l, w=w, h=h)
    if any(abs(cur[k] - float(row[k])) > tol for k in cur):
        return False
    d = (yaw - float(row["yaw"]) + math.pi) % math.tau - math.pi
    return abs(d) < 1e-3


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="http://localhost:8080")
    ap.add_argument("--user", required=True)
    ap.add_argument("--task", type=int, required=True)
    ap.add_argument("--goc", type=Path, required=True, help="snapshot đã xuất trước khi sửa (r0_L<n>.csv)")
    ap.add_argument("--de-xuat", type=Path, required=True, help="de_xuat.csv của sua_theo_gl.py")
    ap.add_argument("--thu", action="store_true", help="chỉ in, không ghi")
    args = ap.parse_args()

    from cvat_sdk import make_client, models
    from cvat_sdk.core.proxies.annotations import AnnotationUpdateAction

    goc, moi = read(args.goc), read(args.de_xuat)
    secret = os.environ.get("CVAT_PASSWORD") or getpass.getpass(f"Mật khẩu CVAT cho {args.user}: ")
    with make_client(args.host, credentials=(args.user, secret)) as client:
        task = client.tasks.retrieve(args.task)
        shapes = {str(s.id): s for s in task.get_annotations().shapes if s.type.value == "cuboid"}
        update, delete, skipped, missing = [], [], [], []
        for ident, old in goc.items():
            shape = shapes.get(ident)
            if shape is None:
                missing.append(ident)
                continue
            if not same(shape.points, old):
                skipped.append(ident)
                continue
            new = moi.get(ident)
            if new is None:
                delete.append(ident)
                continue
            if same(shape.points, new):
                continue
            points = list(shape.points)
            points[0], points[1], points[2] = (float(new[k]) for k in ("x", "y", "z"))
            points[5] = float(new["yaw"])
            points[6], points[7], points[8] = (float(new[k]) for k in ("l", "w", "h"))
            update.append((ident, points))

        print(f"Task {args.task}: {len(shapes)} cuboid. Sẽ cập nhật {len(update)}, xóa {len(delete)}.")
        if delete:
            print("  Xóa:", ", ".join(delete))
        if skipped:
            print(f"  Bỏ qua {len(skipped)} hộp đã sửa tay trong CVAT (khác bản gốc):", ", ".join(skipped))
        if missing:
            print(f"  {len(missing)} ID của bản gốc không còn trong task (đã xóa tay):", ", ".join(missing))
        if args.thu:
            print("--thu: chưa ghi gì vào CVAT.")
            return
        if update:
            reqs = []
            for ident, points in update:
                data = shapes[ident].to_dict()
                data["points"] = points
                reqs.append(models.LabeledShapeRequest(**{k: v for k, v in data.items()
                                                          if k in models.LabeledShapeRequest.attribute_map}))
            task.update_annotations(models.PatchedLabeledDataRequest(shapes=reqs),
                                    action=AnnotationUpdateAction.UPDATE)
        if delete:
            task.remove_annotations(ids=[int(i) for i in delete])
        after = {str(s.id): s for s in task.get_annotations().shapes if s.type.value == "cuboid"}
        ok = sum(1 for ident, _ in update if ident in after and same(after[ident].points, moi[ident]))
        print(f"Đã ghi: {ok}/{len(update)} hộp cập nhật khớp đề xuất, còn {len(after)} cuboid trong task.")
        print("Mở task trong CVAT để xem lại (F5 nếu đang mở), làm kiem_tay.csv, Save, rồi xuất r1_<lat>_T.")


if __name__ == "__main__":
    main()
