import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_ccdebt"; os.makedirs(VO, exist_ok=True)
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







P, apr = 1654, 0.2236
r = apr / 12
m12 = P * r / (1 - (1 + r) ** -12)
int12 = m12 * 12 - P
b, n, int50 = P, 0, 0.0
while b > 0.005:
    it = b * r; int50 += it; b = b + it - 50; n += 1
print("m12", round(m12, 2), "int12", round(int12), "months50", n, "int50", round(int50))

# 0 hook: slam
ls, end = lines_for([("Wait... $1.29 TRILLION?!", "Wait... one point two nine TRILLION?!", {"wave": False})], 0.3, caption=False)
add({"type": "hook", "style": "slam", "duration": round(end + 0.45, 2), "big": "$1.29T", "sub": ["on *credit cards*"],
     "size": 240, "hits": [0.0], "lines": ls})

# 1 host
ls, end = lines_for([("That's what Americans owe on credit cards. And holiday bills land in January.",
                      "That's what Americans owe on credit cards. And holiday bills land in January.")], 0.1, caption=False)
add({"type": "host", "duration": round(end + 0.3, 2), "title": ["Holiday bills are *coming*"], "title_size": 80,
     "instant": True, "bubble_y": 780, "coin_y": 1110, "lines": ls})

# 2 bars: interest on a $1,654 holiday bill
ls, end = lines_for([("On a $1,654 bill at 22%: pay in full, $0. Over a year, $207. $50 a month, $941.",
                      "On a sixteen fifty-four holiday bill? Pay in full, zero. Over a year, two oh seven. Fifty a month? Nine forty-one!")], 0.3)
add({"type": "bar_compare", "duration": round(max(4.0, end + 0.5), 2), "title": "Interest on a $1,654 holiday bill", "prefix": "$",
     "bars": [{"label": "Pay in full", "value": 0, "color": "accent"}, {"label": "12 months", "value": round(int12), "color": "accent2"},
              {"label": "$50/month", "value": round(int50), "color": "accent4"}],
     "lines_voice": ls, "coin": {"x": 130, "y": 520, "r": 60}})

# 3 quiz
ls, end = lines_for([("Quiz! Paying $50 a month, how long until it's gone?", "Quiz! Paying fifty a month, how long until it's gone?")], 0.15)
cs = end + 0.15; rv = cs + 2.4
ls2, end2 = lines_for([("B! 52 months.", "B! Fifty-two months!", {"mood": "shock"})], rv + 0.2, caption=False)
add({"type": "quiz", "duration": round(end2 + 0.4, 2), "question": ["$1,654 at 22%, $50 a month.", "Paid off in...?"],
     "options": ["1 year", "4+ years", "10 years"], "answer": 1, "count_start": round(cs, 2), "reveal": round(rv, 2),
     "reveal_text": "52 months of payments", "ticks": [round(cs + 0.8 * i, 2) for i in range(3)], "hits": [round(rv, 2)],
     "lines": ls + ls2, "coin": {"x": 930, "y": 1290, "r": 72}})

# 4 stat: pay this to be done in a year
ls, end = lines_for([("To be done in a year, pay about $155 a month.", "Want it gone in a year? Pay about one fifty-five a month.")], 0.15)
ct = min(1.2, end * 0.5)
add({"type": "stat", "duration": round(end + 0.5, 2), "label": "Pay this monthly to clear it in a year", "value": round(m12), "prefix": "$",
     "size": 240, "count_time": round(ct, 2), "sub": ["or pay in full and owe $0 interest"],
     "ticks": [round(0.35 + 0.07 * i, 2) for i in range(int(ct / 0.07))], "hits": [round(0.35 + ct, 2)],
     "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72, "mood": "smug"}})

# 5 outro
ls, end = lines_for([("Follow me. See you tomorrow!", "Follow me. See you tomorrow!")], 0.3, caption=False)
add({"type": "outro", "duration": round(end + 0.8, 2), "lines": ["Gifts fade.", "*Interest doesn't.*"], "size": 92,
     "cta": "Follow for a money fact every day", "note": "Educational only, not financial advice.",
     "lines_voice": ls, "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_cc_debt_pro.mp4",
        "source": "NY Fed Household Debt and Credit, Q3 2026 ($1.29T). Fed G.19: 22.36% avg APR, accounts assessed interest. Payoff math: hypothetical, monthly compounding.",
        "scenes": scenes, "voices": voices, "captions": captions}
json.dump(spec, open("/home/claude/reelkit/spec_cc.json", "w"))
print("total", round(T[0], 1), "s")
