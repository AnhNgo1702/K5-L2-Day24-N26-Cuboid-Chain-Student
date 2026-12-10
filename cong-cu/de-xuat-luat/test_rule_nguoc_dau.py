"""Kiểm lại R_NGUOC_DAU trên cảnh giả lập.

Chạy từ gốc repo:
    python cong-cu/de-xuat-luat/test_rule_nguoc_dau.py ket-qua/checks.py                                       # bản hiện tại
    python cong-cu/de-xuat-luat/test_rule_nguoc_dau.py ket-qua/checks.py cong-cu/de-xuat-luat/rule_nguoc_dau_de_xuat.py  # bản đề xuất
"""
import importlib.util, math, sys
spec = importlib.util.spec_from_file_location("checks", sys.argv[1])
ck = importlib.util.module_from_spec(spec); spec.loader.exec_module(ck)
if len(sys.argv) > 2: exec(open(sys.argv[2], encoding="utf-8").read(), ck.__dict__)   # nạp bản đề xuất
P = math.pi
def car(i, x, y, yaw): return dict(id=str(i), x=x, y=y, z=.8, l=4.6, w=1.9, h=1.6, yaw=yaw, cls="Car")
cases = {
 "A [2]": ([car(1,10,5,0), car(2,17,5,P), car(3,24,5,0)], ['2']),
 "B [1]": ([car(1,10,5,P), car(2,17,5,0), car(3,24,5,0), car(4,31,5,0)], ['1']),
 "C []":  ([car(1,10,5,0), car(2,17,5,0), car(3,10,8.5,P), car(4,17,8.5,P)], []),
 "F []":  ([car(1,10,5,0), car(2,10,7.4,P), car(3,17,7.4,P)], []),
 "F2 []": ([car(1,10,5,0), car(2,10,7.0,P), car(3,17,7.0,P)], []),
 "H [2]": ([car(1,10,5,0), car(2,23,5,P), car(3,36,5,0)], ['2']),
 "I [3,4]": ([car(i,6*i,5, P if i in (3,4) else 0) for i in range(6)], ['3','4']),
 "J lan 2 chiều trộn, 2 xe cùng làn ngược nhau, 2 đúng []": ([car(1,10,5,0), car(2,17,5,0)], []),
 "K hàng 5 xe, 2 xe cuối cùng đầu kia (ngược) [4,5]? ": ([car(i,7*i,5, P if i>=4 else 0) for i in range(1,6)], ['4','5']),
 "L xe lệch yaw nhẹ 15° vẫn cùng chiều []": ([car(1,10,5,0), car(2,17,5,math.radians(15)), car(3,24,5,0)], []),
}
ok = 0
for name,(b,want) in cases.items():
    ctx = ck.Context(None, b); got = [x["id"] for x in b if ck.rule_nguoc_dau(x, ctx)]
    ok += got == want; print(f"  {name:58s} -> {got or '[]'} {'OK' if got==want else 'SAI'}")
print(f"{ok}/{len(cases)} ca đúng kỳ vọng")
