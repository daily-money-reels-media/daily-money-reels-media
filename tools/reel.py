#!/usr/bin/env python3
"""reel.py — render a vertical (1080x1920, 30fps) animated data reel from a JSON spec.
Usage:  python3 reel.py spec.json [--frames out_dir]   (--frames: dump preview stills only)
Words wrapped in *asterisks* are highlighted in the accent colour.
"""
import json, math, os, subprocess, sys, wave, tempfile, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SS = 1080, 1920, 30, 2          # output size, fps, supersample factor
SW, SH = W * SS, H * SS
FONT_DIR_CANDIDATES = ["/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/google-fonts"]


def find_font(names):
    for d in FONT_DIR_CANDIDATES:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return p
    return None

F_BLACK = find_font(["InterDisplay-Black.otf", "Inter-Black.otf", "Poppins-Bold.ttf"])
F_BOLD = find_font(["InterDisplay-Bold.otf", "Inter-Bold.otf", "Poppins-Bold.ttf"])
F_SEMI = find_font(["Inter-SemiBold.otf", "InterDisplay-SemiBold.otf", "Poppins-Bold.ttf"])
_font_cache = {}


def font(path, px):
    key = (path, int(px))
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, int(px)) if path else ImageFont.load_default()
    return _font_cache[key]


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out_cubic(t):
    t = clamp(t); return 1 - (1 - t) ** 3

def ease_in_out(t):
    t = clamp(t); return 3 * t * t - 2 * t * t * t

def ease_out_back(t, s=1.6):
    t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1

def fmt(v, prefix="", suffix="", compact=False, decimals=0):
    neg = v < 0; v = abs(v)
    if compact:
        for div, unit in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
            if v >= div:
                x = v / div
                d = 0 if x >= 100 else (1 if x >= 10 else 2)
                d = max(d, 0) if decimals == 0 else decimals
                s = f"{x:,.{d}f}".rstrip("0").rstrip(".") if "." in f"{x:,.{d}f}" else f"{x:,.{d}f}"
                return ("-" if neg else "") + prefix + s + unit + suffix
    s = f"{v:,.{decimals}f}"
    return ("-" if neg else "") + prefix + s + suffix


def nice_max(v):
    if v <= 0: return 1
    e = 10 ** math.floor(math.log10(v))
    for m in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if m * e >= v and (m * e / 4) / (e / 10) == int((m * e / 4) / (e / 10)):
            return m * e
    return 10 * e


class Ctx:
    def __init__(self, spec):
        th = {"bg": "#0D1117", "fg": "#F5F7FA", "muted": "#8B95A5", "grid": "#1F2733",
              "accent": "#3DDC97", "accent2": "#FFB547", "accent3": "#5AA9FF", "accent4": "#FF6B8B"}
        th.update(spec.get("theme", {}))
        self.th = {k: hex2rgb(v) for k, v in th.items()}
        self.spec = spec

    def col(self, name_or_hex):
        if name_or_hex is None:
            return self.th["accent"]
        if name_or_hex.startswith("#"):
            return hex2rgb(name_or_hex)
        return self.th.get(name_or_hex, self.th["accent"])

S = lambda v: int(round(v * SS))   # scale design px (1080 space) -> canvas px

def tokenize(line):
    out, hl = [], False
    for raw in line.split(" "):
        w = raw
        if w.startswith("*"): hl = True; w = w[1:]
        end = "*" in w
        w = w.replace("*", "")
        out.append((w, hl))
        if end: hl = False
    return out


def layout_words(lines, fnt, max_w, line_gap=1.15):
    space = fnt.getlength(" ")
    rows = []
    for line in lines:
        row, row_w = [], 0
        for w, hl in tokenize(line):
            ww = fnt.getlength(w)
            if row and row_w + space + ww > max_w:
                rows.append(row); row, row_w = [], 0
            row.append((w, hl, ww)); row_w += (space if len(row) > 1 else 0) + ww
        rows.append(row)
    asc, desc = fnt.getmetrics()
    return rows, int((asc + desc) * line_gap), space


def draw_words(layer, lines, size, cx, top, t, ctx, path=None, color=None, stagger=0.06, dur=0.45,
               max_w=900, align="center", start=0.0):
    fnt = font(path or F_BLACK, S(size))
    rows, row_h, space = layout_words(lines, fnt, S(max_w))
    d = ImageDraw.Draw(layer)
    y = S(top); k = 0
    base = color or ctx.th["fg"]
    for row in rows:
        row_w = sum(w for _, _, w in row) + space * (len(row) - 1)
        x = S(cx) - row_w / 2 if align == "center" else S(cx)
        for word, hl, ww in row:
            p = ease_out_cubic((t - start - k * stagger) / dur)
            if p > 0:
                a = int(255 * p)
                rgb = ctx.th["accent"] if hl else base
                dy = (1 - p) * S(36)
                d.text((x, y + dy), word, font=fnt, fill=rgb + (a,))
            x += ww + space; k += 1
        y += row_h
    return y / SS


def text_center(d, xy, s, fnt, fill):
    l, tp, r, b = d.textbbox((0, 0), s, font=fnt)
    d.text((xy[0] - (r - l) / 2 - l, xy[1] - (b - tp) / 2 - tp), s, font=fnt, fill=fill)

def draw_chrome(img, ctx, scene_idx, n_scenes, global_p):
    d = ImageDraw.Draw(img)
    th = ctx.th
    d.rectangle([S(80), S(170), S(1000), S(176)], fill=th["grid"])
    d.rectangle([S(80), S(170), S(80 + 920 * global_p), S(176)], fill=th["accent"])
    tag = ctx.spec.get("tag")
    if tag:
        f = font(F_SEMI, S(26))
        tw = f.getlength(tag)
        d.rounded_rectangle([S(80), S(200), S(80) + tw + S(36), S(246)], radius=S(23), outline=th["accent"], width=S(2))
        d.text((S(98), S(206)), tag, font=f, fill=th["accent"])
    src = ctx.spec.get("source")
    if src:
        f = font(F_SEMI, S(24))
        rows, rh, _ = layout_words([src.replace("*", "")], f, S(920))
        y = S(1480)
        for row in rows:
            d.text((S(80), y), " ".join(w for w, _, _ in row), font=f, fill=th["muted"]); y += rh

def scene_text(ctx, sc, t, layer):
    size = sc.get("size", 92)
    lines = sc["lines"]
    fnt = font(F_BLACK, S(size)); rows, row_h, _ = layout_words(lines, fnt, S(900))
    block = len(rows) * row_h / SS
    top = sc.get("top", 820 - block / 2)
    y = draw_words(layer, lines, size, 540, top, t, ctx)
    if sc.get("sub"):
        draw_words(layer, sc["sub"], sc.get("sub_size", 44), 540, y + 40, t, ctx, path=F_SEMI,
                   color=ctx.th["muted"], start=0.5)


def scene_stat(ctx, sc, t, layer):
    d = ImageDraw.Draw(layer)
    th = ctx.th
    y = 560
    if sc.get("label"):
        y = draw_words(layer, [sc["label"]], sc.get("label_size", 52), 540, 520, t, ctx, path=F_BOLD) + 30
    cnt = sc.get("count_time", 1.6)
    p = ease_out_cubic((t - 0.35) / cnt)
    v = sc.get("from", 0) + (sc["value"] - sc.get("from", 0)) * p
    s = fmt(v, sc.get("prefix", ""), sc.get("suffix", ""), sc.get("compact", False), sc.get("decimals", 0))
    size = sc.get("size", 200)
    fnt = font(F_BLACK, S(size))
    while fnt.getlength(s) > S(940) and size > 60:
        size -= 8; fnt = font(F_BLACK, S(size))
    pop = ease_out_back((t - 0.2) / 0.5)
    if pop > 0:
        col = ctx.col(sc.get("color", "accent"))
        text_center(d, (S(540), S(y + size * 0.62)), s, fnt, col + (int(255 * clamp(pop)),))
    if sc.get("sub"):
        draw_words(layer, sc["sub"], sc.get("sub_size", 46), 540, y + size * 1.25 + 30, t, ctx,
                   path=F_SEMI, color=th["muted"], start=cnt * 0.7)


def scene_line_race(ctx, sc, t, layer):
    d = ImageDraw.Draw(layer)
    th = ctx.th
    draw_words(layer, [sc.get("title", "")], sc.get("title_size", 58), 540, 300, t, ctx, path=F_BLACK, max_w=920)
    x0, x1, y0, y1 = 110, 900, 560, 1340
    xs = sc["x"]; series = sc["series"]
    vmax = sc.get("y_max") or nice_max(max(max(v for v in s["values"] if v is not None) for s in series) * 1.04)
    vmin = sc.get("y_min", 0)
    n = len(xs)
    def px(i): return S(x0 + (x1 - x0) * i / (n - 1))
    def py(v): return S(y1 - (y1 - y0) * (v - vmin) / (vmax - vmin))
    pre, suf, cmp_ = sc.get("prefix", ""), sc.get("suffix", ""), sc.get("compact", False)
    ga = int(255 * ease_out_cubic(t / 0.6))
    fl = font(F_SEMI, S(26))
    for k in range(5):
        v = vmin + (vmax - vmin) * k / 4
        yy = py(v)
        d.line([S(x0), yy, S(x1), yy], fill=th["grid"] + (ga,), width=S(2))
        if k > 0:
            d.text((S(x0), yy - S(34)), fmt(v, pre, suf, True), font=fl, fill=th["muted"] + (ga,))
    ticks = sc.get("x_ticks", [xs[0], xs[-1]])
    for tk in ticks:
        if tk in xs:
            i = xs.index(tk)
            text_center(d, (px(i), S(y1 + 34)), str(sc.get("x_fmt", "{}").format(tk)), fl, th["muted"] + (ga,))
    if sc.get("x_label"):
        text_center(d, (S((x0 + x1) / 2), S(y1 + 78)), sc["x_label"], fl, th["muted"] + (ga,))
    draw_start, draw_dur = sc.get("draw_start", 0.7), sc.get("draw_time", sc["duration"] - 2.2)
    prog = ease_in_out((t - draw_start) / draw_dur) * (n - 1)
    heads = []
    for s_ in series:
        vals = s_["values"]; col = ctx.col(s_.get("color"))
        pts = []
        for i in range(n):
            if i > prog: break
            if vals[i] is None: continue
            pts.append((px(i), py(vals[i])))
        i0 = int(math.floor(prog))
        if i0 < n - 1 and vals[i0] is not None and vals[i0 + 1] is not None:
            f = prog - i0
            v = vals[i0] + (vals[i0 + 1] - vals[i0]) * f
            pts.append((px(i0) + (px(i0 + 1) - px(i0)) * f, py(v)))
            cur = v
        else:
            cur = vals[min(i0, n - 1)] if vals[min(i0, n - 1)] is not None else None
        if len(pts) >= 2:
            poly = pts + [(pts[-1][0], py(vmin)), (pts[0][0], py(vmin))]
            d.polygon(poly, fill=col + (38,))
            d.line(pts, fill=col + (255,), width=S(9), joint="curve")
        if pts and cur is not None:
            hx, hy = pts[-1]
            r = S(13)
            d.ellipse([hx - r * 1.9, hy - r * 1.9, hx + r * 1.9, hy + r * 1.9], fill=col + (60,))
            d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=col + (255,))
            heads.append([hy, hx, cur, s_, col])
    heads.sort(key=lambda h: h[0])
    fv = font(F_BLACK, S(44)); fn = font(F_SEMI, S(28))
    last = -1e9
    for h in heads:
        hy = max(h[0], last + S(92)); last = hy
        lw = max(fv.getlength(fmt(h[2], pre, suf, cmp_)), fn.getlength(h[3]["name"]))
        lx = h[1] + S(34)
        if lx + lw > S(1040):
            lx = h[1] - S(34) - lw
        ly = min(hy - S(70) if lx < h[1] else hy - S(46), S(1340 - 150))
        d.rounded_rectangle([lx - S(12), ly - S(4), lx + lw + S(12), ly + S(92)], radius=S(12),
                            fill=th["bg"] + (215,))
        d.text((lx, ly), fmt(h[2], pre, suf, cmp_), font=fv, fill=h[4] + (255,))
        d.text((lx, ly + S(50)), h[3]["name"], font=fn, fill=th["fg"] + (220,))


def scene_bar_compare(ctx, sc, t, layer):
    d = ImageDraw.Draw(layer)
    th = ctx.th
    draw_words(layer, [sc.get("title", "")], sc.get("title_size", 58), 540, 300, t, ctx, path=F_BLACK, max_w=920)
    bars = sc["bars"]; nb = len(bars)
    base_y, top_y = 1300, 640
    vmax = max(b["value"] for b in bars) * 1.0
    gap = 60; bw = min(300, (880 - gap * (nb - 1)) / nb)
    total = nb * bw + gap * (nb - 1); xs0 = 540 - total / 2
    pre, suf, cmp_ = sc.get("prefix", ""), sc.get("suffix", ""), sc.get("compact", False)
    fv = font(F_BLACK, S(64)); fl = font(F_BOLD, S(38)); fs = font(F_SEMI, S(28))
    d.line([S(80), S(base_y), S(1000), S(base_y)], fill=th["grid"] + (255,), width=S(3))
    for i, b in enumerate(bars):
        st = 0.5 + i * 0.35
        p = ease_out_cubic((t - st) / 1.4)
        col = ctx.col(b.get("color"))
        x = xs0 + i * (bw + gap)
        h = (base_y - top_y) * (b["value"] / vmax) * p
        if p > 0:
            d.rounded_rectangle([S(x), S(base_y - h), S(x + bw), S(base_y)], radius=S(18), fill=col + (255,))
            text_center(d, (S(x + bw / 2), S(base_y - h - 50)),
                        fmt(b["value"] * p, pre, suf, cmp_, sc.get("decimals", 0)), fv, col + (255,))
        la = int(255 * ease_out_cubic((t - st) / 0.5))
        text_center(d, (S(x + bw / 2), S(base_y + 44)), b["label"], fl, th["fg"] + (la,))
        if b.get("sub"):
            text_center(d, (S(x + bw / 2), S(base_y + 92)), b["sub"], fs, th["muted"] + (la,))
    if sc.get("note"):
        draw_words(layer, [sc["note"]], 40, 540, sc.get("note_top", 440), t, ctx, path=F_SEMI,
                   color=th["accent2"], start=sc.get("note_start", 2.0), max_w=900)


def scene_outro(ctx, sc, t, layer):
    d = ImageDraw.Draw(layer)
    th = ctx.th
    fnt = font(F_BLACK, S(sc.get("size", 88))); rows, row_h, _ = layout_words(sc["lines"], fnt, S(900))
    top = 700 - len(rows) * row_h / SS / 2
    y = draw_words(layer, sc["lines"], sc.get("size", 88), 540, top, t, ctx)
    if sc.get("cta"):
        p = ease_out_back((t - 1.0) / 0.6)
        if p > 0:
            f = font(F_BOLD, S(38))
            tw = f.getlength(sc["cta"]); cy = S(y + 110)
            a = int(255 * clamp(p))
            d.rounded_rectangle([S(540) - tw / 2 - S(40), cy - S(44), S(540) + tw / 2 + S(40), cy + S(44)],
                                radius=S(44), fill=th["accent"] + (a,))
            text_center(d, (S(540), cy), sc["cta"], f, th["bg"] + (a,))
    if sc.get("note"):
        draw_words(layer, [sc["note"]], 30, 540, y + 220, t, ctx, path=F_SEMI, color=th["muted"], start=1.4)


def scene_chat(ctx, sc, t, layer):
    d = ImageDraw.Draw(layer)
    th = ctx.th
    if sc.get("title"):
        draw_words(layer, [sc["title"]], sc.get("title_size", 50), 540, 300, t, ctx, path=F_BLACK, color=th["accent3"])
    people = sc["people"]
    fm = font(F_BOLD, S(52)); fn = font(F_SEMI, S(28)); fa = font(F_BLACK, S(44))
    y = sc.get("top", 420)
    for m in sc["messages"]:
        at = m["at"]; who = people[m["who"]]; col = ctx.col(who["color"])
        right = who.get("side") == "right"
        rows, rh, sp = layout_words([m["text"]], fm, S(640))
        bh = len(rows) * rh / SS + 44
        bw = max(sum(w for _, _, w in r) + sp * (len(r) - 1) for r in rows) / SS + 56
        if t < at - 0.55:
            break
        ax = 960 if right else 120
        bx0 = (ax - 70 - bw) if right else (ax + 70)
        # avatar
        p_av = ease_out_back((t - (at - 0.55)) / 0.35)
        r = 46 * clamp(p_av, 0, 1.2)
        if r > 0:
            d.ellipse([S(ax - r), S(y + 46 - r), S(ax + r), S(y + 46 + r)], fill=col + (255,))
            if p_av > 0.6:
                text_center(d, (S(ax), S(y + 46)), who["name"][0], fa, th["bg"] + (255,))
        if t < at:   # typing indicator
            tx = (ax - 70 - 150) if right else (ax + 70)
            d.rounded_rectangle([S(tx), S(y), S(tx + 150), S(y + 92)], radius=S(36), fill=th["grid"] + (255,))
            for k in range(3):
                ph = (t * 6 - k * 0.8) % 6.28
                yy = y + 46 - 8 * max(0, math.sin(ph))
                d.ellipse([S(tx + 40 + k * 35 - 9), S(yy - 9), S(tx + 40 + k * 35 + 9), S(yy + 9)], fill=th["muted"] + (255,))
            break
        p = ease_out_back((t - at) / 0.35)
        sc_ = clamp(p, 0, 1.15)
        cx = bx0 + (bw if right else 0)
        x0 = cx - bw * sc_ if right else cx
        x1 = cx if right else cx + bw * sc_
        fill = col if m.get("filled", True) else th["grid"]
        d.rounded_rectangle([S(x0), S(y), S(x1), S(y + bh)], radius=S(34), fill=fill + (255,))
        if p > 0.7:
            a = int(255 * clamp((p - 0.7) / 0.3))
            yy = S(y + 22)
            txt_col = th["bg"] if m.get("filled", True) else th["fg"]
            for row in rows:
                d.text((S(bx0 + 28), yy), " ".join(w for w, _, _ in row), font=fm, fill=txt_col + (a,))
                yy += rh
        lab = who["name"] + (" · " + m["age"] if m.get("age") else "")
        lw = fn.getlength(lab) / SS
        d.text((S(bx0 + bw - lw - 6 if right else bx0 + 6), S(y + bh + 8)), lab, font=fn, fill=th["muted"] + (255,))
        y += bh + 70

SKIN = {"p": (242, 196, 160), "b": (214, 160, 120)}
HAIR = {"p": (74, 44, 42), "b": (40, 36, 34)}
GRAY = (200, 204, 210)


def draw_char(d, cx, cy, r, key, ctx, old=False, talk=0.0, blink=False, mood="smile", alpha=255, shirt=None):
    """Original cartoon bust. cx,cy = head centre (design px), r = head radius."""
    th = ctx.th
    A = lambda c: tuple(c) + (alpha,)
    skin = SKIN[key]; hair = GRAY if old else HAIR[key]
    shirt = shirt or th["accent"]
    # body
    d.rounded_rectangle([S(cx - r * 1.45), S(cy + r * 0.85), S(cx + r * 1.45), S(cy + r * 2.6)], radius=S(r * 0.7), fill=A(shirt))
    d.rectangle([S(cx - r * 0.28), S(cy + r * 0.6), S(cx + r * 0.28), S(cy + r * 1.0)], fill=A(skin))
    if key == "p":   # long hair behind
        d.rounded_rectangle([S(cx - r * 1.12), S(cy - r * 1.0), S(cx + r * 1.12), S(cy + r * (0.6 if old else 1.15))], radius=S(r * 0.8), fill=A(hair))
    # ears + head
    for sx in (-1, 1):
        d.ellipse([S(cx + sx * r * 0.98 - r * 0.18), S(cy - r * 0.12), S(cx + sx * r * 0.98 + r * 0.18), S(cy + r * 0.25)], fill=A(skin))
    d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill=A(skin))
    # hair on top
    if key == "p":
        d.chord([S(cx - r * 1.05), S(cy - r * 1.12), S(cx + r * 1.05), S(cy + r * 0.55)], 180, 360, fill=A(hair))
        d.pieslice([S(cx - r * 0.2), S(cy - r * 1.0), S(cx + r * 1.2), S(cy + r * 0.1)], 180, 300, fill=A(hair))
        if old:
            d.ellipse([S(cx - r * 0.45), S(cy - r * 1.45), S(cx + r * 0.45), S(cy - r * 0.75)], fill=A(hair))  # bun
    else:
        if old:
            for sx in (-1, 1):
                d.chord([S(cx + sx * r * 0.62 - r * 0.42), S(cy - r * 0.55), S(cx + sx * r * 0.62 + r * 0.42), S(cy + r * 0.3)], 90 if sx < 0 else 270, 270 if sx < 0 else 450, fill=A(hair))
        else:
            d.chord([S(cx - r * 1.02), S(cy - r * 1.1), S(cx + r * 1.02), S(cy + r * 0.2)], 180, 360, fill=A(hair))
            d.polygon([(S(cx - r * 0.2), S(cy - r * 0.95)), (S(cx + r * 0.6), S(cy - r * 1.25)), (S(cx + r * 0.45), S(cy - r * 0.55))], fill=A(hair))
    # cheeks
    blush = (240, 140, 140)
    for sx in (-1, 1):
        d.ellipse([S(cx + sx * r * 0.55 - r * 0.16), S(cy + r * 0.22), S(cx + sx * r * 0.55 + r * 0.16), S(cy + r * 0.4)], fill=blush + (int(alpha * 0.45),))
    # eyes
    ink = (30, 30, 36)
    ey = cy - r * 0.05; er = r * (0.16 if mood == "shock" else 0.12)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.36
        if blink:
            d.line([S(ex - er), S(ey), S(ex + er), S(ey)], fill=A(ink), width=S(max(2, r * 0.05)))
        else:
            if mood == "shock":
                d.ellipse([S(ex - er * 1.4), S(ey - er * 1.4), S(ex + er * 1.4), S(ey + er * 1.4)], fill=A((255, 255, 255)))
            d.ellipse([S(ex - er), S(ey - er), S(ex + er), S(ey + er)], fill=A(ink))
            d.ellipse([S(ex - er * 0.2), S(ey - er * 0.7), S(ex + er * 0.35), S(ey - er * 0.15)], fill=A((255, 255, 255)))
        # brows
        by = ey - r * (0.38 if mood == "shock" else 0.3)
        d.line([S(ex - er * 1.2), S(by + (sx * r * 0.04 if mood == "smug" else 0)), S(ex + er * 1.2), S(by - (sx * r * 0.04 if mood == "smug" else 0))], fill=A(hair if not old else (150, 150, 155)), width=S(max(2, r * 0.07)))
    if old and key == "b":   # glasses
        for sx in (-1, 1):
            ex = cx + sx * r * 0.36
            d.ellipse([S(ex - r * 0.25), S(ey - r * 0.22), S(ex + r * 0.25), S(ey + r * 0.22)], outline=A(ink), width=S(max(2, r * 0.04)))
        d.line([S(cx - r * 0.11), S(ey), S(cx + r * 0.11), S(ey)], fill=A(ink), width=S(max(2, r * 0.04)))
    # mouth
    my = cy + r * 0.45
    if talk > 0.05 or mood == "shock":
        h = r * (0.1 + 0.22 * talk) if mood != "shock" else r * 0.3
        w = r * 0.26 if mood != "shock" else r * 0.2
        d.ellipse([S(cx - w), S(my - h * 0.5), S(cx + w), S(my + h * 0.5)], fill=A((120, 40, 50)))
    else:
        w = r * 0.3
        d.arc([S(cx - w), S(my - r * 0.25), S(cx + w), S(my + r * 0.12)], 20, 160, fill=A(ink), width=S(max(2, r * 0.06)))


def scene_stage(ctx, sc, t, layer):
    d = ImageDraw.Draw(layer)
    th = ctx.th
    if sc.get("title"):
        draw_words(layer, [sc["title"]], sc.get("title_size", 64), 540, 290, t, ctx, path=F_BLACK, color=th["accent3"])
    people = sc["people"]; old = sc.get("old", False)
    fm = font(F_BOLD, S(48))
    # who is talking now
    talking, last = None, {}
    for m in sc["messages"]:
        dur = 0.3 * len(m["text"].split()) + 0.3
        if m["at"] <= t < m["at"] + dur:
            talking = m["who"]
        if m["at"] <= t:
            last[m["who"]] = m
    # characters
    ent = ease_out_back(t / 0.5)
    for key, p in people.items():
        right = p["side"] == "right"
        cx = 800 if right else 280
        bob = 0
        talk = 0.0
        if talking == key:
            talk = 0.5 + 0.5 * math.sin(t * 22 + (1 if right else 0))
            bob = 6 * abs(math.sin(t * 9))
        cy = 1075 + (1 - clamp(ent, 0, 1.1)) * 300 - bob
        blink = (t * 1.0 + (0.37 if right else 0)) % 3.1 < 0.12
        mood = last.get(key, {}).get("mood", p.get("mood", "smile"))
        draw_char(d, cx, cy, 120, key, ctx, old=old, talk=talk, blink=blink, mood=mood, shirt=ctx.col(p["color"]))
        f = font(F_BOLD, S(34))
        lab = p["name"] + ", " + sc.get("age", "")
        text_center(d, (S(cx), S(1075 + 120 * 2.6 + 30)), lab, f, th["fg"] + (int(255 * clamp(ent)),))
    # bubbles stacked from top
    y = sc.get("top", 420)
    for m in sc["messages"]:
        if t < m["at"] - 0.5: break
        who = people[m["who"]]; right = who["side"] == "right"
        col = ctx.col(who["color"]) if m.get("filled", True) else th["grid"]
        rows, rh, sp = layout_words([m["text"]], fm, S(700))
        bh = len(rows) * rh / SS + 44
        bw = max(sum(w for _, _, w in r) + sp * (len(r) - 1) for r in rows) / SS + 60
        bx0 = 1000 - bw if right else 80
        tail_x = 800 if right else 280
        if t < m["at"]:
            tx = 1000 - 150 if right else 80
            d.rounded_rectangle([S(tx), S(y), S(tx + 150), S(y + 90)], radius=S(36), fill=th["grid"] + (255,))
            for k in range(3):
                ph = (t * 6 - k * 0.8) % 6.28
                yy = y + 45 - 8 * max(0, math.sin(ph))
                d.ellipse([S(tx + 40 + k * 35 - 9), S(yy - 9), S(tx + 40 + k * 35 + 9), S(yy + 9)], fill=th["muted"] + (255,))
            break
        p = ease_out_back((t - m["at"]) / 0.35); s_ = clamp(p, 0, 1.12)
        x0 = 1000 - bw * s_ if right else 80
        x1 = 1000 if right else 80 + bw * s_
        if s_ > 0.08: d.rounded_rectangle([S(x0), S(y), S(x1), S(y + bh)], radius=S(34), fill=col + (255,))
        tip_x = min(max(tail_x, x0 + 40), x1 - 40)
        if p > 0.6: d.polygon([(S(tip_x - 22), S(y + bh - 2)), (S(tip_x + 22), S(y + bh - 2)), (S(tip_x + (18 if right else -18)), S(y + bh + 30))], fill=col + (255,))
        if p > 0.7:
            a = int(255 * clamp((p - 0.7) / 0.3)); yy = S(y + 22)
            tc = th["bg"] if m.get("filled", True) else th["fg"]
            for row in rows:
                d.text((S(bx0 + 30), yy), " ".join(w for w, _, _ in row), font=fm, fill=tc + (a,)); yy += rh
        y += bh + 42

def scene_quiz(ctx, sc, t, layer):
    d = ImageDraw.Draw(layer)
    th = ctx.th
    draw_words(layer, sc["question"], sc.get("q_size", 64), 540, 300, t, ctx, path=F_BLACK, max_w=920)
    fo = font(F_BLACK, S(sc.get("opt_size", 64))); fl = font(F_BLACK, S(44))
    rv = sc["reveal"]
    for i, opt in enumerate(sc["options"]):
        st = 0.4 + i * 0.25
        p = ease_out_back((t - st) / 0.4)
        if p <= 0: continue
        y = 640 + i * 165
        correct = i == sc["answer"]
        after = t >= rv
        pulse = 1 + (0.06 * math.sin(clamp((t - rv) / 0.4) * math.pi) if (after and correct) else 0)
        w = 760 * clamp(p, 0, 1.1) * pulse; h = 130 * pulse
        if after and correct: fill, tc, a = th["accent"], th["bg"], 255
        elif after: fill, tc, a = th["grid"], th["muted"], 140
        else: fill, tc, a = th["grid"], th["fg"], 255
        d.rounded_rectangle([S(540 - w / 2), S(y - h / 2), S(540 + w / 2), S(y + h / 2)], radius=S(h / 2), fill=fill + (a,),
                            outline=(th["accent"] + (255,)) if (after and correct) else None, width=S(4))
        if p > 0.7:
            lx = 540 - w / 2 + 70
            d.ellipse([S(lx - 42), S(y - 42), S(lx + 42), S(y + 42)], fill=(th["bg"] if not (after and correct) else th["fg"]) + (a,))
            text_center(d, (S(lx), S(y)), "ABC"[i], fl, (th["accent3"] if not (after and correct) else th["bg"]) + (a,))
            text_center(d, (S(560), S(y)), opt, fo, tc + (a,))
    # countdown
    c0 = sc.get("count_start", 1.0)
    if c0 <= t < rv:
        n = 3 - int((t - c0) / ((rv - c0) / 3))
        frac = ((t - c0) / ((rv - c0) / 3)) % 1
        cy = 1220
        d.ellipse([S(540 - 85), S(cy - 85), S(540 + 85), S(cy + 85)], outline=th["grid"] + (255,), width=S(12))
        d.arc([S(540 - 85), S(cy - 85), S(540 + 85), S(cy + 85)], -90, -90 + 360 * (1 - frac), fill=th["accent2"] + (255,), width=S(12))
        sz = 90 * (1 + 0.25 * (1 - ease_out_cubic(frac / 0.3)))
        text_center(d, (S(540), S(cy)), str(max(1, n)), font(F_BLACK, S(sz)), th["fg"] + (255,))
    elif t >= rv and sc.get("reveal_text"):
        draw_words(layer, [sc["reveal_text"]], 54, 540, 1180, t, ctx, path=F_BLACK, color=th["accent"], start=rv + 0.2)

SCENES = {"quiz": scene_quiz, "stage": scene_stage, "chat": scene_chat, "text": scene_text, "stat": scene_stat, "line_race": scene_line_race,
          "bar_compare": scene_bar_compare, "outro": scene_outro}


def render_frame(ctx, idx, sc, t, total_t_before, total_dur):
    th = ctx.th
    img = Image.new("RGBA", (SW, SH), th["bg"] + (255,))
    glow = ctx.__dict__.setdefault("_glow", None)
    if glow is None:
        g = Image.new("L", (W // 4, H // 4), 0)
        gd = ImageDraw.Draw(g)
        for r in range(60, 0, -1):
            gd.ellipse([W // 8 - r * 6, H // 9 - r * 5, W // 8 + r * 6, H // 9 + r * 5], fill=int(40 * (1 - r / 60)))
        glow = Image.new("RGBA", (SW, SH), ctx.th["accent"] + (0,))
        glow.putalpha(g.resize((SW, SH), Image.BILINEAR))
        ctx._glow = glow
    img.alpha_composite(glow)
    draw_chrome(img, ctx, idx, len(ctx.spec["scenes"]), (total_t_before + t) / total_dur)
    layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    SCENES[sc["type"]](ctx, sc, t, layer)
    dur = sc["duration"]
    fo = clamp((dur - t) / 0.25) if idx < len(ctx.spec["scenes"]) - 1 else 1.0
    if fo < 1:
        a = layer.getchannel("A").point(lambda v: int(v * fo))
        layer.putalpha(a)
    img.alpha_composite(layer)
    return img.convert("RGB").reduce(SS)

def synth_music(path, seconds, sr=44100):
    """Soft, royalty-free generated pad + pluck arpeggio (Am-F-C-G), ~84 bpm."""
    n = int(seconds * sr); tt = np.arange(n) / sr
    out = np.zeros(n)
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    beat = 60 / 84; bar = beat * 4
    m2f = lambda m: 440 * 2 ** ((m - 69) / 12)
    for ci in range(int(seconds / bar) + 1):
        notes = chords[ci % 4]
        s0 = int(ci * bar * sr); s1 = min(n, int((ci + 1) * bar * sr) + int(0.3 * sr))
        if s0 >= n: break
        seg = tt[s0:s1] - tt[s0]
        env = np.minimum(1, seg / 0.6) * np.exp(-seg * 0.25)
        for m in notes:
            f = m2f(m)
            out[s0:s1] += 0.06 * env * (np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(2 * np.pi * f * 2.003 * seg))
        out[s0:s1] += 0.07 * env * np.sin(2 * np.pi * m2f(notes[0] - 12) * seg)
        for k in range(8):
            ps = s0 + int(k * beat / 2 * sr)
            if ps >= n: break
            pe = min(n, ps + int(0.5 * sr)); pseg = tt[ps:pe] - tt[ps]
            m = notes[[0, 1, 2, 1, 0, 2, 1, 2][k]] + 12
            out[ps:pe] += 0.045 * np.exp(-pseg * 7) * np.sin(2 * np.pi * m2f(m) * pseg)
    out = np.convolve(out, np.ones(6) / 6, mode="same")
    fade = np.minimum(1, np.minimum(tt / 0.8, (seconds - tt) / 1.5))
    out *= np.clip(fade, 0, 1)
    out = out / (np.max(np.abs(out)) + 1e-9) * 0.5
    data = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(data.tobytes())

def add_pops(path, spec, sr=44100):
    w = wave.open(path); data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32767; w.close()
    before = 0
    for sc in spec["scenes"]:
        for m in sc.get("messages", []):
            for at, f0, amp in ((m["at"], 1320, 0.35),):
                s0 = int((before + at) * sr); n = int(0.12 * sr)
                if s0 + n > len(data): continue
                tt = np.arange(n) / sr
                data[s0:s0+n] += amp * np.exp(-tt * 40) * np.sin(2 * np.pi * (f0 + 900 * np.exp(-tt * 30)) * tt)
        for tk in sc.get("ticks", []):
            s0 = int((before + tk) * sr); n = int(0.05 * sr)
            if s0 + n > len(data): continue
            tt = np.arange(n) / sr
            data[s0:s0+n] += 0.28 * np.exp(-tt * 120) * np.sin(2 * np.pi * 2400 * tt)
        for hit in sc.get("hits", []):
            s0 = int((before + hit) * sr); n = int(0.5 * sr)
            if s0 + n > len(data): continue
            tt = np.arange(n) / sr
            data[s0:s0+n] += 0.5 * np.exp(-tt * 6) * np.sin(2 * np.pi * (110 + 80 * np.exp(-tt * 12)) * tt)
        before += sc["duration"]
    data = np.clip(data, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((data * 32767).astype(np.int16).tobytes())


def encode_scene(ctx, idx, sc, before, total, path):
    nf = int(round(sc["duration"] * FPS))
    tmp = path[:-4] + ".part.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-r", str(FPS), tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(nf):
        p.stdin.write(render_frame(ctx, idx, sc, f / FPS, before, total).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed on scene {idx}")
    os.replace(tmp, path)


def main():
    spec_path = sys.argv[1]
    spec = json.load(open(spec_path))
    ctx = Ctx(spec)
    scenes = spec["scenes"]
    total = sum(s["duration"] for s in scenes)
    if "--frames" in sys.argv:
        outdir = sys.argv[sys.argv.index("--frames") + 1]; os.makedirs(outdir, exist_ok=True)
        before = 0
        for i, sc in enumerate(scenes):
            for frac in (0.5, 0.92):
                t = sc["duration"] * frac
                render_frame(ctx, i, sc, t, before, total).save(f"{outdir}/s{i}_{int(frac*100)}.jpg", quality=88)
            before += sc["duration"]
        print("frames ->", outdir); return
    out = spec.get("out", "reel.mp4")
    work = tempfile.mkdtemp(prefix="reel_")
    files, before = [], 0
    for i, sc in enumerate(scenes):
        fp = os.path.join(work, f"scene{i:02d}.mp4")
        encode_scene(ctx, i, sc, before, total, fp)
        files.append(fp); before += sc["duration"]
    lst = os.path.join(work, "list.txt")
    with open(lst, "w") as f:
        for fp in files: f.write(f"file '{fp}'\n")
    silent = os.path.join(work, "joined.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    tmp_out = out[:-4] + ".part.mp4"
    if spec.get("music", True):
        wav = os.path.join(work, "music.wav"); synth_music(wav, total)
        add_pops(wav, spec)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp_out], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-c", "copy", "-movflags", "+faststart", tmp_out], check=True)
    os.replace(tmp_out, out)
    shutil.rmtree(work, ignore_errors=True)
    print("rendered", out, f"{total:.1f}s")


if __name__ == "__main__":
    main()
