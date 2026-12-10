TRUNG_IOU = 0.3
# Đơn đổi yêu cầu B (Cyclist tách thành hộp người + hộp xe): đặt TRUNG_BO_QUA_CAP = {frozenset({"Pedestrian", "Cyclist"})}
TRUNG_BO_QUA_CAP = set()


def _id_key(ident):
    """ID CVAT là số: so theo số để '10' > '9'; ID không phải số thì so theo chuỗi."""
    ident = str(ident)
    return (0, int(ident), "") if ident.isdigit() else (1, 0, ident)


def rule_trung(box, ctx):
    mine = None
    for other in ctx.neighbors(box, box["l"] + 20):
        if frozenset({box["cls"], other["cls"]}) in TRUNG_BO_QUA_CAP:
            continue
        if bev_iou(box, other) > TRUNG_IOU:
            mine = len(ctx.points_in_box(box)) if mine is None else mine
            theirs = len(ctx.points_in_box(other))
            # Gắn cờ hộp "thừa": ít điểm hơn; bằng nhau (hộp trùng khít) thì hộp có ID lớn hơn,
            # tức hộp được thêm sau
            if mine < theirs or (mine == theirs and _id_key(box["id"]) > _id_key(other["id"])):
                return ["E6"]
    return []
