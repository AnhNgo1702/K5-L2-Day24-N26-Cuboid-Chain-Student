"""Flag cuboids for review using a local VF point cloud and a snapshot CSV.

Nhóm N26 · Day 24. Ba luật mẫu (R_DAY, R_SIZE, R_PTS) + sáu luật của nhóm:
  R_CENTER_OFFSET (E7) tâm XY cụm điểm trong hộp lệch tâm hộp > 0,30 m (TA)
  R_NGUOC_DAU (E1)  hộp quay ngược so với mọi xe cùng làn/hàng đỗ gần đó
  R_LECH_HUONG (E1) trục dài của cụm điểm lệch yaw hộp > 30°
  R_TRUNG (E6)      hai hộp cùng frame chồng nhau BEV-IoU > 0,3
  R_MA_DAT (E6)     hộp có điểm nhưng gần như toàn điểm mặt đất
  R_LECH_TAM (E7/E3) nhiều điểm vật nằm sát ngay ngoài hộp: tràn một phía = lệch tâm (E7),
                     tràn hai phía đối diện = hộp quá nhỏ (E3)
Mọi ngưỡng ở khối THAM SỐ bên dưới; đổi ngưỡng thì ghi vào script_report.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import sys

import numpy as np

FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")
# Đơn đổi yêu cầu A (phút 145): đặt RANGE_M = 30. Ghi thay đổi vào script_report.md.
RANGE_M = 50.0
SIZE_TOL = 0.15  # dung sai R_SIZE quanh Bảng 4.3
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}


class Context:
    def __init__(self, points, boxes):
        self.points = points
        self.boxes = boxes

    def footprint(self, box):
        dx = self.points[:, 0] - box["x"]
        dy = self.points[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in_box(self, box):
        u, v = self.footprint(box)
        z = self.points[:, 2]
        return self.points[(u <= box["l"] / 2) & (v <= box["w"] / 2)
                           & (abs(z - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = self.points[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def size_range(self, cls):
        return tuple((low * (1 - SIZE_TOL), high * (1 + SIZE_TOL)) for low, high in SIZES[cls])

    def neighbors(self, box, radius):
        return [other for other in self.boxes if other["id"] != box["id"]
                and math.hypot(other["x"] - box["x"], other["y"] - box["y"]) <= radius]


def rule_day(box, ctx):
    ground = ctx.ground_z(box)
    bottom = box["z"] - box["h"] / 2
    return ["E2"] if ground is not None and abs(bottom - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = ctx.size_range(box["cls"])
    return ["E3"] if any(not low <= box[axis] <= high
                          for axis, (low, high) in zip(("l", "w", "h"), bounds)) else []


def rule_pts(box, ctx):
    # Few points are a reason to inspect E6, including when a real object is occluded.
    return ["E6"] if len(ctx.points_in_box(box)) < 5 else []


# ---------------------------------------------------------------------------
# THAM SỐ các luật của nhóm (đổi ở đây, ghi lý do vào script_report.md)
# ---------------------------------------------------------------------------
VEHICLES = {"Car", "Truck", "Bus"}
NGUOC_DAU_RADIUS = 12.0      # m, xét các xe trong bán kính này
NGUOC_DAU_PARALLEL = 20.0    # độ, xe "song song" khi trục lệch ≤ ngưỡng (mod 180°)
NGUOC_DAU_MIN_NEIGHBORS = 2  # cần ít nhất 2 xe song song cùng làn/hàng
NGUOC_DAU_LANE = 2.5         # m, xe khác cách trục dọc hộp ≤ ngưỡng = cùng làn/hàng đỗ
LECH_HUONG_DEG = 30.0        # khớp ngưỡng E1 "lệch hướng" và ngưỡng sửa yaw 30°
LECH_HUONG_MIN_PTS = 30
LECH_HUONG_ELONGATION = 3.0  # tỉ số trị riêng PCA, chỉ tin trục khi cụm điểm đủ dài
LECH_HUONG_SPAN = (0.5, 1.2)  # độ dài cụm điểm theo trục chính so với chiều dài hộp
# R_CENTER_OFFSET (TA): tắt mặc định. Thử trên nhãn đúng Day 14, tâm cụm điểm lệch tâm hộp
# trung vị ~1,0 m vì LiDAR chỉ thấy mặt gần của xe, nên luật cờ 121/132 hộp đúng (92%).
# Bật lại (True) chỉ khi nhóm thống nhất và ghi lý do vào script_report.md.
USE_CENTER_OFFSET = False
EGO_RADIUS = 3.0             # m, bỏ qua hộp sát xe thu (điểm của chính xe thu)
TRUNG_IOU = 0.3
MA_DAT_ABOVE = 0.3           # m trên mặt đường
MA_DAT_MIN_ABOVE_PTS = 5
LECH_TAM_MARGIN = 0.6        # m, vành ngoài hộp để tìm điểm bị cắt
LECH_TAM_MIN_RING = 10
LECH_TAM_RATIO = 0.12


def _angle_diff(a, b, period=2 * math.pi):
    d = (a - b) % period
    return min(d, period - d)


def _corners(box):
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    l, w = box["l"] / 2, box["w"] / 2
    return [(box["x"] + c * u - s * v, box["y"] + s * u + c * v)
            for u, v in ((l, w), (-l, w), (-l, -w), (l, -w))]


def _area(poly):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]))) / 2


def _clip(subject, clipper):
    """Sutherland–Hodgman: giao hai đa giác lồi (đỉnh theo cùng chiều)."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

    def cross(p, q, a, b):
        dx1, dy1, dx2, dy2 = q[0] - p[0], q[1] - p[1], b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return q
        t = ((a[0] - p[0]) * dy2 - (a[1] - p[1]) * dx2) / den
        return p[0] + t * dx1, p[1] + t * dy1

    out = subject
    for a, b in zip(clipper, clipper[1:] + clipper[:1]):
        if not out:
            break
        src, out = out, []
        for p, q in zip(src, src[1:] + src[:1]):
            if inside(q, a, b):
                if not inside(p, a, b):
                    out.append(cross(p, q, a, b))
                out.append(q)
            elif inside(p, a, b):
                out.append(cross(p, q, a, b))
    return out


def bev_iou(a, b):
    pa, pb = _corners(a), _corners(b)
    inter = _clip(pa, pb)
    inter_area = _area(inter) if len(inter) >= 3 else 0.0
    union = a["l"] * a["w"] + b["l"] * b["w"] - inter_area
    return inter_area / union if union > 0 else 0.0


def _object_points(box, ctx):
    """Điểm trong hộp và cao hơn mặt đường, dùng chung cho các luật hình học."""
    pts = ctx.points_in_box(box)
    ground = ctx.ground_z(box)
    floor = (ground if ground is not None else box["z"] - box["h"] / 2) + MA_DAT_ABOVE
    return pts[pts[:, 2] > floor], floor


# (DG viết, VU kiểm lại) E1 ngược đầu so với các xe song song xung quanh
def rule_nguoc_dau(box, ctx):
    if box["cls"] not in VEHICLES:
        return []
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    par = [o for o in ctx.neighbors(box, NGUOC_DAU_RADIUS) if o["cls"] in VEHICLES
           and _angle_diff(o["yaw"], box["yaw"], math.pi) <= math.radians(NGUOC_DAU_PARALLEL)
           and abs(-s * (o["x"] - box["x"]) + c * (o["y"] - box["y"])) <= NGUOC_DAU_LANE]
    if len(par) < NGUOC_DAU_MIN_NEIGHBORS:
        return []
    opposite = [o for o in par if _angle_diff(o["yaw"], box["yaw"]) > math.pi / 2]
    # Ngược với TẤT CẢ xe song song gần đó (một làn ngược chiều thì sẽ có xe cùng chiều với hộp)
    return ["E1"] if len(opposite) == len(par) else []


# (DG viết) E1 lệch hướng so với trục dài của cụm điểm
def rule_lech_huong(box, ctx):
    if box["cls"] not in VEHICLES or math.hypot(box["x"], box["y"]) < EGO_RADIUS:
        return []
    # Lấy điểm trong hộp nới rộng (bán kính = nửa đường chéo) để không phụ thuộc yaw sai
    r = max(box["l"], box["w"]) / 2
    pts = ctx.points
    near = pts[(np.hypot(pts[:, 0] - box["x"], pts[:, 1] - box["y"]) <= r)
               & (np.abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]
    ground = ctx.ground_z(box)
    floor = (ground if ground is not None else box["z"] - box["h"] / 2) + MA_DAT_ABOVE
    near = near[near[:, 2] > floor]
    for other in ctx.neighbors(box, r + 20):  # bỏ điểm thuộc hộp khác (xe đỗ sát)
        if len(near) == 0:
            break
        ou, ov = Context(near, []).footprint(other)
        near = near[~((ou <= other["l"] / 2) & (ov <= other["w"] / 2))]
    xy = near[:, :2]
    if len(xy) < LECH_HUONG_MIN_PTS:
        return []
    vals, vecs = np.linalg.eigh(np.cov((xy - xy.mean(axis=0)).T))
    if vals[0] <= 0 or vals[1] / vals[0] < LECH_HUONG_ELONGATION:
        return []
    axis = math.atan2(vecs[1, 1], vecs[0, 1])
    # Cụm điểm phải dài cỡ chiếc xe; dài hơn nhiều là đã lẫn tường, hàng rào, bụi cây
    proj = (xy - xy.mean(axis=0)) @ vecs[:, 1]
    span = float(np.percentile(proj, 95) - np.percentile(proj, 5))
    if not LECH_HUONG_SPAN[0] * box["l"] <= span <= LECH_HUONG_SPAN[1] * box["l"]:
        return []
    return ["E1"] if _angle_diff(axis, box["yaw"], math.pi) > math.radians(LECH_HUONG_DEG) else []


# (DG viết, DU kiểm lại) E6 hộp trùng: chồng hộp khác cùng frame BEV-IoU > 0,3
def rule_trung(box, ctx):
    mine = None
    for other in ctx.neighbors(box, box["l"] + 20):
        if bev_iou(box, other) > TRUNG_IOU:
            mine = len(ctx.points_in_box(box)) if mine is None else mine
            theirs = len(ctx.points_in_box(other))
            # Gắn cờ hộp "thừa": ít điểm hơn; bằng nhau thì hộp có ID lớn hơn
            if mine < theirs or (mine == theirs and str(box["id"]) > str(other["id"])):
                return ["E6"]
    return []


# (DG viết, TH kiểm lại) E6 hộp ma: có điểm nhưng gần như chỉ là mặt đường
def rule_ma_dat(box, ctx):
    pts = ctx.points_in_box(box)
    if len(pts) < 5:  # đã do R_PTS bắt
        return []
    above, _ = _object_points(box, ctx)
    return ["E6"] if len(above) < MA_DAT_MIN_ABOVE_PTS else []


# TA viết (ghép nguyên văn từ checks_ta.py) · E7 tâm cụm điểm lệch tâm hộp > 0,30 m
def rule_center_offset(box, ctx):
    """TA/E7: horizontal point centroid is more than 0.30 m from box center.

    This is a review flag, not an automatic correction. Occlusion, road returns
    and visible surfaces can bias the centroid. Empty/invalid clouds abstain.
    """
    if not USE_CENTER_OFFSET:
        return []
    points = ctx.points_in_box(box)
    points = points[np.isfinite(points[:, :3]).all(axis=1)]
    if len(points) == 0:
        return []
    center = np.mean(points[:, :2], axis=0)
    offset = math.hypot(float(center[0]) - box["x"], float(center[1]) - box["y"])
    return ["E7"] if offset > 0.30 + 1e-9 else []


# (DG viết) E7 lệch tâm / E3 hộp nhỏ: nhiều điểm vật nằm ngay ngoài mép hộp
def rule_lech_tam(box, ctx):
    inside, floor = _object_points(box, ctx)
    if len(inside) < 5:
        return []
    u, v = ctx.footprint(box)
    z = ctx.points[:, 2]
    l, w, m = box["l"] / 2, box["w"] / 2, LECH_TAM_MARGIN
    ring = ((u <= l + m) & (v <= w + m) & ((u > l) | (v > w))
            & (z > floor) & (z <= box["z"] + box["h"] / 2))
    if not ring.any():
        return []
    ring_pts = ctx.points[ring]
    for other in ctx.neighbors(box, box["l"] + 20):  # bỏ điểm thuộc hộp khác (xe đỗ sát)
        if len(ring_pts) == 0:
            break
        ou, ov = Context(ring_pts, []).footprint(other)
        ring_pts = ring_pts[~((ou <= other["l"] / 2) & (ov <= other["w"] / 2))]
    n = len(ring_pts)
    if n < LECH_TAM_MIN_RING or n / len(inside) <= LECH_TAM_RATIO:
        return []
    # Điểm tràn ra CẢ HAI phía đối diện → hộp quá nhỏ (E3); tràn một phía → lệch tâm (E7)
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    dx, dy = ring_pts[:, 0] - box["x"], ring_pts[:, 1] - box["y"]
    su, sv = c * dx + s * dy, -s * dx + c * dy
    k = max(3, n // 5)
    both = ((np.count_nonzero(su > l) >= k and np.count_nonzero(su < -l) >= k)
            or (np.count_nonzero(sv > w) >= k and np.count_nonzero(sv < -w) >= k))
    return ["E3"] if both else ["E7"]



def load_snapshot(path):
    boxes = {}
    seen = set()
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS) <= set(reader.fieldnames or ()):
            raise ValueError(f"{path}: thiếu cột snapshot")
        for row in reader:
            f, ident = row["frame"], row["id"]
            key = f, ident
            box = {k: float(row[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")}
            if (key in seen or not ident or row["class"] not in SIZES
                    or not all(map(math.isfinite, box.values()))
                    or min(box["l"], box["w"], box["h"]) <= 0
                    or row["occluded"] not in {"0", "1"}):
                raise ValueError(f"{path}:{reader.line_num}: hộp không hợp lệ hoặc trùng ID")
            seen.add(key)
            if math.hypot(box["x"], box["y"]) <= RANGE_M:
                boxes.setdefault(f, []).append(dict(box, frame=f, id=ident, cls=row["class"],
                                                    occluded=row["occluded"] == "1"))
    return boxes


def load_points(data_dir, frame):
    match = re.fullmatch(r"s(\d{2})f(\d{2})", frame)
    if match is None:
        raise ValueError(f"Frame không hợp lệ: {frame}")
    seq, idx = match.groups()
    files = sorted((data_dir / f"sequence_{seq}" / "lidar").glob("*.bin"))
    if int(idx) >= len(files):
        raise ValueError(f"Không tìm thấy BIN VF cho {frame}")
    path = files[int(idx)]
    if not path.stat().st_size or path.stat().st_size % 16:
        raise ValueError(f"{path}: kích thước BIN không hợp lệ")
    return np.fromfile(path, dtype="<f4").reshape(-1, 4)


def compare_flags(flags, boxes, audit):
    """Quick check on one snapshot. Only meaningful when the audit errors still exist in it;
    on a K2 snapshot they were already fixed, so recall would be near zero by construction."""
    comparable = {(box["frame"], box["id"]) for frame in boxes.values() for box in frame}
    with audit.open(newline="", encoding="utf-8-sig") as handle:
        rows = csv.DictReader(handle)
        if not {"frame", "box_id", "ma_loi"} <= set(rows.fieldnames or ()):
            raise ValueError("Nhật ký thiếu frame, box_id hoặc ma_loi")
        keys = {(r["frame"], r["box_id"], r["ma_loi"]) for r in rows if r["ma_loi"]}
    observed = {key for key in keys if key[:2] in comparable}
    raised = {(f, ident, code) for f, ident, code, _ in flags}
    hits = len(observed & raised)
    return {"khop": hits, "audit_so_duoc": len(observed), "audit_ngoai_mau": len(keys - observed),
            "co_duy_nhat": len(raised), "recall": hits / len(observed) if observed else None,
            "precision": hits / len(raised) if raised else None}


def write_flags(handle, flags):
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(("frame", "box_id", "ma_loi", "luat"))
    writer.writerows(flags)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--data-vf", type=Path, required=True)
    parser.add_argument("--audit", type=Path,
                        help="Chỉ để thử nhanh trên MỘT snapshot chưa sửa. Recall/precision cho báo cáo: "
                             "dùng scripts/script_eval.py (chạy trên snapshot T và K1, không phải K2)")
    parser.add_argument("--out", type=Path, help="Ghi cờ CSV UTF-8 trực tiếp vào tệp")
    args = parser.parse_args()
    rules = [(f"R_{name[5:].upper()}", rule) for name, rule in globals().items()
             if name.startswith("rule_") and callable(rule)]
    try:
        boxes = load_snapshot(args.snapshot)
        flags = []
        for frame, rows in boxes.items():
            ctx = Context(load_points(args.data_vf, frame), rows)
            for box in rows:
                for label, rule in rules:
                    flags.extend((frame, box["id"], code, label) for code in rule(box, ctx))
        summary = {"cuboid": sum(map(len, boxes.values())), "co": len(flags)}
        if args.audit:
            summary.update(compare_flags(flags, boxes, args.audit))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    if args.out:
        with args.out.open("w", encoding="utf-8", newline="") as handle:
            write_flags(handle, flags)
    else:
        write_flags(sys.stdout, flags)
    print(json.dumps(summary, ensure_ascii=False), file=sys.stderr)


if __name__ == "__main__":
    main()
