import math
from PIL import ImageDraw
import reel as R
from reel import S, clamp, ease_out_back, ease_out_cubic, font, text_center, layout_words, draw_words
import numpy as np

INK = (40, 22, 12)
COPPER = (214, 128, 64); RIM = (150, 80, 36); FACE = (232, 152, 86); SHINE = (255, 222, 180); LIMB = (236, 186, 140)


def draw_coin(d, cx, cy, r, t=0.0, talk=0.0, blink=False, mood="smile", wave=0.0, alpha=255, legs=True):
    A = lambda c, a=alpha: tuple(c) + (a,)
    ow = S(max(3, r * 0.05))
    # legs + shoes
    if legs:
        for sx in (-1, 1):
            lx = cx + sx * r * 0.35
            d.line([S(lx), S(cy + r * 0.9), S(lx + sx * r * 0.05), S(cy + r * 1.35)], fill=A(LIMB), width=S(r * 0.09))
            d.ellipse([S(lx + sx * r * 0.05 - r * 0.2), S(cy + r * 1.27), S(lx + sx * r * 0.05 + r * 0.2), S(cy + r * 1.45)], fill=A((232, 76, 86)), outline=A(INK), width=S(2))
    def arm(sx, raised):
        ax, ay = cx + sx * r * 0.95, cy + r * 0.12
        if raised:
            ang = math.radians(-15 - 55 * wave)
            hx, hy = ax + math.cos(ang) * r * 0.6, ay + math.sin(ang) * r * 0.6
        else:
            hx, hy = ax + sx * r * 0.32, ay + r * 0.38
        d.line([S(ax), S(ay), S(hx), S(hy)], fill=A(LIMB), width=S(r * 0.09))
        d.ellipse([S(hx - r * 0.13), S(hy - r * 0.13), S(hx + r * 0.13), S(hy + r * 0.13)], fill=A((250, 250, 250)), outline=A(INK), width=S(2))
    arm(-1, False)
    if wave <= 0.02: arm(1, False)
    # coin body: edge (thickness) then face
    d.ellipse([S(cx - r), S(cy - r + r * 0.06), S(cx + r), S(cy + r + r * 0.06)], fill=A(RIM), outline=A(INK), width=ow)
    d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill=A(COPPER), outline=A(INK), width=ow)
    d.ellipse([S(cx - r * 0.84), S(cy - r * 0.84), S(cx + r * 0.84), S(cy + r * 0.84)], fill=A(FACE), outline=A(RIM), width=S(max(2, r * 0.035)))
    # rim ridges
    for k in range(36):
        a = k * math.pi * 2 / 36
        x0, y0 = cx + math.cos(a) * r * 0.88, cy + math.sin(a) * r * 0.88
        x1, y1 = cx + math.cos(a) * r * 0.97, cy + math.sin(a) * r * 0.97
        d.line([S(x0), S(y0), S(x1), S(y1)], fill=A(RIM, int(alpha * 0.7)), width=S(max(1, r * 0.018)))
    # shine
    d.arc([S(cx - r * 0.72), S(cy - r * 0.72), S(cx + r * 0.72), S(cy + r * 0.72)], 200, 250, fill=A(SHINE, int(alpha * 0.9)), width=S(r * 0.07))
    d.ellipse([S(cx - r * 0.62), S(cy - r * 0.62), S(cx - r * 0.5), S(cy - r * 0.5)], fill=A(SHINE))
    if wave > 0.02: arm(1, True)
    # blush
    for sx in (-1, 1):
        d.ellipse([S(cx + sx * r * 0.45 - r * 0.13), S(cy + r * 0.18), S(cx + sx * r * 0.45 + r * 0.13), S(cy + r * 0.32)], fill=(240, 110, 110, int(alpha * 0.45)))
    # eyes
    ey = cy - r * 0.1; er = r * (0.17 if mood == "shock" else 0.14)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.3
        if blink:
            d.arc([S(ex - er), S(ey - er * 0.6), S(ex + er), S(ey + er * 0.6)], 200, 340, fill=A(INK), width=S(max(2, r * 0.04)))
        else:
            d.ellipse([S(ex - er), S(ey - er * 1.15), S(ex + er), S(ey + er * 1.15)], fill=A((255, 255, 255)), outline=A(INK), width=S(2))
            pr = er * 0.6
            d.ellipse([S(ex - pr), S(ey - pr * 0.9), S(ex + pr), S(ey + pr * 1.3)], fill=A(INK))
            d.ellipse([S(ex - pr * 0.1), S(ey - pr * 0.6), S(ex + pr * 0.45), S(ey - pr * 0.05)], fill=A((255, 255, 255)))
        by = ey - r * (0.33 if mood == "shock" else 0.27)
        tilt = sx * r * 0.04 if mood == "smug" else 0
        d.line([S(ex - er), S(by + tilt), S(ex + er), S(by - tilt)], fill=A(INK), width=S(max(2, r * 0.045)))
    # mouth
    my = cy + r * 0.38
    if talk > 0.05:
        h = r * (0.06 + 0.26 * talk); w = r * (0.17 + 0.06 * talk)
        d.ellipse([S(cx - w), S(my - h * 0.5), S(cx + w), S(my + h * 0.5)], fill=A((110, 30, 40)), outline=A(INK), width=S(2))
        if h > r * 0.14:
            d.chord([S(cx - w * 0.7), S(my), S(cx + w * 0.7), S(my + h * 0.5)], 0, 180, fill=A((235, 110, 125)))
    elif mood == "shock":
        d.ellipse([S(cx - r * 0.12), S(my - r * 0.12), S(cx + r * 0.12), S(my + r * 0.12)], fill=A((110, 30, 40)), outline=A(INK), width=S(2))
    else:
        d.arc([S(cx - r * 0.24), S(my - r * 0.2), S(cx + r * 0.24), S(my + r * 0.1)], 20, 160, fill=A(INK), width=S(max(2, r * 0.05)))


def env_at(m, local):
    env = m.get("env") or []
    i = int(local * 30)
    return env[i] if 0 <= i < len(env) else 0.0


def speaking(lines, t):
    for m in lines:
        if m["at"] <= t < m["at"] + m["dur"]:
            return m, t - m["at"]
    return None, 0


def coin_at(d, cx, cy, r, t, lines, mood="smile", enter=True):
    m, local = speaking(lines, t)
    talk = env_at(m, local) if m else 0.0
    ent = ease_out_back(t / 0.45) if enter else 1
    bob = (8 * abs(math.sin(t * 8)) if m else 4 * math.sin(t * 2.2)) * r / 170
    mood_now = mood
    for l in lines:
        if l["at"] <= t and l.get("mood"): mood_now = l["mood"]
    blink = t > 0.8 and t % 3.3 < 0.12
    wave = (0.5 + 0.5 * math.sin(t * 6)) if m and m.get("wave", True) else 0
    draw_coin(d, cx, cy + (1 - clamp(ent, 0, 1.1)) * 260 - bob, r * clamp(ent, 0.01, 1.08), t=t, talk=talk, blink=blink, mood=mood_now, wave=wave)


def scene_host(ctx, sc, t, layer):
    """Penny centre stage, speech bubble above her with karaoke text."""
    d = ImageDraw.Draw(layer); th = ctx.th
    instant = sc.get("instant", False)   # first frame fully drawn: no entrance animations
    if sc.get("title"):
        draw_words(layer, sc["title"], sc.get("title_size", 78), 540, 300, t, ctx, path=R.F_BLACK, max_w=940,
                   start=-2.0 if instant else 0.0)
    lines = sc["lines"]
    coin_at(d, 540, sc.get("coin_y", 1060), sc.get("coin_r", 165), t, lines, enter=not instant)
    m, local = speaking(lines, t)
    if m is None:
        past = [l for l in lines if l["at"] <= t]
        m = past[-1] if past else None; local = (t - m["at"]) if m else 0
        if m is None and instant and lines:
            m, local = lines[0], 0.35
    if m and sc.get("bubble", True):
        fm = font(R.F_BOLD, S(50))
        rows, rh, sp = layout_words([m["text"]], fm, S(800))
        bh = len(rows) * rh / R.SS + 46
        bw = max(sum(w for _, _, w in r_) + sp * (len(r_) - 1) for r_ in rows) / R.SS + 64
        y0 = sc.get("bubble_y", 690) - bh
        p = ease_out_back(local / 0.3); s_ = clamp(p, 0, 1.08)
        if s_ > 0.08:
            x0, x1 = 540 - bw / 2 * s_, 540 + bw / 2 * s_
            d.rounded_rectangle([S(x0), S(y0), S(x1), S(y0 + bh)], radius=S(36), fill=(250, 246, 240, 255))
            d.polygon([(S(515), S(y0 + bh - 2)), (S(565), S(y0 + bh - 2)), (S(540), S(y0 + bh + 34))], fill=(250, 246, 240, 255))
        if p > 0.7:
            words = [w for r_ in rows for w, _, _ in r_]
            lens = np.cumsum([len(w) + 1 for w in words]); lens = lens / lens[-1]
            frac = local / max(0.1, m["dur"])
            yy = S(y0 + 23); k = 0
            for r_ in rows:
                row_w = sum(w for _, _, w in r_) + sp * (len(r_) - 1)
                xx = S(540) - row_w / 2
                for w, hl, ww in r_:
                    spoken = frac >= (lens[k - 1] if k else 0) - 0.02
                    col = th["accent"] if hl else (20, 24, 32)
                    if hl: col = (30, 150, 100)
                    d.text((xx, yy), w, font=fm, fill=col + (255 if spoken else 90,))
                    xx += ww + sp; k += 1
                yy += rh


def _check(d, cx, cy, s, col, ok=True):
    if ok:
        d.line([S(cx - s), S(cy), S(cx - s * 0.3), S(cy + s * 0.7), S(cx + s), S(cy - s * 0.7)], fill=col, width=S(s * 0.35), joint="curve")
    else:
        d.line([S(cx - s * 0.75), S(cy - s * 0.75), S(cx + s * 0.75), S(cy + s * 0.75)], fill=col, width=S(s * 0.35))
        d.line([S(cx - s * 0.75), S(cy + s * 0.75), S(cx + s * 0.75), S(cy - s * 0.75)], fill=col, width=S(s * 0.35))


def scene_versus(ctx, sc, t, layer):
    """Two-column comparison; rows pop in at their 'at' times; mini Penny at bottom."""
    d = ImageDraw.Draw(layer); th = ctx.th
    L, Rr = ctx.col(sc.get("left_color", "accent3")), ctx.col(sc.get("right_color", "accent"))
    hp = ease_out_back(t / 0.4)
    fh = font(R.F_BLACK, S(58))
    if hp > 0:
        a = int(255 * clamp(hp))
        for x, txt, col in ((300, sc["left"], L), (780, sc["right"], Rr)):
            d.rounded_rectangle([S(x - 210), S(280), S(x + 210), S(380)], radius=S(50), fill=col + (a,))
            text_center(d, (S(x), S(330)), txt, fh, th["bg"] + (a,))
        text_center(d, (S(540), S(330)), "vs", font(R.F_BLACK, S(40)), th["muted"] + (a,))
    fl = font(R.F_SEMI, S(30)); fv = font(R.F_BLACK, S(46)); fs = font(R.F_SEMI, S(30))
    y = 440
    for row in sc["rows"]:
        p = ease_out_back((t - row["at"]) / 0.35)
        if p <= 0: break
        a = int(255 * clamp(p))
        hi = row["at"] <= t < row["at"] + row.get("dur", 2.5)
        d.rounded_rectangle([S(70), S(y), S(1010), S(y + 196)], radius=S(26), fill=(th["grid"] if not hi else tuple(min(255, c + 14) for c in th["grid"])) + (a,),
                            outline=(th["accent2"] + (a,)) if hi else None, width=S(3))
        text_center(d, (S(540), S(y + 32)), row["label"].upper(), fl, th["muted"] + (a,))
        d.line([S(540), S(y + 64), S(540), S(y + 176)], fill=th["bg"] + (a,), width=S(3))
        for x, key, col in ((300, "l", L), (780, "r", Rr)):
            val = row[key]; sub = row.get(key + "_sub")
            off = (1 - clamp(p)) * (-60 if key == "l" else 60)
            if isinstance(val, bool):
                _check(d, x + off, y + 118, 30, (col if val else (240, 90, 100)) + (a,), ok=val)
                if sub: text_center(d, (S(x + off), S(y + 172)), sub, fs, th["fg"] + (a,))
            else:
                text_center(d, (S(x + off), S(y + (104 if sub else 118))), val, fv, col + (a,))
                if sub: text_center(d, (S(x + off), S(y + 154)), sub, fs, th["fg"] + (a,))
        y += 216
    coin_at(d, sc.get("coin_x", 950), sc.get("coin_y", 1300), sc.get("coin_r", 70), t, sc.get("lines", []), enter=False)


def _fit_font(text, size, max_w):
    f = font(R.F_BLACK, S(size))
    while f.getlength(text) > S(max_w) and size > 40:
        size -= 6; f = font(R.F_BLACK, S(size))
    return f, size


def scene_hook(ctx, sc, t, layer):
    """Attention-grabbing opener (1.5-3 s). Frame 0 is already striking.
    style "slam": a huge number crashes in with shake + bass hit, Penny reacts.
    style "buzzer": Penny states a myth, then a buzzer + red X stamps WRONG."""
    d = ImageDraw.Draw(layer); th = ctx.th
    style = sc.get("style", "slam")
    lines = sc.get("lines", [])
    if style == "slam":
        k = clamp(t / 0.22)
        scale = 1.35 - 0.35 * ease_out_back(k, 2.2)
        size = sc.get("size", 260) * scale
        f, _ = _fit_font(sc["big"], size, 980)
        col = ctx.col(sc.get("color", "accent4"))
        text_center(d, (S(540), S(sc.get("big_y", 640))), sc["big"], f, col + (255,))
        if sc.get("sub"):
            draw_words(layer, sc["sub"], sc.get("sub_size", 64), 540, sc.get("sub_y", 800), t, ctx, path=R.F_BLACK,
                       start=-2.0 if sc.get("sub_instant", True) else 0.15, max_w=940)
        # burst lines around the number for the first moments
        if t < 0.6:
            a = int(255 * (1 - t / 0.6))
            for i in range(12):
                ang = i * math.pi / 6 + 0.2
                r0, r1 = 330 + 80 * (t / 0.6), 420 + 140 * (t / 0.6)
                d.line([S(540 + math.cos(ang) * r0), S(640 + math.sin(ang) * r0 * 0.7),
                        S(540 + math.cos(ang) * r1), S(640 + math.sin(ang) * r1 * 0.7)], fill=th["accent2"] + (a,), width=S(10))
        coin_at(d, sc.get("coin_x", 540), sc.get("coin_y", 1180), sc.get("coin_r", 140), t, lines, mood="shock", enter=False)
    else:  # buzzer
        buzz = sc.get("buzz", 1.6)
        coin_at(d, 540, sc.get("coin_y", 1100), sc.get("coin_r", 165), t, lines, mood="smug" if t < buzz else "shock", enter=False)
        m = lines[0] if lines else None
        if m:
            fm = font(R.F_BOLD, S(54))
            rows, rh, sp = layout_words([m["text"]], fm, S(820))
            bh = len(rows) * rh / R.SS + 46
            bw = max(sum(w for _, _, w in r_) + sp * (len(r_) - 1) for r_ in rows) / R.SS + 64
            y0 = 760 - bh
            d.rounded_rectangle([S(540 - bw / 2), S(y0), S(540 + bw / 2), S(y0 + bh)], radius=S(36), fill=(250, 246, 240, 255))
            d.polygon([(S(515), S(y0 + bh - 2)), (S(565), S(y0 + bh - 2)), (S(540), S(y0 + bh + 34))], fill=(250, 246, 240, 255))
            yy = S(y0 + 23)
            for r_ in rows:
                row_w = sum(w for _, _, w in r_) + sp * (len(r_) - 1)
                xx = S(540) - row_w / 2
                for w, hl, ww in r_:
                    d.text((xx, yy), w, font=fm, fill=((30, 150, 100) if hl else (20, 24, 32)) + (255,)); xx += ww + sp
                yy += rh
        if sc.get("title"):
            draw_words(layer, sc["title"], sc.get("title_size", 70), 540, 300, t, ctx, path=R.F_BLACK, start=-2.0, max_w=940)
        if t >= buzz:
            k = clamp((t - buzz) / 0.18)
            s_ = 1.6 - 0.6 * ease_out_back(k, 2.0)
            red = (235, 64, 80)
            cx, cy, r = 540, 860, 300 * s_
            w = S(46 * s_)
            d.line([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill=red + (235,), width=w)
            d.line([S(cx - r), S(cy + r), S(cx + r), S(cy - r)], fill=red + (235,), width=w)
            f, _ = _fit_font("WRONG", 170 * s_, 900)
            # stamp box
            tw = f.getlength("WRONG") / R.SS
            d.rounded_rectangle([S(540 - tw / 2 - 30), S(cy - 120 * s_), S(540 + tw / 2 + 30), S(cy + 120 * s_)],
                                radius=S(24), outline=red + (255,), width=S(14 * s_), fill=(13, 17, 23, 200))
            text_center(d, (S(540), S(cy)), "WRONG", f, red + (255,))
