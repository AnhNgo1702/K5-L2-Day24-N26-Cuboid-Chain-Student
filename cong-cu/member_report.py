"""Dựng member_report_v0.md / member_report_v1.md và tính 7 điểm cải thiện.

Nhóm N26 · Day 24 · Audit lead (DU). Theo mục 8.3 hướng dẫn lab và mục "Cách tính 7 điểm cải thiện"
của RUBRIC.md.

Báo cáo v0 (T5, sau vòng 1):
    python member_report.py --audit ket-qua/audit_log_r1.csv --schedule ket-qua/schedule.csv \
        --snapshots ket-qua/snapshots --targets muc_tieu.csv --cr ket-qua/cr_form.csv \
        --out ket-qua/member_report_v0.md

Báo cáo v1 (cuối buổi, thêm vòng 2 và điểm cải thiện):
    python member_report.py --audit ket-qua/audit_log_r1.csv --schedule ket-qua/schedule.csv \
        --audit2 ket-qua/audit_log_r2.csv --schedule2 ket-qua/schedule_r2.csv \
        --snapshots ket-qua/snapshots --targets muc_tieu.csv --cr ket-qua/cr_form.csv \
        --out ket-qua/member_report_v1.md

Đếm lỗi giống scripts/audit_report.py: lỗi tác giả = dòng nguon_loi T; bỏ lọt của K1 = dòng lượt 3
có nguon_loi T hoặc PL; mỗi (round, lat, frame, box_id, ma_loi, nguon_loi) chỉ tính một lần.
Thêm: gây thêm của K1 = dòng nguon_loi K1. Mẫu số "10 hộp" = số hộp trong r<round>_<lat>_T.csv
(trong --range mét), tức bản mà K1 nhận kiểm. Giữ cùng --range ở cả hai vòng để so sánh được.

Chỉ số dùng được trong cột chi_so của muc_tieu.csv (script tự tính vòng 1 và vòng 2):
    tg_10hop            lỗi do tác giả / 10 hộp của phần mình làm tác giả
    tg_10hop:E2         như trên nhưng chỉ một mã lỗi (E1…E10)
    k1_bolot_10hop      lỗi K2 còn tìm thấy sau khi mình làm K1 / 10 hộp
    k1_bolot_10hop:E1   như trên nhưng chỉ một mã lỗi
    k1_gaythem          số lỗi mình gây ra khi làm K1 (nguon_loi = K1)
Chỉ số khác: ghi tự do và điền tay cột vong1, vong2. Tất cả chỉ số trên đều "càng thấp càng tốt";
công thức rubric tự xử lý cả chiều tăng lẫn giảm.
"""

import argparse
from collections import Counter
import csv
import math
from pathlib import Path
import re

CODES = [f"E{i}" for i in range(1, 11)]
# Mã lỗi → Rule ID trong guideline_v0.md của nhóm (Guideline owner VU). Sửa nếu guideline đổi.
RULE_OF_CODE = {"E1": "R-N26-03", "E2": "R-N26-04", "E3": "R-N26-06", "E4": "R-N26-05",
                "E5": "R-N26-02", "E6": "R-N26-02", "E7": "R-N26-06", "E8": "R-N26-01"}


def read_csv(path, required):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in required if c not in (reader.fieldnames or ())]
        if missing:
            raise ValueError(f"{path}: thiếu cột {', '.join(missing)}")
        return [{k: (v or "").strip() for k, v in row.items()} for row in reader]


class Round:
    def __init__(self, number, audit, schedule, snapshots, range_m):
        self.number = number
        self.rows = read_csv(audit, ["round", "lat", "frame", "box_id", "tac_gia", "nguoi_kiem",
                                     "luot", "ma_loi", "nguon_loi"])
        self.schedule = {r["lat"]: r for r in read_csv(schedule, ["lat", "frames", "T", "K1", "K2"])}
        self.members = [r["T"] for r in sorted(self.schedule.values(), key=lambda r: r["lat"])]
        self.boxes = {}
        for lat in self.schedule:
            path = snapshots / f"r{number}_{lat}_T.csv" if snapshots else None
            self.boxes[lat] = count_boxes(path, range_m) if path and path.is_file() else None
        self.author = Counter()   # (tác giả, mã) -> số lỗi
        self.missed = Counter()   # (K1, mã) -> số lỗi K1 bỏ lọt
        self.added = Counter()    # (K1, mã) -> số lỗi K1 gây thêm
        seen = {"T": set(), "miss": set(), "K1": set()}
        for row in self.rows:
            lat, code, source = row["lat"], row["ma_loi"], row["nguon_loi"]
            if lat not in self.schedule or not code:
                raise ValueError(f"audit vòng {number}: dòng thiếu mã lỗi hoặc {lat!r} không có trong lịch "
                                 "(chạy gom_audit.py để soát)")
            key = tuple(row[k] for k in ("round", "lat", "frame", "box_id", "ma_loi", "nguon_loi"))
            has_id = bool(row["box_id"])
            k1 = self.schedule[lat]["K1"]
            if source == "T" and (not has_id or key not in seen["T"]):
                self.author[row["tac_gia"], code] += 1
                seen["T"].add(key) if has_id else None
            if row["luot"] == "3" and source in {"T", "PL"} and (not has_id or key not in seen["miss"]):
                self.missed[k1, code] += 1
                seen["miss"].add(key) if has_id else None
            if source == "K1" and (not has_id or key not in seen["K1"]):
                self.added[k1, code] += 1
                seen["K1"].add(key) if has_id else None

    def lat_of(self, member, role):
        return next((lat for lat, r in self.schedule.items() if r[role] == member), None)

    def metric(self, member, key):
        """Giá trị chỉ số chuẩn; None nếu không tính được (thiếu snapshot hoặc chỉ số tự do)."""
        name, _, code = key.partition(":")
        codes = [code] if code else CODES
        if name == "k1_gaythem":
            return float(sum(self.added[member, c] for c in codes))
        role, counter = {"tg_10hop": ("T", self.author), "k1_bolot_10hop": ("K1", self.missed)}.get(name, (None, None))
        if role is None:
            return None
        lat = self.lat_of(member, role)
        boxes = self.boxes.get(lat)
        if not boxes:
            return None
        return 10 * sum(counter[member, c] for c in codes) / boxes


def count_boxes(path, range_m):
    rows = read_csv(path, ["frame", "id", "x", "y"])
    return sum(1 for r in rows if math.hypot(float(r["x"]), float(r["y"])) <= range_m)


def fmt(value, digits=2):
    if value is None:
        return "—"
    text = f"{value:.{digits}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text.replace(".", ",")


def parse_num(text):
    text = (text or "").strip().replace(",", ".").rstrip("%")
    try:
        return float(text)
    except ValueError:
        return None


def used_codes(counters):
    present = {code for counter in counters for (_, code), n in counter.items() if n}
    return [c for c in CODES if c in present] or CODES[:8]


def table_codes(title, who, counter, members, codes, extra=None):
    head = f"| {who} | " + " | ".join(codes) + " | Tổng |" + (" " + " | ".join(extra[0]) + " |" if extra else "")
    lines = [title, "", head, "| --- |" + " ---: |" * (len(codes) + 1 + (len(extra[0]) if extra else 0))]
    for m in members:
        cells = [counter[m, c] for c in codes]
        row = f"| {m} | " + " | ".join(str(x) for x in cells) + f" | {sum(counter[m, c] for c in CODES)} |"
        if extra:
            row += " " + " | ".join(extra[1](m)) + " |"
        lines.append(row)
    total = [sum(counter[m, c] for m in members) for c in codes]
    lines.append("| **Cả nhóm** | " + " | ".join(str(x) for x in total)
                 + f" | {sum(counter[m, c] for m in members for c in CODES)} |"
                 + (" " + " | ".join("" for _ in extra[0]) + " |" if extra else ""))
    return lines


def improvement(v1, target, v2):
    """Rubric: (v2 − v1) / (mục tiêu − v1), giới hạn 0…1; thiếu số hoặc mục tiêu = v1 → 0."""
    if None in (v1, target, v2) or math.isclose(target, v1):
        return 0.0
    return min(1.0, max(0.0, (v2 - v1) / (target - v1)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--audit", type=Path, required=True, help="audit_log_r1.csv")
    parser.add_argument("--schedule", type=Path, required=True, help="schedule.csv")
    parser.add_argument("--audit2", type=Path, help="audit_log_r2.csv (bật chế độ v1)")
    parser.add_argument("--schedule2", type=Path, help="schedule_r2.csv")
    parser.add_argument("--snapshots", type=Path, help="Thư mục r<round>_L<n>_T.csv để tính lỗi / 10 hộp")
    parser.add_argument("--range", type=float, default=50.0, help="Mét; giữ nguyên ở hai vòng (mặc định 50)")
    parser.add_argument("--targets", type=Path, help="muc_tieu.csv: điểm yếu, hành động, chỉ số, mục tiêu")
    parser.add_argument("--cr", type=Path, help="cr_form.csv để nối mã lỗi lặp lại với đề xuất đổi quy tắc")
    parser.add_argument("--group", default="N26")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if bool(args.audit2) != bool(args.schedule2):
        parser.error("--audit2 và --schedule2 phải đi cùng nhau")
    try:
        r1 = Round(1, args.audit, args.schedule, args.snapshots, args.range)
        r2 = Round(2, args.audit2, args.schedule2, args.snapshots, args.range) if args.audit2 else None
        targets = {r["thanh_vien"]: r for r in read_csv(args.targets, ["thanh_vien", "diem_yeu", "hanh_dong",
                                                                      "chi_so", "vong1", "muc_tieu", "vong2"])
                   } if args.targets else {}
        crs = read_csv(args.cr, ["de_xuat_id", "rule_id", "trang_thai"]) if args.cr else []
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")

    members = r1.members
    version = "v1" if r2 else "v0"
    codes = used_codes([r1.author, r1.missed, r1.added] + ([r2.author, r2.missed, r2.added] if r2 else []))
    n2 = sum(1 for r in r1.rows if r["luot"] == "2")
    n3 = len(r1.rows) - n2
    out = [f"# Báo cáo điểm yếu {version} · Nhóm {args.group}", "",
           f"Nguồn: `{args.audit.name}` ({len(r1.rows)} dòng: {n2} dòng lượt 2, {n3} dòng lượt 3), "
           f"lịch `{args.schedule.name}`." + (f" Vòng 2: `{args.audit2.name}` ({len(r2.rows)} dòng), "
                                              f"lịch `{args.schedule2.name}`." if r2 else ""),
           f"Mẫu số \"10 hộp\": số hộp trong `r<vòng>_L<n>_T.csv` trong {fmt(args.range)} m, giữ nguyên ở hai vòng.",
           "Bảng xếp theo thứ tự phần việc L1…L5, không theo số lỗi.", ""]

    def boxes_of(rnd, m):
        lat = rnd.lat_of(m, "T")
        return fmt(rnd.boxes.get(lat), 0), fmt(rnd.metric(m, "tg_10hop"))

    out += table_codes("## Bảng 1 · Mã lỗi × tác giả (vòng 1)", "Tác giả", r1.author, members, codes,
                       (["Hộp trong phần", "Lỗi / 10 hộp"], lambda m: boxes_of(r1, m)))
    out.append("")
    out += table_codes("## Bảng 2 · Lỗi bị bỏ lọt × người kiểm 1 (K1 bỏ, K2 mới bắt) (vòng 1)", "K1", r1.missed,
                       members, codes, (["Bỏ lọt / 10 hộp", "Gây thêm (nguon_loi K1)"],
                                        lambda m: (fmt(r1.metric(m, "k1_bolot_10hop")),
                                                   str(sum(r1.added[m, c] for c in CODES)))))
    out.append("")
    if r2:
        out += table_codes("## Bảng 1b · Mã lỗi × tác giả (vòng 2)", "Tác giả", r2.author, members, codes,
                           (["Hộp trong phần", "Lỗi / 10 hộp"], lambda m: boxes_of(r2, m)))
        out.append("")
        out += table_codes("## Bảng 2b · Bỏ lọt × K1 (vòng 2, K1/K2 đã đổi chỗ)", "K1", r2.missed, members, codes,
                           (["Bỏ lọt / 10 hộp", "Gây thêm (nguon_loi K1)"],
                            lambda m: (fmt(r2.metric(m, "k1_bolot_10hop")),
                                       str(sum(r2.added[m, c] for c in CODES)))))
        out.append("")

    out += ["## Mỗi người một điểm yếu, một hành động", ""]
    if r2:
        out += ["| Thành viên | Điểm yếu (có số) | Hành động đo được ở vòng 2 | Chỉ số kiểm tra | Vòng 1 | Mục tiêu "
                "| Kết quả vòng 2 | Tỷ lệ đạt |", "| --- | --- | --- | --- | ---: | ---: | ---: | ---: |"]
    else:
        out += ["| Thành viên | Điểm yếu (có số) | Hành động đo được ở vòng 2 | Chỉ số kiểm tra | Vòng 1 | Mục tiêu |",
                "| --- | --- | --- | --- | ---: | ---: |"]
    ratios, warnings = [], []
    for m in members:
        t = targets.get(m, {})
        key = t.get("chi_so", "")
        v1 = parse_num(t.get("vong1")) if parse_num(t.get("vong1")) is not None else r1.metric(m, key) if key else None
        goal = parse_num(t.get("muc_tieu"))
        if not key or goal is None:
            warnings.append(f"{m}: chưa chốt chỉ số và mục tiêu (cần chốt trước vòng 2)")
        elif v1 is not None and math.isclose(goal, v1):
            warnings.append(f"{m}: mục tiêu bằng số vòng 1, rubric tính 0")
        elif v1 is not None and r1.metric(m, key) is not None and goal > v1:
            warnings.append(f"{m}: `{key}` càng thấp càng tốt nhưng mục tiêu {fmt(goal)} cao hơn vòng 1 {fmt(v1)}")
        cells = [m, t.get("diem_yeu", ""), t.get("hanh_dong", ""), f"`{key}`" if key else "", fmt(v1), fmt(goal)]
        if r2:
            v2 = parse_num(t.get("vong2")) if parse_num(t.get("vong2")) is not None else r2.metric(m, key) if key else None
            ratio = improvement(v1, goal, v2)
            ratios.append(ratio)
            if v2 is None and key:
                warnings.append(f"{m}: thiếu số vòng 2 cho `{key}`, rubric tính 0")
            cells += [fmt(v2), f"{ratio:.0%}"]
        out.append("| " + " | ".join(cells) + " |")
    out.append("")
    if r2:
        score = 7 * sum(ratios) / len(members) if members else 0.0
        out += [f"**Điểm cải thiện của nhóm = 7 × trung bình tỷ lệ đạt = 7 × "
                f"{fmt(sum(ratios) / len(members), 3)} = {fmt(score)} / 7.**",
                "Tỷ lệ đạt = (vòng 2 − vòng 1) / (mục tiêu − vòng 1), giới hạn 0…1; giữ nguyên, xấu đi hoặc thiếu "
                "số liệu tính 0 (RUBRIC.md).", ""]

    out += ["## Lỗi lặp lại cả nhóm → đề xuất đổi quy tắc đã gửi", "",
            "| Mã lỗi | Số lần (vòng 1) | Quy tắc liên quan | Mã đề xuất đổi quy tắc |", "| --- | ---: | --- | --- |"]
    totals = Counter()
    for (_, code), n in list(r1.author.items()) + list(r1.missed.items()) + list(r1.added.items()):
        totals[code] += n
    group_rows = Counter(r["ma_loi"] for r in r1.rows)
    for code, n in group_rows.most_common():
        rule = RULE_OF_CODE.get(code, "")
        linked = ", ".join(f"{c['de_xuat_id']} ({c['trang_thai']})" for c in crs if c["rule_id"] == rule)
        out.append(f"| {code} | {n} | {rule} | {linked} |")
    out += ["", "Số lần = số dòng nhật ký vòng 1 mang mã đó (cả lượt 2 và lượt 3).", ""]

    if r2:
        def per10(rnd):
            boxes = sum(b for b in rnd.boxes.values() if b)
            return fmt(10 * len(rnd.rows) / boxes) if boxes else "—"
        out += ["## Kết luận có số (điền 3 dòng)", "",
                f"Số gợi ý: vòng 1 có {len(r1.rows)} dòng lỗi ({per10(r1)} / 10 hộp), vòng 2 có {len(r2.rows)} dòng "
                f"({per10(r2)} / 10 hộp). Bỏ lọt sau K1: {sum(r1.missed.values())} → {sum(r2.missed.values())}. "
                f"Gây thêm bởi K1: {sum(r1.added.values())} → {sum(r2.added.values())}.", "",
                "1. ", "2. ", "3. ", ""]
    out += ["## Lưu ý", "", "Báo cáo này là phản hồi nghề nghiệp, không dùng để xếp hạng người gán hoặc người kiểm.", ""]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(out), encoding="utf-8")
    print(f"Đã ghi {args.out}")
    for w in warnings:
        print(f"  ! {w}")


if __name__ == "__main__":
    main()
