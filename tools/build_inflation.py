import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_infl"; os.makedirs(VO, exist_ok=True)
k = Kokoro("/home/claude/voices/kokoro-v1.0.onnx", "/home/claude/voices/voices-v1.0.bin")
PENNY = ("af_heart", 1.17)
scenes, voices, captions = [], [], []
T = [0.0]; N = [0]


def tts(text):
    a, sr = k.create(text, voice=PENNY[0], speed=PENNY[1], lang="en-us")
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0] - 600): idx[-1] + 1200]
    f = f"{VO}/{N[0]:02d}.wav"; N[0] += 1; sf.write(f, a, sr)
    hop = sr // 30
    env = [float(np.sqrt(np.mean(a[i:i + hop] ** 2))) for i in range(0, len(a), hop)]
    m = max(env) or 1
    return f, len(a) / sr, [round(min(1, (e / m) ** 0.7 * 1.15), 3) for e in env]


def lines_for(items, start, gap=0.3, caption=True, mood=None):
    """items: (display_text, spoken_text[, extra]) -> line dicts timed from start; returns (lines, end)."""
    out = []; at = start
    for it in items:
        disp, spoken = it[0], it[1]
        f, d, env = tts(spoken)
        ln = {"at": round(at, 2), "dur": round(d, 2), "env": env, "text": disp}
        if len(it) > 2: ln.update(it[2])
        out.append(ln)
        voices.append({"t": T[0] + at, "file": f})
        if caption:
            captions.append({"t0": T[0] + at, "t1": T[0] + at + d, "text": disp, "scene": len(scenes)})
        at += d + gap
    return out, at - gap


def add(sc):
    scenes.append(sc); T[0] += sc["duration"]



r = 0.03
buy = [round(100 / (1 + r) ** y, 2) for y in range(21)]
print("10y:", round(100 / 1.03 ** 10, 2), "20y:", buy[-1])

# 0 hook
ls, end = lines_for([("Prices up again? Here's *inflation*, simplified.", "Prices up again? Here's inflation, simplified!")], 0.3, caption=False)
add({"type": "host", "duration": round(end + 0.4, 2), "title": ["*Inflation*, simplified"], "lines": ls})

# 1 what it is
ls, end = lines_for([("Inflation means prices rise over time, so each dollar buys a little less.",
                      "Inflation means prices rise over time. So each dollar buys a little less.")], 0.3)
add({"type": "text", "duration": round(end + 0.5, 2), "lines": ["Prices go *up*", "Your dollar buys *less*"], "size": 84, "top": 600,
     "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72}})

# 2 stat
ls, end = lines_for([("Over the past year, US prices rose 3.7%.", "Over the past year, U.S. prices rose three point seven percent.")], 0.15)
ct = min(1.4, end * 0.6)
add({"type": "stat", "duration": round(end + 0.6, 2), "label": "US prices, past 12 months", "value": 3.7, "suffix": "%", "decimals": 1,
     "size": 230, "count_time": round(ct, 2), "sub": ["CPI, Sept 2026 (BLS)"],
     "ticks": [round(0.35 + 0.07 * i, 2) for i in range(int(ct / 0.07))], "hits": [round(0.35 + ct, 2)],
     "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72, "mood": "shock"}})

# 3 target vs now
ls, end = lines_for([("The Fed aims for about 2%. Right now, we're running hotter.", "The Fed aims for about two percent. Right now, we're running hotter.")], 0.3)
add({"type": "bar_compare", "duration": round(max(4.2, end + 0.6), 2), "title": "Fed goal vs. now", "decimals": 1, "suffix": "%",
     "bars": [{"label": "Fed goal", "value": 2.0, "color": "accent3", "sub": "long-run target*"}, {"label": "Now", "value": 3.7, "color": "accent4", "sub": "CPI, Sept 2026"}],
     "lines_voice": ls, "coin": {"x": 120, "y": 560, "r": 64}})

# 4 quiz
ls, end = lines_for([("Quiz! Prices rise 3% a year for 10 years. What does $100 buy?",
                      "Quiz! Prices rise three percent a year, for ten years. What does a hundred dollars buy?")], 0.2)
cs = end + 0.2; rv = cs + 2.4
ls2, end2 = lines_for([("B! About $74 worth.", "B! About seventy-four dollars worth.", {"mood": "smug"})], rv + 0.25, caption=False)
add({"type": "quiz", "duration": round(end2 + 0.5, 2), "question": ["3% inflation for *10 years.*", "$100 buys...?"],
     "options": ["$97 worth", "$74 worth", "$50 worth"], "answer": 1, "count_start": round(cs, 2), "reveal": round(rv, 2),
     "reveal_text": "Same bill. Smaller cart.", "ticks": [round(cs + 0.8 * i, 2) for i in range(3)], "hits": [round(rv, 2)],
     "lines": ls + ls2, "coin": {"x": 930, "y": 1290, "r": 72}})

# 5 shrinking cash
ls, end = lines_for([("Cash in a drawer quietly shrinks. In 20 years, it buys about half as much.",
                      "Cash in a drawer quietly shrinks. In twenty years, it buys about half as much.")], 0.6)
dur = round(max(6.0, end + 0.8), 2)
add({"type": "line_race", "duration": dur, "title": "What $100 in cash can buy", "x": list(range(21)), "x_ticks": [0, 5, 10, 15, 20],
     "x_label": "Years at 3% inflation", "draw_time": round(dur - 1.8, 2), "y_max": 100,
     "series": [{"name": "Buying power", "values": buy, "color": "accent4"}], "prefix": "$",
     "lines_voice": ls, "coin": {"x": 985, "y": 1300, "r": 55, "mood": "shock"}})

# 6 takeaway
ls, end = lines_for([("That's why many people use high-yield savings, invest long term, and push for raises.",
                      "That's why many people use high yield savings, invest for the long term, and push for raises that beat inflation.")], 0.3)
add({"type": "text", "duration": round(end + 0.6, 2), "lines": ["Ways people fight it:", "1. *High-yield* savings", "2. *Invest* long term", "3. Raises that *beat* it"],
     "size": 74, "top": 500, "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72}})

# 7 outro
ls, end = lines_for([("Follow me. See you tomorrow!", "Follow me. See you tomorrow!")], 0.5, caption=False)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Prices rise.", "*Grow your money faster.*"], "size": 84,
     "cta": "Follow for a money fact every day", "note": "Educational only, not financial advice.",
     "lines_voice": ls, "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_inflation_pro.mp4",
        "source": "CPI-U 12-mo change, Sept 2026 (BLS; Oct 12-mo figure not published). *Fed targets 2% PCE inflation. Quiz/chart: hypothetical 3%/yr.",
        "scenes": scenes, "voices": voices, "captions": captions}
json.dump(spec, open("/home/claude/reelkit/spec_infl.json", "w"))
print("total", round(T[0], 1), "s")
