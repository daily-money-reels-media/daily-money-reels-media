"""story.py - fully animated story scenes for the reels.
Scene type "story": a world background, actors (Penny the coin, Bill the dollar bill) that move, talk with
lip sync and react, speech bubbles over the speaker, and story props (shopping bags, phone with pop-up
notifications, flipping wall calendar, big pop-text, a 100-dot people grid, sticky note)."""
import math
from PIL import ImageDraw
import numpy as np
import reel as R
from reel import S, clamp, ease_out_back, ease_out_cubic, ease_in_out, font, text_center, layout_words, draw_words
import coin

INK = (40, 22, 12)


# ---------------- Bill, the dollar bill ----------------
def draw_bill(d, cx, cy, r, t=0.0, talk=0.0, blink=False, mood="smile", wave=0.0, alpha=255):
    A = lambda c, a=alpha: tuple(c) + (a,)
    G, G2, G3, LIMB = (126, 190, 120), (84, 140, 86), (176, 220, 164), (236, 220, 190)
    w, h = r * 1.15, r * 0.72
    ow = S(max(3, r * 0.05))
    for sx in (-1, 1):   # legs
        lx = cx + sx * r * 0.38
        d.line([S(lx), S(cy + h * 0.9), S(lx + sx * r * 0.04), S(cy + h + r * 0.55)], fill=A(LIMB), width=S(r * 0.09))
        d.ellipse([S(lx + sx * r * 0.04 - r * 0.2), S(cy + h + r * 0.47), S(lx + sx * r * 0.04 + r * 0.2), S(cy + h + r * 0.65)],
                  fill=A((70, 110, 230)), outline=A(INK), width=S(2))

    def arm(sx, raised):
        ax, ay = cx + sx * w * 0.98, cy + h * 0.1
        if raised:
            ang = math.radians(-15 - 55 * wave)
            hx, hy = ax + math.cos(ang) * r * 0.6, ay + math.sin(ang) * r * 0.6
        else:
            hx, hy = ax + sx * r * 0.3, ay + r * 0.42
        d.line([S(ax), S(ay), S(hx), S(hy)], fill=A(LIMB), width=S(r * 0.09))
        d.ellipse([S(hx - r * 0.13), S(hy - r * 0.13), S(hx + r * 0.13), S(hy + r * 0.13)], fill=A((250, 250, 250)), outline=A(INK), width=S(2))
    arm(-1, False)
    if wave <= 0.02:
        arm(1, False)
    # body
    d.rounded_rectangle([S(cx - w), S(cy - h + r * 0.05), S(cx + w), S(cy + h + r * 0.05)], radius=S(r * 0.12), fill=A(G2), outline=A(INK), width=ow)
    d.rounded_rectangle([S(cx - w), S(cy - h), S(cx + w), S(cy + h)], radius=S(r * 0.12), fill=A(G), outline=A(INK), width=ow)
    d.rounded_rectangle([S(cx - w * 0.9), S(cy - h * 0.84), S(cx + w * 0.9), S(cy + h * 0.84)], radius=S(r * 0.08), outline=A(G2), width=S(max(2, r * 0.03)))
    fd = font(R.F_BLACK, S(r * 0.3))
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        text_center(d, (S(cx + sx * w * 0.74), S(cy + sy * h * 0.62)), "$", fd, A(G2))
    d.ellipse([S(cx - r * 0.62), S(cy - h * 0.82), S(cx + r * 0.62), S(cy + h * 0.82)], fill=A(G3), outline=A(G2), width=S(max(2, r * 0.03)))
    if wave > 0.02:
        arm(1, True)
    # face
    ey = cy - h * 0.18; er = r * (0.15 if mood == "shock" else 0.12)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.24
        if blink:
            d.arc([S(ex - er), S(ey - er * 0.6), S(ex + er), S(ey + er * 0.6)], 200, 340, fill=A(INK), width=S(max(2, r * 0.04)))
        else:
            d.ellipse([S(ex - er), S(ey - er * 1.15), S(ex + er), S(ey + er * 1.15)], fill=A((255, 255, 255)), outline=A(INK), width=S(2))
            pr = er * 0.6
            d.ellipse([S(ex - pr), S(ey - pr * 0.9), S(ex + pr), S(ey + pr * 1.3)], fill=A(INK))
            d.ellipse([S(ex - pr * 0.1), S(ey - pr * 0.6), S(ex + pr * 0.45), S(ey - pr * 0.05)], fill=A((255, 255, 255)))
        by = ey - r * (0.3 if mood == "shock" else 0.23)
        tilt = sx * r * 0.05 if mood == "smug" else (-sx * r * 0.05 if mood == "worried" else 0)
        d.line([S(ex - er), S(by + tilt), S(ex + er), S(by - tilt)], fill=A(INK), width=S(max(2, r * 0.045)))
    my = cy + h * 0.36
    if talk > 0.05:
        hh = r * (0.05 + 0.22 * talk); ww = r * (0.15 + 0.05 * talk)
        d.ellipse([S(cx - ww), S(my - hh * 0.5), S(cx + ww), S(my + hh * 0.5)], fill=A((110, 30, 40)), outline=A(INK), width=S(2))
    elif mood in ("shock", "worried"):
        d.ellipse([S(cx - r * 0.1), S(my - r * 0.08), S(cx + r * 0.1), S(my + r * 0.1)], fill=A((110, 30, 40)), outline=A(INK), width=S(2))
    else:
        d.arc([S(cx - r * 0.22), S(my - r * 0.16), S(cx + r * 0.22), S(my + r * 0.1)], 20, 160, fill=A(INK), width=S(max(2, r * 0.05)))
    if mood in ("shock", "worried"):   # sweat drop
        dx, dy = cx + w * 0.78, cy - h * 0.7 + (t * 40) % 30
        d.polygon([(S(dx), S(dy - r * 0.2)), (S(dx - r * 0.09), S(dy)), (S(dx + r * 0.09), S(dy))], fill=A((120, 200, 255)))
        d.ellipse([S(dx - r * 0.09), S(dy - r * 0.07), S(dx + r * 0.09), S(dy + r * 0.11)], fill=A((120, 200, 255)))


# ---------------- backgrounds ----------------
def bg_store(d, t, reg="PAY IN 4"):
    d.rectangle([0, 0, S(1080), S(1920)], fill=(250, 238, 220, 255))
    d.rectangle([0, S(1330), S(1080), S(1920)], fill=(214, 190, 160, 255))
    for i in range(0, 1080, 120):
        d.line([S(i), S(1330), S(i - 200), S(1920)], fill=(196, 170, 140, 255), width=S(3))
    cols = [(230, 90, 90), (90, 160, 230), (250, 190, 80), (120, 200, 140), (190, 120, 220)]
    for row, y in enumerate((300, 520, 740)):
        d.rectangle([S(40), S(y + 150), S(1040), S(y + 168)], fill=(150, 110, 80, 255))
        x = 60
        k = row
        while x < 1000:
            wbox = 70 + (k * 37) % 60; hbox = 90 + (k * 53) % 50
            d.rounded_rectangle([S(x), S(y + 150 - hbox), S(x + wbox), S(y + 150)], radius=S(8), fill=cols[k % 5] + (255,))
            x += wbox + 14; k += 1
    # counter + register
    d.rounded_rectangle([S(560), S(1000), S(1080), S(1340)], radius=S(16), fill=(120, 84, 60, 255))
    d.rectangle([S(560), S(1000), S(1080), S(1040)], fill=(150, 110, 80, 255))
    d.rounded_rectangle([S(820), S(860), S(1010), S(1000)], radius=S(14), fill=(70, 74, 86, 255))
    d.rounded_rectangle([S(840), S(880), S(990), S(930)], radius=S(8), fill=(140, 230, 170, 255))
    text_center(d, (S(915), S(905)), reg, font(R.F_BLACK, S(26)), (30, 60, 40, 255))
    # garland
    for i in range(12):
        x = 40 + i * 90
        d.ellipse([S(x), S(150 + 20 * math.sin(i)), S(x + 30), S(180 + 20 * math.sin(i))], fill=cols[i % 5] + (255,))


def bg_home(d, t):
    d.rectangle([0, 0, S(1080), S(1920)], fill=(232, 228, 244, 255))
    d.rectangle([0, S(1330), S(1080), S(1920)], fill=(190, 160, 130, 255))
    for i in range(0, 1080, 90):
        d.line([S(i), S(1330), S(i), S(1920)], fill=(176, 146, 118, 255), width=S(3))
    # window with snow
    d.rounded_rectangle([S(80), S(280), S(420), S(640)], radius=S(12), fill=(120, 150, 210, 255), outline=(255, 255, 255, 255), width=S(14))
    d.line([S(250), S(280), S(250), S(640)], fill=(255, 255, 255, 255), width=S(10))
    d.line([S(80), S(460), S(420), S(460)], fill=(255, 255, 255, 255), width=S(10))
    rng = np.random.default_rng(3)
    for k in range(26):
        sx = 100 + rng.random() * 300; sy = 290 + ((rng.random() * 340 + t * 60) % 340)
        d.ellipse([S(sx), S(sy), S(sx + 8), S(sy + 8)], fill=(255, 255, 255, 230))
    # couch
    d.rounded_rectangle([S(60), S(1120), S(520), S(1340)], radius=S(40), fill=(200, 110, 110, 255))
    d.rounded_rectangle([S(60), S(1040), S(520), S(1160)], radius=S(40), fill=(220, 130, 130, 255))


def bg_plain(d, t, ctx):
    d.rectangle([0, 0, S(1080), S(1920)], fill=ctx.th["bg"] + (255,))


# ---------------- props ----------------
def prop_bags(d, p, t):
    cols = [(230, 90, 90), (90, 160, 230), (250, 190, 80), (120, 200, 140), (190, 120, 220)]
    for i, tt in enumerate(p["times"]):
        if t < tt:
            continue
        k = clamp((t - tt) / 0.35)
        x = p["x"] + i * p.get("dx", 70) + (i % 2) * 20
        y_end = p["y"] - (i // 3) * 120
        y = y_end - 500 * (1 - ease_out_back(k, 1.4))
        w, h = 120, 140
        c = cols[i % 5]
        d.polygon([(S(x - w / 2), S(y - h)), (S(x + w / 2), S(y - h)), (S(x + w / 2 + 10), S(y)), (S(x - w / 2 - 10), S(y))], fill=c + (255,), outline=INK + (255,))
        d.arc([S(x - 30), S(y - h - 50), S(x + 30), S(y - h + 20)], 180, 360, fill=INK + (255,), width=S(8))


def prop_pop(d, layer, ctx, p, t):
    if t < p["t"] or t > p.get("until", 999):
        return
    k = ease_out_back(clamp((t - p["t"]) / 0.3), 2.0)
    size = p.get("size", 110) * (0.4 + 0.6 * k)
    f = font(R.F_BLACK, S(size))
    col = ctx.col(p.get("color", "accent2"))
    txt = p["text"]
    if p.get("box", True):
        tw = f.getlength(txt) / R.SS
        d.rounded_rectangle([S(p["x"] - tw / 2 - 30), S(p["y"] - size * 0.7), S(p["x"] + tw / 2 + 30), S(p["y"] + size * 0.7)],
                            radius=S(30), fill=(20, 24, 32, 235))
    text_center(d, (S(p["x"]), S(p["y"])), txt, f, col + (255,))
    if p.get("sub") and t > p["t"] + 0.3:
        text_center(d, (S(p["x"]), S(p["y"] + size * 0.95)), p["sub"], font(R.F_BOLD, S(p.get("sub_size", 40))), (30, 30, 40, 255) if p.get("sub_dark") else (255, 255, 255, 255))


def prop_phone(d, ctx, p, t):
    if t < p.get("t0", 0):
        return
    k = ease_out_back(clamp((t - p.get("t0", 0)) / 0.35), 1.6)
    x, y = p["x"], p["y"] + (1 - k) * 900
    w, h = p.get("w", 440), p.get("h", 800)
    shake = 0
    for n in p["notes"]:
        if p.get("style") == "due" and 0 <= t - n["t"] < 0.3:
            shake = 10 * math.sin((t - n["t"]) * 90)
    x += shake
    d.rounded_rectangle([S(x - w / 2), S(y - h / 2), S(x + w / 2), S(y + h / 2)], radius=S(60), fill=(25, 25, 30, 255))
    d.rounded_rectangle([S(x - w / 2 + 18), S(y - h / 2 + 18), S(x + w / 2 - 18), S(y + h / 2 - 18)], radius=S(46), fill=(245, 245, 250, 255))
    d.rounded_rectangle([S(x - 60), S(y - h / 2 + 30), S(x + 60), S(y - h / 2 + 56)], radius=S(13), fill=(25, 25, 30, 255))
    if p.get("header"):
        text_center(d, (S(x), S(y - h / 2 + 100)), p["header"], font(R.F_BLACK, S(36)), (40, 40, 50, 255))
    cy = y - h / 2 + 160
    ft = font(R.F_BLACK, S(32)); fs = font(R.F_SEMI, S(28))
    for n in p["notes"]:
        if t < n["t"]:
            break
        q = ease_out_back(clamp((t - n["t"]) / 0.3), 1.8)
        cw = (w - 70) * clamp(q, 0, 1.05)
        ok = p.get("style") != "due"
        col = (70, 190, 120) if ok else (235, 80, 90)
        d.rounded_rectangle([S(x - cw / 2), S(cy), S(x + cw / 2), S(cy + 120)], radius=S(22), fill=(255, 255, 255, 255), outline=col + (255,), width=S(5))
        if q > 0.6:
            d.text((S(x - (w - 70) / 2 + 26), S(cy + 16)), n["title"], font=ft, fill=col + (255,))
            d.text((S(x - (w - 70) / 2 + 26), S(cy + 64)), n["sub"], font=fs, fill=(60, 60, 70, 255))
        cy += 138


def prop_calendar(d, p, t):
    x, y, w, h = p["x"], p["y"], p.get("w", 380), p.get("h", 420)
    pages = p["pages"]   # [[label, sublabel, t], ...]
    cur = pages[0]
    for pg in pages:
        if t >= pg[2]:
            cur = pg
    d.rectangle([S(x - 4), S(y - h / 2 - 60), S(x + 4), S(y - h / 2)], fill=(120, 90, 70, 255))
    d.rounded_rectangle([S(x - w / 2), S(y - h / 2), S(x + w / 2), S(y + h / 2)], radius=S(24), fill=(255, 255, 255, 255), outline=INK + (255,), width=S(5))
    d.rounded_rectangle([S(x - w / 2), S(y - h / 2), S(x + w / 2), S(y - h / 2 + 110)], radius=S(24), fill=(230, 70, 80, 255))
    text_center(d, (S(x), S(y - h / 2 + 55)), cur[0], font(R.F_BLACK, S(64)), (255, 255, 255, 255))
    text_center(d, (S(x), S(y + 60)), cur[1], font(R.F_BLACK, S(150)), (40, 40, 50, 255))
    for pg in pages[1:]:   # page-flip flap
        dt = t - pg[2]
        if -0.25 < dt < 0:
            k = 1 + dt / 0.25
            fh = h * (1 - k)
            d.rectangle([S(x - w / 2), S(y - h / 2), S(x + w / 2), S(y - h / 2 + fh)], fill=(250, 250, 250, 255), outline=INK + (255,), width=S(3))


def prop_dots(d, ctx, p, t):
    if t < p["t"]:
        return
    n_red = p["red"]
    x0, y0, gap, r = p["x"] - 4.5 * p.get("gap", 66), p["y"], p.get("gap", 66), p.get("r", 22)
    fill_k = clamp((t - p["t"] - 0.3) / p.get("fill_time", 1.4))
    shown = int(fill_k * n_red)
    for i in range(100):
        row, col = divmod(i, 10)
        cx, cy = x0 + col * gap, y0 + row * gap
        a = ease_out_back(clamp((t - p["t"] - i * 0.004) / 0.25), 1.6)
        if a <= 0:
            continue
        rr = r * clamp(a, 0, 1.1)
        c = (235, 80, 90) if i < shown else (210, 214, 222)
        d.ellipse([S(cx - rr), S(cy - rr), S(cx + rr), S(cy + rr)], fill=c + (255,))


def prop_note(d, p, t):
    if t < p["t"]:
        return
    k = ease_out_back(clamp((t - p["t"]) / 0.35), 1.8)
    x, y, w, h = p["x"], p["y"], p.get("w", 640) * k, p.get("h", 420) * k
    d.rectangle([S(x - w / 2 + 10), S(y - h / 2 + 12), S(x + w / 2 + 10), S(y + h / 2 + 12)], fill=(0, 0, 0, 60))
    d.rectangle([S(x - w / 2), S(y - h / 2), S(x + w / 2), S(y + h / 2)], fill=(255, 228, 110, 255))
    if k > 0.8:
        yy = y - h / 2 + 50
        for ln in p["lines"]:
            text_center(d, (S(x), S(yy + 30)), ln, font(R.F_BLACK, S(p.get("size", 48))), (60, 40, 20, 255))
            yy += p.get("size", 48) * 1.5


# ---------------- actors ----------------
def interp_keys(keys, t):
    if t <= keys[0][0]:
        return keys[0][1], keys[0][2], False
    for (t0, x0, y0), (t1, x1, y1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = ease_in_out((t - t0) / max(1e-6, t1 - t0))
            return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, (x0 != x1 or y0 != y1)
    return keys[-1][1], keys[-1][2], False


def env_at(m, local):
    env = m.get("env") or []
    i = int(local * 30)
    return env[i] if 0 <= i < len(env) else 0.0


def draw_actor(d, a, t, lines):
    x, y, moving = interp_keys(a["keys"], t)
    mood = a.get("mood", "smile")
    for mk in a.get("moods", []):
        if t >= mk[0]:
            mood = mk[1]
    talk, speaking = 0.0, False
    for m in lines:
        if m["who"] == a["id"] and m["at"] <= t < m["at"] + m["dur"]:
            talk = env_at(m, t - m["at"]); speaking = True
            if m.get("mood"):
                mood = m["mood"]
    bob = (10 * abs(math.sin(t * 9)) if moving else (7 * abs(math.sin(t * 8)) if speaking else 4 * math.sin(t * 2.2 + len(a["id"]))))
    blink = t > 0.8 and (t + len(a["id"]) * 0.7) % 3.3 < 0.12
    wave = (0.5 + 0.5 * math.sin(t * 6)) if (speaking and a.get("gesture", True)) else 0
    r = a.get("r", 120)
    if a["kind"] == "penny":
        coin.draw_coin(d, x, y - bob, r, t=t, talk=talk, blink=blink, mood=mood, wave=wave)
    else:
        draw_bill(d, x, y - bob, r, t=t, talk=talk, blink=blink, mood=mood, wave=wave)
    return x, y - bob, r


def draw_bubble(d, ctx, m, local, ax, ay, r, kind):
    fm = font(R.F_BOLD, S(48))
    rows, rh, sp = layout_words([m["text"]], fm, S(640))
    bh = len(rows) * rh / R.SS + 44
    bw = max(sum(w for _, _, w in r_) + sp * (len(r_) - 1) for r_ in rows) / R.SS + 60
    top = ay - r * (1.25 if kind == "penny" else 1.0) - 60 - bh
    cx = min(max(ax, bw / 2 + 30), 1080 - bw / 2 - 30)
    p = ease_out_back(local / 0.25); s_ = clamp(p, 0, 1.06)
    if s_ < 0.08:
        return
    x0, x1 = cx - bw / 2 * s_, cx + bw / 2 * s_
    fill = (255, 255, 255, 255)
    d.rounded_rectangle([S(x0), S(top), S(x1), S(top + bh)], radius=S(34), fill=fill, outline=INK + (255,), width=S(4))
    tx = min(max(ax, x0 + 40), x1 - 40)
    d.polygon([(S(tx - 22), S(top + bh - 3)), (S(tx + 22), S(top + bh - 3)), (S(tx), S(top + bh + 34))], fill=fill, outline=None)
    if p > 0.7:
        words = [w for r_ in rows for w, _, _ in r_]
        lens = np.cumsum([len(w) + 1 for w in words]); lens = lens / lens[-1]
        frac = local / max(0.1, m["dur"])
        yy = S(top + 22); k = 0
        for r_ in rows:
            row_w = sum(w for _, _, w in r_) + sp * (len(r_) - 1)
            xx = S(cx) - row_w / 2
            for w, hl, ww in r_:
                spoken = frac >= (lens[k - 1] if k else 0) - 0.02
                col = (30, 150, 100) if hl else (20, 24, 32)
                d.text((xx, yy), w, font=fm, fill=col + (255 if spoken else 90,))
                xx += ww + sp; k += 1
            yy += rh


def scene_story(ctx, sc, t, layer):
    d = ImageDraw.Draw(layer)
    bg = sc.get("bg", "plain")
    if bg == "store":
        bg_store(d, t, sc.get("register_text", "PAY IN 4"))
    elif bg == "home":
        bg_home(d, t)
    else:
        bg_plain(d, t, ctx)
    lines = sc.get("lines", [])
    for p in sc.get("props_back", []):
        _prop(d, layer, ctx, p, t)
    pos = {}
    for a in sc.get("actors", []):
        if t < a.get("enter", -1):
            continue
        pos[a["id"]] = (draw_actor(d, a, t, lines), a["kind"])
    for p in sc.get("props", []):
        _prop(d, layer, ctx, p, t)
    if sc.get("title"):
        draw_words(layer, sc["title"], sc.get("title_size", 70), 540, sc.get("title_y", 240), t, ctx, path=R.F_BLACK,
                   color=tuple(sc.get("title_color", ctx.th["fg"])), start=-2.0 if sc.get("instant") else 0.0, max_w=960)
    for m in lines:
        if m["at"] <= t < m["at"] + m["dur"] + 0.35 and m["who"] in pos and not m.get("no_bubble"):
            (ax, ay, r), kind = pos[m["who"]]
            draw_bubble(d, ctx, m, t - m["at"], ax, ay, r, kind)


def _prop(d, layer, ctx, p, t):
    ty = p["type"]
    if ty == "bags":
        prop_bags(d, p, t)
    elif ty == "pop":
        prop_pop(d, layer, ctx, p, t)
    elif ty == "phone":
        prop_phone(d, ctx, p, t)
    elif ty == "calendar":
        prop_calendar(d, p, t)
    elif ty == "dots":
        prop_dots(d, ctx, p, t)
    elif ty == "note":
        prop_note(d, p, t)
    elif ty == "sweater":
        prop_sweater(d, p, t)
    elif ty == "drawer_cards":
        prop_drawer_cards(d, p, t)


def prop_drawer_cards(d, p, t):
    """A dresser with an open junk drawer; gift cards fly out and land in a fan on top."""
    x, y = p["x"], p["y"]          # dresser top-centre
    d.rounded_rectangle([S(x - 230), S(y), S(x + 230), S(y + 330)], radius=S(14), fill=(150, 104, 70, 255), outline=INK + (255,), width=S(4))
    d.rounded_rectangle([S(x - 200), S(y + 190), S(x + 200), S(y + 300)], radius=S(10), fill=(170, 120, 82, 255), outline=INK + (255,), width=S(3))
    d.ellipse([S(x - 16), S(y + 235), S(x + 16), S(y + 255)], fill=(230, 200, 120, 255))
    # open top drawer
    d.polygon([(S(x - 210), S(y + 40)), (S(x + 210), S(y + 40)), (S(x + 240), S(y + 150)), (S(x - 240), S(y + 150))], fill=(120, 80, 54, 255), outline=INK + (255,))
    d.rectangle([S(x - 240), S(y + 150), S(x + 240), S(y + 175)], fill=(170, 120, 82, 255), outline=INK + (255,), width=S(3))
    cols = [(230, 90, 90), (90, 160, 230), (250, 190, 80), (150, 110, 220)]
    fl = font(R.F_BLACK, S(30))
    for i, c in enumerate(p["cards"]):
        tt = c["t"]
        if t < tt:
            continue
        k = ease_out_back(clamp((t - tt) / 0.45), 1.3)
        sx, sy = x, y + 90
        tx, ty = c["x"], c["y"]
        cx = sx + (tx - sx) * k
        cy = sy + (ty - sy) * k - 260 * math.sin(math.pi * clamp((t - tt) / 0.45))
        ang = math.radians(c.get("rot", 0) * k + (1 - clamp(k)) * 200)
        w, h = 190, 120
        pts = []
        for px_, py_ in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
            pts.append((S(cx + px_ * math.cos(ang) - py_ * math.sin(ang)), S(cy + px_ * math.sin(ang) + py_ * math.cos(ang))))
        d.polygon(pts, fill=cols[i % 4] + (255,), outline=INK + (255,))
        if clamp((t - tt) / 0.45) > 0.8:
            text_center(d, (S(cx), S(cy)), c["label"], fl, (255, 255, 255, 255))


def prop_sweater(d, p, t):
    """An ugly holiday sweater with Bill's face knitted on it."""
    if t < p.get("t", 0) or t > p.get("until", 999):
        return
    k = ease_out_back(clamp((t - p.get("t", 0)) / 0.35), 1.6) if p.get("t", 0) > -1 else 1.0
    x, y, sc_ = p["x"], p["y"], p.get("scale", 1.0) * k
    sway = math.sin(t * 2.5) * 4
    x += sway
    R_, W_ = (200, 40, 50), (255, 255, 255)
    def P(px, py): return (S(x + px * sc_), S(y + py * sc_))
    # sleeves
    d.polygon([P(-150, -110), P(-250, 40), P(-200, 70), P(-120, -20)], fill=R_ + (255,), outline=INK + (255,))
    d.polygon([P(150, -110), P(250, 40), P(200, 70), P(120, -20)], fill=R_ + (255,), outline=INK + (255,))
    # body
    d.polygon([P(-150, -120), P(150, -120), P(140, 150), P(-140, 150)], fill=R_ + (255,), outline=INK + (255,))
    d.ellipse([P(-50, -140)[0], P(-50, -140)[1], P(50, -95)[0], P(50, -95)[1]], fill=(150, 20, 30, 255), outline=INK + (255,))
    # zigzag bands
    for yy in (-70, 110):
        pts = [P(-140 + i * 28, yy + (12 if i % 2 else -12)) for i in range(11)]
        d.line(pts, fill=W_ + (255,), width=S(7 * sc_))
    # Bill face patch
    d.rounded_rectangle([P(-70, -35)[0], P(-70, -35)[1], P(70, 60)[0], P(70, 60)[1]], radius=S(10 * sc_), fill=(126, 190, 120, 255), outline=INK + (255,), width=S(3))
    for ex in (-25, 25):
        d.ellipse([P(ex - 10, -12)[0], P(ex - 10, -12)[1], P(ex + 10, -12 + 22)[0], P(ex + 10, 10)[1]], fill=W_ + (255,), outline=INK + (255,))
        d.ellipse([P(ex - 5, -4)[0], P(ex - 5, -4)[1], P(ex + 5, 8)[0], P(ex + 5, 8)[1]], fill=INK + (255,))
    d.arc([P(-28, 10)[0], P(-28, 10)[1], P(28, 45)[0], P(28, 45)[1]], 20, 160, fill=INK + (255,), width=S(4 * sc_))
    for sx in (-1, 1):   # snowflake dots
        for yy in (-100, 130):
            d.ellipse([P(sx * 100 - 8, yy - 8)[0], P(sx * 100 - 8, yy - 8)[1], P(sx * 100 + 8, yy + 8)[0], P(sx * 100 + 8, yy + 8)[1]], fill=W_ + (255,))
