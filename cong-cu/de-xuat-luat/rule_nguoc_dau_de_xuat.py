NGUOC_DAU_RADIUS = 20.0      # m, xét các xe trong bán kính này (12 → 20: bắt cả xe đầu/cuối hàng)
NGUOC_DAU_LANE = 1.5         # m, lệch ngang tối đa để coi là cùng làn (2,5 → 1,5: tránh làn ngược bên cạnh)
NGUOC_DAU_MIN_OPPOSITE = 2   # cần ít nhất 2 xe cùng làn ngược với hộp
NGUOC_DAU_SHARE = 0.75       # và ≥ 75% xe cùng làn ngược với hộp (thay cho "100%")


def rule_nguoc_dau(box, ctx):
    if box["cls"] not in VEHICLES:
        return []
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    par = [o for o in ctx.neighbors(box, NGUOC_DAU_RADIUS) if o["cls"] in VEHICLES
           and _angle_diff(o["yaw"], box["yaw"], math.pi) <= math.radians(NGUOC_DAU_PARALLEL)
           and abs(-s * (o["x"] - box["x"]) + c * (o["y"] - box["y"])) <= NGUOC_DAU_LANE]
    opposite = [o for o in par if _angle_diff(o["yaw"], box["yaw"]) > math.pi / 2]
    # Đa số thay vì "tất cả": hai xe ngược liền nhau vẫn bị bắt, xe đúng cạnh chúng không bị cờ
    if len(opposite) >= NGUOC_DAU_MIN_OPPOSITE and len(opposite) >= NGUOC_DAU_SHARE * len(par):
        return ["E1"]
    return []
