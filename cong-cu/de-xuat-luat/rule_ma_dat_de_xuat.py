MA_DAT_ABOVE = 0.3             # m trên mặt đường
MA_DAT_MIN_ABOVE_PTS = 5       # < 5 điểm trên mặt đường → hộp ma mặt đất
MA_DAT_MAX_ABOVE_RATIO = 0.20  # < 20% điểm trong hộp nằm trên mặt đường → gần như toàn mặt đất
MA_DAT_MAX_BELOW_GROUND = 0.5  # m; nếu p5(z) trong hộp thấp hơn ground_z quá ngưỡng này, ground_z bị nhiễu vật cao
# ĐX-02 (cho_duyet trong cr_form.csv): chỉ đặt MA_DAT_EGO_RADIUS = 2.5 khi ĐX-02 được Coach duyệt
MA_DAT_EGO_RADIUS = 0.0


def rule_ma_dat(box, ctx):
    if MA_DAT_EGO_RADIUS > 0 and math.hypot(box["x"], box["y"]) < MA_DAT_EGO_RADIUS:
        return ["E6"]
    pts = ctx.points_in_box(box)
    if len(pts) < 5:  # đã do R_PTS bắt
        return []
    ground = ctx.ground_z(box)
    bottom = box["z"] - box["h"] / 2
    top = box["z"] + box["h"] / 2
    # Tránh ground_z bị nhiễu tường/cây/cầu vượt cao hơn vật (như r1_L1_T s01f18 #18317: 457 điểm, ground=+1,21 m > top=-0,34 m)
    if ground is None or ground >= top or float(np.percentile(pts[:, 2], 5)) < ground - MA_DAT_MAX_BELOW_GROUND:
        floor = bottom + MA_DAT_ABOVE
    else:
        floor = ground + MA_DAT_ABOVE
    n_above = int(np.count_nonzero(pts[:, 2] > floor))
    if n_above < MA_DAT_MIN_ABOVE_PTS or n_above / len(pts) < MA_DAT_MAX_ABOVE_RATIO:
        return ["E6"]
    return []
