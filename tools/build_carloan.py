import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_car"; os.makedirs(VO, exist_ok=True)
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




P = 40000; r = 0.0717 / 12
def pay(n): return P * r / (1 - (1 + r) ** -n)
m48, m72 = pay(48), pay(72)
i48, i72 = m48 * 48 - P, m72 * 72 - P
extra = i72 - i48
def cum_interest(n, months):
    bal = P; tot = 0; out = [0]
    m = pay(n)
    for k in range(1, months + 1):
        if bal > 0.01:
            it = bal * r; tot += it; bal = bal + it - m
        out.append(round(tot))
    return out
x = list(range(0, 73, 3))
c48 = cum_interest(48, 72); c72 = cum_interest(72, 72)
c48 = [c48[i] for i in x]; c72 = [c72[i] for i in x]
print(round(m48), round(m72), round(i48), round(i72), round(extra))

# 0 hook
ls, end = lines_for([("A lower car payment could cost you *thousands.*", "A lower car payment could cost you thousands!")], 0.3, caption=False)
add({"type": "host", "duration": round(end + 0.4, 2), "title": ["*48* vs *72* month", "car loan"], "title_size": 74, "bubble_y": 790, "coin_y": 1110, "lines": ls})

# 1 versus
ls, end = lines_for([
    ("Same $40K car, same 7.17% rate. 48 months: $961 a month. 72 months: $685.",
     "Same forty K car, same rate. Forty-eight months? Nine sixty-one a month. Seventy-two months? Just six eighty-five."),
    ("But interest? $6,128 vs $9,337.", "But the interest? Sixty-one hundred, versus over ninety-three hundred.", {"mood": "shock"}),
    ("Total paid: $46,128 vs $49,337.", "All in, you pay forty-six thousand, versus forty-nine thousand three hundred.")],
    0.5, gap=0.25)
rows = [{"label": "Monthly payment", "l": "$961", "r": "$685"},
        {"label": "Total interest", "l": "$6,128", "r": "$9,337"},
        {"label": "Total paid", "l": "$46,128", "r": "$49,337"}]
for row, ln in zip(rows, ls): row["at"] = ln["at"]; row["dur"] = ln["dur"]
add({"type": "versus", "duration": round(end + 0.45, 2), "left": "48 months", "right": "72 months", "left_color": "accent", "right_color": "accent4",
     "rows": rows, "lines": ls, "coin_x": 965})

# 2 quiz
ls, end = lines_for([("Quiz! How much MORE interest does the 72-month loan cost?",
                      "Quiz! How much more interest does the seventy-two month loan cost?")], 0.2)
cs = end + 0.2; rv = cs + 2.4
ls2, end2 = lines_for([("B! About $3,200 more.", "B! About thirty-two hundred dollars more.", {"mood": "smug"})], rv + 0.25, caption=False)
add({"type": "quiz", "duration": round(end2 + 0.5, 2), "question": ["72 months costs", "how much *more* interest?"],
     "options": ["$900", "$3,200", "$9,300"], "answer": 1, "count_start": round(cs, 2), "reveal": round(rv, 2),
     "reveal_text": "For the same car.", "ticks": [round(cs + 0.8 * i, 2) for i in range(3)], "hits": [round(rv, 2)],
     "lines": ls + ls2, "coin": {"x": 930, "y": 1290, "r": 72}})

# 3 race
ls, end = lines_for([("The 48-month loan stops charging interest. The 72-month one keeps going.",
                      "The forty-eight month loan stops charging interest. The seventy-two month one? It keeps going.")], 0.6)
dur = round(max(6.0, end + 0.8), 2)
add({"type": "line_race", "duration": dur, "title": "Interest paid over time", "x": x, "x_ticks": [0, 24, 48, 72],
     "x_label": "Months", "draw_time": round(dur - 1.8, 2),
     "series": [{"name": "72 months", "values": c72, "color": "accent4"}, {"name": "48 months", "values": c48, "color": "accent"}],
     "prefix": "$", "compact": True, "lines_voice": ls, "coin": {"x": 985, "y": 1300, "r": 55, "mood": "shock"}})

# 4 takeaway
ls, end = lines_for([("Before you sign: compare the total cost, not just the monthly payment.",
                      "So before you sign, compare the total cost. Not just the monthly payment.")], 0.3)
add({"type": "text", "duration": round(end + 0.6, 2), "lines": ["Before you sign:", "1. Compare *total* cost", "2. Shorter = *less* interest", "3. Put more *down*"],
     "size": 70, "top": 500, "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72}})

# 5 outro
ls, end = lines_for([("Follow me. See you tomorrow!", "Follow me. See you tomorrow!")], 0.5, caption=False)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["A low payment isn't", "a *cheap car.*"], "size": 84,
     "cta": "Follow for a money fact every day", "note": "Educational only, not financial advice.",
     "lines_voice": ls, "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_car_loan_pro.mp4",
        "source": "Hypothetical $40K loan at 7.17% APR for both terms (avg 72-mo new-car rate at commercial banks, Q3 2026, Federal Reserve G.19). Your rate may differ.",
        "scenes": scenes, "voices": voices, "captions": captions}
json.dump(spec, open("/home/claude/reelkit/spec_car.json", "w"))
print("total", round(T[0], 1), "s")
