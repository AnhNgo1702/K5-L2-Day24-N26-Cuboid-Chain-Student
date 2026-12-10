"""Đề xuất sửa nhãn một phần việc theo guideline_v0 của nhóm N26 (lượt tác giả).

Chạy từ gốc repo Day 24:
    python cong-cu/sua_theo_gl.py ket-qua/snapshots/r0_L4.csv --data-vf Data-VF --out-dir local/sua_L4

Chỉ TỰ sửa những gì đo được chắc chắn từ LiDAR. Mọi thứ cần ảnh camera chỉ được liệt kê để người kiểm tay:
  R-N26-04 đáy   : ba cách ước lượng mặt đường (vành 4 m, vành 2,5 m, điểm thấp dưới thân xe) phải lệch nhau
                   <= 0,12 m; khi đó nếu |đáy − mặt đường| > 0,15 m thì kéo CẢ hộp (giữ h) cho đáy chạm đường.
                   Ba cách không thống nhất (xe trên vỉa hè, dốc, bị che) → chỉ ghi "kiểm tay".
  R-N26-06 tâm/kích thước: điểm của vật (cao hơn mặt đường 0,3 m) tràn ra ngoài mép hộp > 0,15 m → dời tâm
                   để bao điểm; chỉ nới kích thước khi dời không đủ, tối đa +20% và trong Bảng 4.3 ± 15%.
                   Không bao giờ thu nhỏ hộp (LiDAR chỉ thấy mặt gần của xe). Bỏ điểm thuộc hộp khác.
  E6 xe thu      : tâm hộp cách LiDAR < 2,5 m (chồng lên chính xe thu dữ liệu) → đề xuất xóa.
Liệt kê để kiểm tay: R-N26-02 hộp 5–9 điểm, R-N26-03 hướng (PCA lệch > 30° hoặc cần camera xác nhận đầu xe),
cụm điểm chưa có hộp trong 30 m (nghi E5 nặng).

Đầu ra trong --out-dir:
    de_xuat.csv     snapshot sau khi áp các sửa tự động (cùng cột với snapshot)
    thay_doi.csv    mỗi thay đổi một dòng: id, rule_id, ma_loi, trước → sau, số đo (dùng làm bằng chứng)
    kiem_tay.csv    các hộp / vị trí cần mở CVAT + camera để quyết định
"""

import argparse
import csv
import importlib.util
import math
from pathlib import Path

import numpy as np

FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")
# Bảng 4.3 Day 13 (khoảng rộng nhất của từng lớp), dùng ± 15% như guideline R-N26-06
TABLE = {"Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)), "Truck": ((2.0, 16.0), (1.5, 3.2), (0.8, 4.1)),
         "Bus": ((10.0, 18.5), (2.5, 3.0), (3.0, 3.5)), "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
         "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95))}
DAY_TOL = 0.15        # R-N26-04: mục tiêu |đáy − mặt đường| <= 0,15 m
GROUND_AGREE = 0.12   # ba cách ước lượng mặt đường phải lệch nhau <= 0,12 m mới tự sửa
OVERFLOW = 0.15       # điểm tràn ra ngoài mép > 0,15 m mới sửa tâm/kích thước
EGO_RADIUS = 2.5      # tâm hộp cách LiDAR < 2,5 m: hộp chồng lên chính xe thu dữ liệu
MARGIN = 0.6          # chỉ xét điểm trong vành 0,6 m quanh hộp
MAX_GROW = 0.20       # nới kích thước tối đa 20%
ABOVE = 0.3           # điểm vật: cao hơn mặt đường 0,3 m


def load_checks(path):
    spec = importlib.util.spec_from_file_location("checks", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def local_frame(points, box):
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    dx, dy = points[:, 0] - box["x"], points[:, 1] - box["y"]
    return c * dx + s * dy, -s * dx + c * dy


def ground_estimates(P, box):
    u, v = local_frame(P, box)
    l, w, top = box["l"] / 2, box["w"] / 2, box["z"] + box["h"] / 2
    est = []
    ring4 = P[(np.abs(u) <= l + 4) & (np.abs(v) <= w + 4) & ((np.abs(u) > l) | (np.abs(v) > w)), 2]
    if len(ring4) >= 12:
        est.append(float(np.percentile(ring4, 5)))
    ring2 = P[(np.abs(u) <= l + 2.5) & (np.abs(v) <= w + 2.5) & ((np.abs(u) > l + 0.3) | (np.abs(v) > w + 0.3))
              & (P[:, 2] <= top), 2]
    if len(ring2) >= 15:
        z = np.sort(ring2)
        est.append(float(np.median(z[:max(5, len(z) // 5)])))
    under = P[(np.abs(u) <= l + 0.3) & (np.abs(v) <= w + 0.3) & (P[:, 2] <= top), 2]
    if len(under) >= 10:
        est.append(float(np.percentile(under, 2)))
    return est


def others_mask(P, box, boxes):
    keep = np.ones(len(P), dtype=bool)
    for o in boxes:
        if o is box or math.hypot(o["x"] - box["x"], o["y"] - box["y"]) > box["l"] + o["l"] + 2:
            continue
        ou, ov = local_frame(P, o)
        keep &= ~((np.abs(ou) <= o["l"] / 2 + 0.1) & (np.abs(ov) <= o["w"] / 2 + 0.1))
    return keep


def fit_axis(lo, hi, half, cls_range, axis):
    """Trả (dời tâm, nửa kích thước mới, ghi chú) để [−half, half] sau khi dời bao được [lo, hi]."""
    over_hi, over_lo = hi - half, -half - lo
    if max(over_hi, over_lo) <= OVERFLOW:
        return 0.0, half, None
    need = hi - lo
    if need <= 2 * half:
        # đủ chỗ: dời tâm ít nhất để bao cả hai đầu
        shift = over_hi if over_hi > 0 else -over_lo
        return shift, half, f"dời {axis} {shift:+.2f} m (điểm tràn {max(over_hi, over_lo):.2f} m)"
    new = need / 2 + 0.05
    low, high = cls_range[0] * 0.85, cls_range[1] * 1.15
    if new * 2 > half * 2 * (1 + MAX_GROW) or not low <= new * 2 <= high:
        return None, None, f"cụm điểm dài {need:.2f} m theo {axis}, vượt giới hạn nới → kiểm tay"
    return (hi + lo) / 2, new, f"nới {axis} {half * 2:.2f} → {new * 2:.2f} m, dời {(hi + lo) / 2:+.2f} m"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("snapshot", type=Path)
    ap.add_argument("--data-vf", type=Path, required=True)
    ap.add_argument("--checks", type=Path, default=Path("ket-qua/checks.py"))
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    ck = load_checks(args.checks)

    rows = list(csv.DictReader(args.snapshot.open(encoding="utf-8-sig")))
    by_frame = {}
    for r in rows:
        b = {k: float(r[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")}
        b.update(frame=r["frame"], id=r["id"], cls=r["class"], occluded=r["occluded"], row=r)
        by_frame.setdefault(r["frame"], []).append(b)

    changes, manual, deleted = [], [], set()

    def log(b, rule, code, what, before, after, note):
        changes.append(dict(frame=b["frame"], id=b["id"], **{"class": b["cls"]}, rule_id=rule, ma_loi=code,
                            thay_doi=what, truoc=before, sau=after, so_do=note))

    def ask(frame, ident, cls, rule, reason, where=""):
        manual.append(dict(frame=frame, id=ident, **{"class": cls}, rule_id=rule, ly_do=reason, vi_tri=where))

    for frame, boxes in sorted(by_frame.items()):
        P = ck.load_points(args.data_vf, frame)
        P = P[np.isfinite(P[:, :3]).all(axis=1)]
        for b in boxes:
            dist = math.hypot(b["x"], b["y"])
            if dist < EGO_RADIUS:
                deleted.add(b["id"])
                log(b, "R-N26-02", "E6", "xóa", f"tâm ({b['x']:.1f}, {b['y']:.1f}) cách LiDAR {dist:.1f} m", "—",
                    f"tâm hộp cách LiDAR {dist:.1f} m (< {EGO_RADIUS} m): hộp chồng lên chính xe thu dữ liệu, không phải vật cần gán; xác nhận trên camera")
                continue

            # R-N26-04: đáy
            est = ground_estimates(P, b)
            bottom = b["z"] - b["h"] / 2
            ground = None
            if len(est) == 3 and max(est) - min(est) <= GROUND_AGREE:
                ground = float(np.median(est))
                if abs(bottom - ground) > DAY_TOL:
                    old = b["z"]
                    b["z"] = ground + b["h"] / 2
                    code = "E2" if abs(bottom - ground) > 0.3 else "—"
                    log(b, "R-N26-04", code, "kéo cả hộp theo z", f"z={old:.2f} (đáy {bottom:.2f})",
                        f"z={b['z']:.2f} (đáy {ground:.2f})",
                        f"đáy cách mặt đường {bottom - ground:+.2f} m; 3 ước lượng mặt đường "
                        + "/".join(f"{e:.2f}" for e in est))
            elif abs(bottom - (est[0] if est else bottom)) > DAY_TOL:
                ask(frame, b["id"], b["cls"], "R-N26-04", "ước lượng mặt đường không thống nhất: "
                    + "/".join(f"{e:.2f}" for e in est) + f" vs đáy {bottom:.2f}; kiểm ở view Side")
            if ground is None:
                ground = est[0] if est else bottom

            # R-N26-06: tâm / kích thước
            u, v = local_frame(P, b)
            z = P[:, 2]
            near = ((np.abs(u) <= b["l"] / 2 + MARGIN) & (np.abs(v) <= b["w"] / 2 + MARGIN)
                    & (z > ground + ABOVE) & (z <= ground + b["h"] + 0.3))
            near &= others_mask(P, b, boxes)
            pts_u, pts_v = u[near], v[near]
            n_in = int(np.count_nonzero(near & (np.abs(u) <= b["l"] / 2) & (np.abs(v) <= b["w"] / 2)))
            if len(pts_u) >= 30:
                lo_u, hi_u = np.percentile(pts_u, [2, 98])
                lo_v, hi_v = np.percentile(pts_v, [2, 98])
                rng = TABLE[b["cls"]]
                du, hl, note_u = fit_axis(lo_u, hi_u, b["l"] / 2, rng[0], "dài")
                dv, hw, note_v = fit_axis(lo_v, hi_v, b["w"] / 2, rng[1], "rộng")
                if du is None or dv is None:
                    ask(frame, b["id"], b["cls"], "R-N26-06", note_u if du is None else note_v)
                elif note_u or note_v:
                    c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
                    before = f"({b['x']:.2f}, {b['y']:.2f}) {b['l']:.2f}×{b['w']:.2f}"
                    grown = max(hl * 2 / b["l"], hw * 2 / b["w"]) - 1
                    code = "E7" if max(abs(du), abs(dv)) > 0.3 else ("E3" if grown > 0.15 else "—")
                    b["x"] += c * du - s * dv
                    b["y"] += s * du + c * dv
                    b["l"], b["w"] = hl * 2, hw * 2
                    log(b, "R-N26-06", code, "; ".join(x for x in (note_u, note_v) if x), before,
                        f"({b['x']:.2f}, {b['y']:.2f}) {b['l']:.2f}×{b['w']:.2f}",
                        f"{len(pts_u)} điểm vật trong vành 0,6 m, {n_in} trong hộp cũ")

            # R-N26-02: hộp thưa điểm cần camera
            n_pts = len(ck.Context(P, boxes).points_in_box(b))
            if n_pts < 10:
                ask(frame, b["id"], b["cls"], "R-N26-02", f"chỉ {n_pts} điểm trong hộp ({dist:.0f} m): giữ nếu camera "
                    "thấy rõ lớp, không thì xóa (E6)")
            # R-N26-03: hướng — luật lệch hướng của checks.py
            if ck.rule_lech_huong(b, ck.Context(P, boxes)):
                ask(frame, b["id"], b["cls"], "R-N26-03", "trục cụm điểm lệch yaw > 30°: kiểm Top + camera")

        # Nghi E5: cụm điểm cao 0,3–2,5 m trên mặt đường, trong 30 m, không thuộc hộp nào
        live = [b for b in boxes if b["id"] not in deleted]
        keep = np.ones(len(P), dtype=bool)
        for b in live:
            u, v = local_frame(P, b)
            keep &= ~((np.abs(u) <= b["l"] / 2 + 0.5) & (np.abs(v) <= b["w"] / 2 + 0.5))
        r = np.hypot(P[:, 0], P[:, 1])
        cand = P[keep & (r > 3) & (r <= 30)]
        if len(cand):
            ground_cells = {}
            gx = np.floor(P[:, 0] / 2).astype(int)
            gy = np.floor(P[:, 1] / 2).astype(int)
            for key, zval in zip(zip(gx, gy), P[:, 2]):
                if zval < ground_cells.get(key, 1e9):
                    ground_cells[key] = zval
            g = np.array([ground_cells[(int(np.floor(x / 2)), int(np.floor(y / 2)))] for x, y in cand[:, :2]])
            obj = cand[(cand[:, 2] > g + ABOVE) & (cand[:, 2] < g + 2.5)]
            cells = {}
            for x, y in obj[:, :2]:
                key = (int(np.floor(x / 0.5)), int(np.floor(y / 0.5)))
                cells[key] = cells.get(key, 0) + 1
            seen = set()
            for start in cells:
                if start in seen:
                    continue
                stack, comp = [start], []
                seen.add(start)
                while stack:
                    cx, cy = stack.pop()
                    comp.append((cx, cy))
                    for nx in (cx - 1, cx, cx + 1):
                        for ny in (cy - 1, cy, cy + 1):
                            if (nx, ny) in cells and (nx, ny) not in seen:
                                seen.add((nx, ny))
                                stack.append((nx, ny))
                count = sum(cells[c] for c in comp)
                xs = [c[0] * 0.5 for c in comp]
                ys = [c[1] * 0.5 for c in comp]
                size = max(max(xs) - min(xs), max(ys) - min(ys)) + 0.5
                if count >= 60 and 1.0 <= size <= 6.5:  # cỡ một xe / người, bỏ tường dài và bụi nhỏ
                    cx, cy = float(np.mean(xs)) + 0.25, float(np.mean(ys)) + 0.25
                    ask(frame, "", "?", "R-N26-02", f"cụm {count} điểm, rộng ~{size:.1f} m, chưa có hộp: nếu là "
                        f"vật thật trong 30 m thì là E5 nặng, thêm hộp", f"x={cx:.1f} y={cy:.1f} "
                        f"({math.hypot(cx, cy):.0f} m)")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    with (args.out_dir / "de_xuat.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        for frame, boxes in sorted(by_frame.items()):
            for b in boxes:
                if b["id"] in deleted:
                    continue
                w.writerow([frame, b["id"], b["cls"]] + [f"{b[k]:.4f}" for k in ("x", "y", "z", "l", "w", "h")]
                           + [f"{b['yaw'] % math.tau:.4f}", b["occluded"]])
    for name, data, cols in (("thay_doi.csv", changes, ["frame", "id", "class", "rule_id", "ma_loi", "thay_doi",
                                                         "truoc", "sau", "so_do"]),
                             ("kiem_tay.csv", manual, ["frame", "id", "class", "rule_id", "ly_do", "vi_tri"])):
        with (args.out_dir / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
            w.writeheader()
            w.writerows(data)
    from collections import Counter
    print(f"{len(rows)} hộp → {len(rows) - len(deleted)} hộp; {len(changes)} thay đổi tự động "
          f"{dict(Counter(c['rule_id'] for c in changes))}; {len(manual)} mục cần kiểm tay "
          f"{dict(Counter(m['rule_id'] for m in manual))}")
    print(f"Đã ghi {args.out_dir}/de_xuat.csv, thay_doi.csv, kiem_tay.csv")


if __name__ == "__main__":
    main()
