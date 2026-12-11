"""Kiểm lại R_MA_DAT trên cảnh giả lập.

Chạy từ gốc repo:
    python cong-cu/de-xuat-luat/test_rule_ma_dat.py ket-qua/checks.py                                       # bản hiện tại
    python cong-cu/de-xuat-luat/test_rule_ma_dat.py ket-qua/checks.py cong-cu/de-xuat-luat/rule_ma_dat_de_xuat.py  # bản đề xuất
"""
import importlib.util
import sys
import numpy as np

spec = importlib.util.spec_from_file_location("checks", sys.argv[1])
ck = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ck)
if len(sys.argv) > 2:
    exec(open(sys.argv[2], encoding="utf-8").read(), ck.__dict__)

rng = np.random.default_rng(0)


def bx(i, x=15.0, y=0.0, z=0.75, l=4.5, w=1.9, h=1.5, cls="Car"):
    return dict(id=str(i), x=x, y=y, z=z, l=l, w=w, h=h, yaw=0.0, cls=cls)


def make_cloud(box, in_z, ring_z=None):
    # Tạo vành mặt đường quanh hộp để Context.ground_z() ước lượng được mặt đất
    if ring_z is None:
        ring = np.c_[
            rng.uniform(box["x"] - 5.5, box["x"] + 5.5, 400),
            rng.uniform(box["y"] - 4.5, box["y"] + 4.5, 400),
            rng.normal(0.0, 0.02, 400),
            np.zeros(400),
        ]
    else:
        ring = np.c_[
            rng.uniform(box["x"] - 5.5, box["x"] + 5.5, len(ring_z)),
            rng.uniform(box["y"] - 4.5, box["y"] + 4.5, len(ring_z)),
            ring_z,
            np.zeros(len(ring_z)),
        ]
    mask = (np.abs(ring[:, 0] - box["x"]) > box["l"] / 2) | (np.abs(ring[:, 1] - box["y"]) > box["w"] / 2)
    ring = ring[mask]
    inside = np.c_[
        rng.uniform(box["x"] - box["l"] / 2 + 0.1, box["x"] + box["l"] / 2 - 0.1, len(in_z)),
        rng.uniform(box["y"] - box["w"] / 2 + 0.1, box["y"] + box["w"] / 2 - 0.1, len(in_z)),
        in_z,
        np.zeros(len(in_z)),
    ]
    return np.vstack([ring, inside])


cases = [
    (
        "1 hop ma thuan mat duong [1]",
        bx(1),
        rng.normal(0.0, 0.03, 40),
        None,
        ["1"],
    ),
    (
        "2 hop ma chim day 0.6 m (ground=0.0) [1]",
        bx(1, z=0.15, h=1.5),
        rng.normal(0.0, 0.03, 50),
        None,
        ["1"],
    ),
    (
        "3 hop ma day + 8 diem via he (5.1%) [1]",
        bx(1),
        np.concatenate([rng.normal(0.0, 0.03, 150), rng.uniform(0.35, 0.50, 8)]),
        None,
        ["1"],
    ),
    (
        "4 xe that nhieu ground_z > noc hop []",
        bx(1, z=0.75, h=1.5),
        rng.uniform(0.35, 1.45, 200),
        rng.uniform(1.5, 3.0, 250),
        [],
    ),
    (
        "5 xe that nhieu ground_z trong than xe []",
        bx(1, z=0.75, h=1.5),
        rng.uniform(0.35, 1.45, 200),
        rng.uniform(1.2, 1.4, 250),
        [],
    ),
    (
        "6 xe that tren duong phang (77% tren dat) []",
        bx(1),
        np.concatenate([rng.normal(0.0, 0.02, 30), rng.uniform(0.35, 1.45, 100)]),
        None,
        [],
    ),
    (
        "7 nguoi di bo that tren duong phang []",
        bx(1, z=0.85, l=0.6, w=0.6, h=1.7, cls="Pedestrian"),
        np.concatenate([rng.normal(0.0, 0.02, 10), rng.uniform(0.35, 1.65, 15)]),
        None,
        [],
    ),
    (
        "8 hop thua < 5 diem (nhuong R_PTS) []",
        bx(1),
        rng.normal(0.0, 0.02, 3),
        None,
        [],
    ),
]

ok = 0
for name, box, in_z, ring_z, want in cases:
    ctx = ck.Context(make_cloud(box, in_z, ring_z), [box])
    got = [box["id"]] if ck.rule_ma_dat(box, ctx) else []
    passed = got == want
    ok += passed
    print(f"  {name:46s} -> {got or '[]'} {'OK' if passed else 'SAI'}")

print(f"{ok}/{len(cases)} ca dung ky vong")

if len(sys.argv) > 2:
    ego_box = bx(99, x=0.8, y=0.75)  # cach LiDAR ~1.10 m (DX-02)
    ego_pts = make_cloud(ego_box, rng.uniform(0.35, 1.45, 300), None)
    ctx_ego = ck.Context(ego_pts, [ego_box])
    default_got = [ego_box["id"]] if ck.rule_ma_dat(ego_box, ctx_ego) else []
    ck.MA_DAT_EGO_RADIUS = 2.5
    enabled_got = [ego_box["id"]] if ck.rule_ma_dat(ego_box, ctx_ego) else []
    print(f"  9 DX-02 xe thu (mac dinh tat)               -> {default_got or '[]'} {'OK' if default_got == [] else 'SAI'}")
    print(f"  9 DX-02 xe thu (bat MA_DAT_EGO_RADIUS=2.5)   -> {enabled_got or '[]'} {'OK' if enabled_got == ['99'] else 'SAI'}")
