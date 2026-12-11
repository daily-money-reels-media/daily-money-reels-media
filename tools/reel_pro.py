#!/usr/bin/env python3
"""reel_pro.py - upgrades on top of reel.py: voices with lip sync, karaoke bubbles,
narrator captions, camera push-ins, whip transitions, whooshes, richer characters,
high-quality encode with grain.  Usage: python3 reel_pro.py spec.json [--frames dir]"""
import json, math, os, subprocess, sys, wave, tempfile, shutil
import numpy as np
from PIL import Image, ImageDraw
import reel as R
from reel import S, clamp, ease_out_cubic, ease_out_back, font, text_center, layout_words, draw_words

SR = 48000
INK = (24, 24, 30)


# ---------- characters ----------
def draw_char(d, cx, cy, r, key, ctx, old=False, talk=0.0, blink=False, mood="smile", alpha=255, shirt=None, t=0.0, gesture=0.0):
    th = ctx.th
    A = lambda c, a=alpha: tuple(c[:3]) + (a,)
    skin = R.SKIN[key]; hair = R.GRAY if old else R.HAIR[key]
    shirt = shirt or th["accent"]
    ow = S(max(3, r * 0.045))
    shade = tuple(int(c * 0.82) for c in shirt)
    # body with outline + shading
    body = [S(cx - r * 1.45), S(cy + r * 0.85), S(cx + r * 1.45), S(cy + r * 2.6)]
    d.rounded_rectangle(body, radius=S(r * 0.7), fill=A(shirt), outline=A(INK), width=ow)
    d.rounded_rectangle([S(cx + r * 0.55), S(cy + r * 1.0), S(cx + r * 1.38), S(cy + r * 2.5)], radius=S(r * 0.5), fill=A(shade))
    # collar
    d.polygon([(S(cx - r * 0.35), S(cy + r * 0.88)), (S(cx), S(cy + r * 1.25)), (S(cx + r * 0.35), S(cy + r * 0.88))], fill=A((250, 250, 250)), outline=A(INK))
    d.rectangle([S(cx - r * 0.26), S(cy + r * 0.6), S(cx + r * 0.26), S(cy + r * 0.95)], fill=A(skin))
    # gesturing arm/hand
    if gesture > 0.02:
        side = 1 if key == "b" else -1
        sx, sy = cx + side * r * 1.15, cy + r * 1.6
        ang = math.radians(-70 - 40 * gesture)
        hx = sx + side * math.cos(ang) * -r * 0.2 + side * r * 0.35
        hy = sy + math.sin(ang) * r * 0.9
        d.line([S(sx), S(sy), S(hx), S(hy)], fill=A(INK), width=S(r * 0.32))
        d.line([S(sx), S(sy), S(hx), S(hy)], fill=A(shirt), width=S(r * 0.24))
        hr = r * 0.2
        d.ellipse([S(hx - hr), S(hy - hr), S(hx + hr), S(hy + hr)], fill=A(skin), outline=A(INK), width=ow)
    if key == "p":
        d.rounded_rectangle([S(cx - r * 1.12), S(cy - r * 1.0), S(cx + r * 1.12), S(cy + r * (0.6 if old else 1.15))],
                            radius=S(r * 0.8), fill=A(hair), outline=A(INK), width=ow)
    for sx in (-1, 1):
        d.ellipse([S(cx + sx * r * 0.98 - r * 0.18), S(cy - r * 0.12), S(cx + sx * r * 0.98 + r * 0.18), S(cy + r * 0.25)], fill=A(skin), outline=A(INK), width=ow)
    d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill=A(skin), outline=A(INK), width=ow)
    if key == "p":
        d.chord([S(cx - r * 1.05), S(cy - r * 1.12), S(cx + r * 1.05), S(cy + r * 0.55)], 180, 360, fill=A(hair))
        d.pieslice([S(cx - r * 0.2), S(cy - r * 1.0), S(cx + r * 1.2), S(cy + r * 0.1)], 180, 300, fill=A(hair))
        d.arc([S(cx - r * 1.05), S(cy - r * 1.12), S(cx + r * 1.05), S(cy + r * 0.55)], 180, 360, fill=A(INK), width=ow)
        if old:
            d.ellipse([S(cx - r * 0.45), S(cy - r * 1.45), S(cx + r * 0.45), S(cy - r * 0.75)], fill=A(hair), outline=A(INK), width=ow)
    else:
        if old:
            for sx in (-1, 1):
                d.chord([S(cx + sx * r * 0.62 - r * 0.42), S(cy - r * 0.55), S(cx + sx * r * 0.62 + r * 0.42), S(cy + r * 0.3)],
                        90 if sx < 0 else 270, 270 if sx < 0 else 450, fill=A(hair))
        else:
            d.chord([S(cx - r * 1.02), S(cy - r * 1.1), S(cx + r * 1.02), S(cy + r * 0.2)], 180, 360, fill=A(hair), outline=A(INK), width=ow)
            d.polygon([(S(cx - r * 0.2), S(cy - r * 0.95)), (S(cx + r * 0.6), S(cy - r * 1.25)), (S(cx + r * 0.45), S(cy - r * 0.55))], fill=A(hair))
    for sx in (-1, 1):
        d.ellipse([S(cx + sx * r * 0.55 - r * 0.16), S(cy + r * 0.22), S(cx + sx * r * 0.55 + r * 0.16), S(cy + r * 0.4)], fill=(240, 140, 140, int(alpha * 0.45)))
    ey = cy - r * 0.05; er = r * (0.16 if mood == "shock" else 0.12)
    for sx in (-1, 1):
        ex = cx + sx * r * 0.36
        if blink:
            d.line([S(ex - er), S(ey), S(ex + er), S(ey)], fill=A(INK), width=S(max(2, r * 0.05)))
        else:
            if mood == "shock":
                d.ellipse([S(ex - er * 1.4), S(ey - er * 1.4), S(ex + er * 1.4), S(ey + er * 1.4)], fill=A((255, 255, 255)), outline=A(INK), width=S(2))
            d.ellipse([S(ex - er), S(ey - er), S(ex + er), S(ey + er)], fill=A(INK))
            d.ellipse([S(ex - er * 0.2), S(ey - er * 0.7), S(ex + er * 0.35), S(ey - er * 0.15)], fill=A((255, 255, 255)))
        by = ey - r * (0.38 if mood == "shock" else 0.3)
        tilt = sx * r * 0.05 if mood == "smug" else (-sx * r * 0.05 if mood == "shock" else 0)
        d.line([S(ex - er * 1.2), S(by + tilt), S(ex + er * 1.2), S(by - tilt)], fill=A(hair if not old else (150, 150, 155)), width=S(max(2, r * 0.07)))
    if old and key == "b":
        for sx in (-1, 1):
            ex = cx + sx * r * 0.36
            d.ellipse([S(ex - r * 0.25), S(ey - r * 0.22), S(ex + r * 0.25), S(ey + r * 0.22)], outline=A(INK), width=S(max(2, r * 0.04)))
        d.line([S(cx - r * 0.11), S(ey), S(cx + r * 0.11), S(ey)], fill=A(INK), width=S(max(2, r * 0.04)))
    if mood == "shock":   # sweat drop
        dx, dy = cx + r * 0.78, cy - r * 0.55 + (t * 40) % 30
        d.polygon([(S(dx), S(dy - r * 0.22)), (S(dx - r * 0.1), S(dy)), (S(dx + r * 0.1), S(dy))], fill=A((120, 200, 255)))
        d.ellipse([S(dx - r * 0.1), S(dy - r * 0.08), S(dx + r * 0.1), S(dy + r * 0.12)], fill=A((120, 200, 255)))
    my = cy + r * 0.45
    if talk > 0.05:
        h = r * (0.08 + 0.32 * talk); w = r * (0.2 + 0.08 * talk)
        d.ellipse([S(cx - w), S(my - h * 0.5), S(cx + w), S(my + h * 0.5)], fill=A((120, 40, 50)), outline=A(INK), width=S(2))
        if h > r * 0.18:
            d.chord([S(cx - w * 0.7), S(my), S(cx + w * 0.7), S(my + h * 0.5)], 0, 180, fill=A((235, 120, 130)))
    elif mood == "shock":
        d.ellipse([S(cx - r * 0.15), S(my - r * 0.15), S(cx + r * 0.15), S(my + r * 0.15)], fill=A((120, 40, 50)), outline=A(INK), width=S(2))
    elif mood == "smug":
        d.arc([S(cx - r * 0.3), S(my - r * 0.22), S(cx + r * 0.3), S(my + r * 0.12)], 10, 130, fill=A(INK), width=S(max(2, r * 0.06)))
    else:
        w = r * 0.3
        d.arc([S(cx - w), S(my - r * 0.25), S(cx + w), S(my + r * 0.12)], 20, 160, fill=A(INK), width=S(max(2, r * 0.06)))


def env_at(m, local):
    env = m.get("env")
    if not env: return 0.0
    i = int(local * 30)
    return env[i] if 0 <= i < len(env) else 0.0


def scene_stage(ctx, sc, t, layer):
    d = ImageDraw.Draw(layer)
    th = ctx.th
    if sc.get("title"):
        draw_words(layer, [sc["title"]], sc.get("title_size", 64), 540, 290, t, ctx, path=R.F_BLACK, color=th["accent3"])
    people = sc["people"]; old = sc.get("old", False)
    fm = font(R.F_BOLD, S(48))
    talk = {k: 0.0 for k in people}; last = {}
    for m in sc["messages"]:
        dur = m.get("dur", 1.5)
        if m["at"] <= t < m["at"] + dur:
            talk[m["who"]] = env_at(m, t - m["at"])
        if m["at"] <= t:
            last[m["who"]] = m
    ent = ease_out_back(t / 0.5)
    for key, p in people.items():
        right = p["side"] == "right"
        cx = 800 if right else 280
        speaking = any(m["at"] <= t < m["at"] + m.get("dur", 0) for m in sc["messages"] if m["who"] == key)
        bob = 7 * abs(math.sin(t * 8)) if speaking else 2 * math.sin(t * 2 + (1 if right else 0))
        cy = 1075 + (1 - clamp(ent, 0, 1.1)) * 300 - bob
        blink = (t + (0.37 if right else 0)) % 3.1 < 0.12
        mood = last.get(key, {}).get("mood", "smile")
        gest = (0.5 + 0.5 * math.sin(t * 5)) if speaking else 0
        draw_char(d, cx, cy, 120, key, ctx, old=old, talk=talk[key], blink=blink, mood=mood,
                  shirt=ctx.col(p["color"]), t=t, gesture=gest)
        lab = p["name"] + ", " + sc.get("age", "")
        text_center(d, (S(cx), S(1075 + 120 * 2.6 + 30)), lab, font(R.F_BOLD, S(34)), th["fg"] + (int(255 * clamp(ent)),))
    y = sc.get("top", 385)
    for m in sc["messages"]:
        if t < m["at"] - 0.45: break
        who = people[m["who"]]; right = who["side"] == "right"
        filled = m.get("filled", True)
        col = ctx.col(who["color"]) if filled else th["grid"]
        rows, rh, sp = layout_words([m["text"]], fm, S(700))
        bh = len(rows) * rh / R.SS + 44
        bw = max(sum(w for _, _, w in r_) + sp * (len(r_) - 1) for r_ in rows) / R.SS + 60
        bx0 = 1000 - bw if right else 80
        tail_x = 800 if right else 280
        if t < m["at"]:
            tx = 1000 - 150 if right else 80
            d.rounded_rectangle([S(tx), S(y), S(tx + 150), S(y + 90)], radius=S(36), fill=th["grid"] + (255,))
            for k in range(3):
                yy = y + 45 - 8 * max(0, math.sin((t * 6 - k * 0.8) % 6.28))
                d.ellipse([S(tx + 40 + k * 35 - 9), S(yy - 9), S(tx + 40 + k * 35 + 9), S(yy + 9)], fill=th["muted"] + (255,))
            break
        p = ease_out_back((t - m["at"]) / 0.3); s_ = clamp(p, 0, 1.12)
        x0 = 1000 - bw * s_ if right else 80
        x1 = 1000 if right else 80 + bw * s_
        if s_ > 0.08:
            d.rounded_rectangle([S(x0), S(y), S(x1), S(y + bh)], radius=S(34), fill=col + (255,))
        if p > 0.6:
            tip_x = min(max(tail_x, x0 + 40), x1 - 40)
            d.polygon([(S(tip_x - 22), S(y + bh - 2)), (S(tip_x + 22), S(y + bh - 2)), (S(tip_x + (18 if right else -18)), S(y + bh + 30))], fill=col + (255,))
        if p > 0.7:
            words = [w for r_ in rows for w, _, _ in r_]
            lens = np.cumsum([len(w) + 1 for w in words]); lens = lens / lens[-1]
            frac = (t - m["at"]) / max(0.1, m.get("dur", 1.0))
            tc = th["bg"] if filled else th["fg"]
            yy = S(y + 22); k = 0
            for r_ in rows:
                xx = S(bx0 + 30)
                for w, _, ww in r_:
                    spoken = frac >= (lens[k - 1] if k else 0) - 0.02
                    a = 255 if spoken else 95
                    d.text((xx, yy), w, font=fm, fill=tc + (a,))
                    xx += ww + sp; k += 1
                yy += rh
        y += bh + 42


# ---------- frame with camera + transitions + narrator captions ----------
_base_render = R.render_frame


def render_frame(ctx, idx, sc, t, before, total):
    img = _base_render(ctx, idx, sc, t, before, total)   # already includes fade; we post-process
    dur = sc["duration"]
    # camera push-in
    z = 1.0 + 0.035 * ease_out_cubic(t / dur)
    if idx == len(ctx.spec["scenes"]) - 1:
        z = 1.0 + 0.02 * ease_out_cubic(t / dur)
    if z > 1.001:
        w, h = img.size; cw, ch = w / z, h / z
        img = img.crop(((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2)).resize((w, h), Image.BICUBIC)
    # whip-in for first 0.18 s
    if t < 0.18 and idx > 0:
        k = 1 - ease_out_cubic(t / 0.18)
        off = int(k * 260)
        shifted = Image.new("RGB", img.size, ctx.th["bg"]); shifted.paste(img, (off, 0))
        img = Image.blend(img, shifted, 0.85)
    # punch on hits
    for hit in sc.get("hits", []):
        if 0 <= t - hit < 0.25:
            k = 1 - (t - hit) / 0.25
            dx = int(math.sin((t - hit) * 90) * 14 * k); dy = int(math.cos((t - hit) * 70) * 10 * k)
            sh = Image.new("RGB", img.size, ctx.th["bg"]); sh.paste(img, (dx, dy)); img = sh
            if hit > 0.05:   # no wash-out flash on a reel's opening frame
                flash = Image.new("RGB", img.size, ctx.th["accent"])
                img = Image.blend(img, flash, 0.10 * k)
    # mascot overlay on non-host scenes
    if sc.get("coin") and sc["type"] not in ("host", "versus"):
        import coin
        c = sc["coin"]; d0 = ImageDraw.Draw(img, "RGBA")
        big = Image.new("RGBA", (R.SW, R.SH), (0, 0, 0, 0)); dd = ImageDraw.Draw(big)
        coin.coin_at(dd, c.get("x", 930), c.get("y", 1290), c.get("r", 72), t, sc.get("lines_voice") or [l for l in sc.get("lines", []) if isinstance(l, dict)], mood=c.get("mood", "smile"), enter=c.get("enter", False))
        img = img.convert("RGBA"); img.alpha_composite(big.reduce(R.SS)); img = img.convert("RGB")
    # narrator captions
    cap = None
    g = before + t
    for c in ctx.spec.get("captions", []):
        if c["t0"] <= g < c["t1"] and c.get("scene") == idx:
            cap = c
    if cap:
        d = ImageDraw.Draw(img)
        words = cap["text"].split()
        frac = (g - cap["t0"]) / (cap["t1"] - cap["t0"])
        lens = np.cumsum([len(w) + 1 for w in words]); lens = lens / lens[-1]
        cur = int(np.searchsorted(lens, frac))
        chunk = 4
        s0 = (cur // chunk) * chunk
        seg = words[s0:s0 + chunk]
        f = font(R.F_BLACK, 46)
        sp = f.getlength(" ")
        tw = sum(f.getlength(w) for w in seg) + sp * (len(seg) - 1)
        x = 540 - tw / 2; y = 1395
        d.rounded_rectangle([x - 26, y - 12, x + tw + 26, y + 62], radius=20, fill=(0, 0, 0))
        for i, w in enumerate(seg):
            on = s0 + i == cur
            d.text((x, y), w, font=f, fill=ctx.th["accent2"] if on else ctx.th["fg"])
            x += f.getlength(w) + sp
    return img


# ---------- audio ----------
def load_wav(path):
    import soundfile as sf
    a, sr = sf.read(path, dtype="float32")
    if a.ndim > 1: a = a.mean(axis=1)
    if sr != SR:
        n = int(len(a) * SR / sr)
        a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)
    return a


def build_audio(spec, total, out):
    n = int(total * SR) + SR
    tmp = out + ".music.wav"
    R.synth_music(tmp, total + 1, sr=SR)
    w = wave.open(tmp); music = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32767; w.close(); os.remove(tmp)
    music = np.pad(music, (0, max(0, n - len(music))))[:n]
    voice = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
    for v in spec.get("voices", []):
        a = load_wav(v["file"]); s0 = int(v["t"] * SR)
        e = min(n, s0 + len(a)); voice[s0:e] += a[:e - s0] * 0.95
    # duck music under voice
    env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1 - 0.65 * np.clip(env / 0.03, 0, 1)
    music *= 0.55 * duck
    tt = lambda m: np.arange(m) / SR
    before = 0
    for i, sc in enumerate(spec["scenes"]):
        if i > 0:   # whoosh
            m = int(0.35 * SR); s0 = max(0, int((before - 0.12) * SR)); x = tt(m)
            noise = np.random.default_rng(i).standard_normal(m)
            k = np.exp(-((x - 0.15) / 0.08) ** 2)
            hp = noise - np.convolve(noise, np.ones(8) / 8, mode="same")
            sfx[s0:s0 + m] += 0.22 * k * hp
        for m_ in sc.get("messages", []):
            s0 = int((before + m_["at"]) * SR); m = int(0.1 * SR); x = tt(m)
            if s0 + m < n: sfx[s0:s0 + m] += 0.18 * np.exp(-x * 40) * np.sin(2 * np.pi * (1300 + 900 * np.exp(-x * 30)) * x)
        for tk in sc.get("ticks", []):
            s0 = int((before + tk) * SR); m = int(0.04 * SR); x = tt(m)
            if s0 + m < n: sfx[s0:s0 + m] += 0.2 * np.exp(-x * 120) * np.sin(2 * np.pi * 2400 * x)
        for kc in sc.get("kaching", []):   # cash register: bell + coin rattle
            s0 = int((before + kc) * SR); m = int(0.7 * SR); x = tt(m)
            if s0 + m < n:
                bell = np.exp(-x * 5) * (np.sin(2 * np.pi * 1568 * x) + 0.6 * np.sin(2 * np.pi * 2093 * x) + 0.3 * np.sin(2 * np.pi * 3136 * x))
                rattle = np.exp(-x * 30) * np.random.default_rng(int(kc * 100)).standard_normal(m) * 0.5
                sfx[s0:s0 + m] += 0.16 * bell + 0.10 * rattle
        for vb in sc.get("vibrate", []):   # phone buzz
            s0 = int((before + vb) * SR); m = int(0.35 * SR); x = tt(m)
            if s0 + m < n:
                env = (np.sin(2 * np.pi * 9 * x) > 0).astype(float)
                sfx[s0:s0 + m] += 0.22 * env * np.sign(np.sin(2 * np.pi * 165 * x)) * np.minimum(1, (0.35 - x) / 0.03)
        for bz in sc.get("buzz_sfx", []):
            s0 = int((before + bz) * SR); m = int(0.5 * SR); x = tt(m)
            if s0 + m < n:
                sq = np.sign(np.sin(2 * np.pi * 98 * x)) + 0.5 * np.sign(np.sin(2 * np.pi * 147 * x))
                sfx[s0:s0 + m] += 0.22 * sq * np.minimum(1, (0.5 - x) / 0.05)
        for hit in sc.get("hits", []):
            s0 = int((before + hit) * SR); m = int(0.6 * SR); x = tt(m)
            if s0 + m < n:
                sfx[s0:s0 + m] += 0.55 * np.exp(-x * 6) * np.sin(2 * np.pi * (60 + 90 * np.exp(-x * 14)) * x)
                sfx[s0:s0 + m] += 0.12 * np.exp(-x * 25) * np.random.default_rng(7).standard_normal(m)
        before += sc["duration"]
    mix = music + voice + sfx
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.92
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())


def encode_scene(ctx, idx, sc, before, total, path):
    nf = int(round(sc["duration"] * R.FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{R.W}x{R.H}", "-r", str(R.FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "8", "-pix_fmt", "yuv420p", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(nf):
        p.stdin.write(render_frame(ctx, idx, sc, f / R.FPS, before, total).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError("ffmpeg failed")


def main():
    spec = json.load(open(sys.argv[1]))
    R.SCENES["stage"] = scene_stage
    import coin
    R.SCENES["host"] = coin.scene_host; R.SCENES["versus"] = coin.scene_versus; R.SCENES["hook"] = coin.scene_hook
    import story; R.SCENES["story"] = story.scene_story
    ctx = R.Ctx(spec)
    scenes = spec["scenes"]; total = sum(s["duration"] for s in scenes)
    if "--frames" in sys.argv:
        od = sys.argv[sys.argv.index("--frames") + 1]; os.makedirs(od, exist_ok=True); before = 0
        fr = [float(x) for x in spec.get("preview_fracs", [0.5, 0.92])]
        for i, sc in enumerate(scenes):
            for fx in fr:
                render_frame(ctx, i, sc, sc["duration"] * fx, before, total).save(f"{od}/s{i}_{int(fx*100)}.jpg", quality=88)
            before += sc["duration"]
        print("frames ->", od); return
    out = spec["out"]; work = tempfile.mkdtemp(prefix="reelpro_"); files = []; before = 0
    for i, sc in enumerate(scenes):
        fp = os.path.join(work, f"s{i:02d}.mp4"); encode_scene(ctx, i, sc, before, total, fp); files.append(fp); before += sc["duration"]
    lst = os.path.join(work, "l.txt"); open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    joined = os.path.join(work, "j.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined], check=True)
    wav = os.path.join(work, "a.wav"); build_audio(spec, total, wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-vf", "noise=alls=4:allf=t", "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", "14",
                    "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-g", "60",
                    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(work, ignore_errors=True)
    print("rendered", out, f"{total:.1f}s")


if __name__ == "__main__":
    main()
