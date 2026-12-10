"""Kiểm lại R_TRUNG trên cảnh giả lập.

Chạy từ gốc repo:
    python cong-cu/de-xuat-luat/test_rule_trung.py ket-qua/checks.py                                  # bản hiện tại
    python cong-cu/de-xuat-luat/test_rule_trung.py ket-qua/checks.py cong-cu/de-xuat-luat/rule_trung_de_xuat.py  # bản đề xuất
"""
import importlib.util, math, sys
import numpy as np
spec = importlib.util.spec_from_file_location("checks", sys.argv[1])
ck = importlib.util.module_from_spec(spec); spec.loader.exec_module(ck)
if len(sys.argv) > 2: exec(open(sys.argv[2], encoding="utf-8").read(), ck.__dict__)
rng = np.random.default_rng(0)
def bx(i, x, y, yaw=0, cls="Car", l=4.6, w=1.9, h=1.6): return dict(id=str(i), x=x, y=y, z=h/2, l=l, w=w, h=h, yaw=yaw, cls=cls)
def pts(boxes, counts):
    out=[np.c_[rng.uniform(-60,60,20000), rng.uniform(-60,60,20000), rng.normal(0,.03,20000), np.zeros(20000)]]
    for b,n in zip(boxes,counts):
        u=rng.uniform(-b["l"]/2,b["l"]/2,n); v=rng.uniform(-b["w"]/2,b["w"]/2,n); c,s=math.cos(b["yaw"]),math.sin(b["yaw"])
        out.append(np.c_[b["x"]+c*u-s*v, b["y"]+s*u+c*v, rng.uniform(.4,b["h"],n), np.zeros(n)])
    return np.vstack(out)
T = {
 "1 trùng khít ID 1/2 [2]":            ([bx(1,10,5), bx(2,10,5)], [200,0], ['2']),
 "2 trùng khít ID 9/10 [10]":          ([bx(9,10,5), bx(10,10,5)], [200,0], ['10']),
 "3 lệch 1,5 m, hộp 2 ít điểm [2]":    ([bx(1,10,5), bx(2,11.5,5)], [200,60], ['2']),
 "4 lệch 3 m IoU<0,3 []":              ([bx(1,10,5), bx(2,13,5)], [200,200], []),
 "5 ba hộp chồng [2,3]":               ([bx(1,10,5), bx(2,10.5,5), bx(3,11,5)], [200,100,50], ['2','3']),
 "6 Đơn B người trong xe máy":         ([bx(1,10,5,0,'Cyclist',1.9,.8,1.2), bx(2,10,5,0,'Pedestrian',.7,.7,1.7)], [80,80], None),
 "7 xe đỗ sát cách 2 m []":            ([bx(1,10,5,math.pi/2), bx(2,12,5,math.pi/2)], [200,200], []),
}
for k,(b,c,want) in T.items():
    ctx = ck.Context(pts(b,c), b); got = [x["id"] for x in b if ck.rule_trung(x, ctx)]
    flag = "" if want is None else ("OK" if got == want else "SAI")
    print(f"  {k:36s} -> {got or '[]'} {flag}")
if len(sys.argv) > 2:
    ck.TRUNG_BO_QUA_CAP = {frozenset({"Pedestrian", "Cyclist"})}
    b,c,_ = T["6 Đơn B người trong xe máy"]; ctx = ck.Context(pts(b,c), b)
    print("  6 khi bật Đơn B (bỏ cặp Pedestrian/Cyclist) ->", [x["id"] for x in b if ck.rule_trung(x, ctx)] or "[] OK")
