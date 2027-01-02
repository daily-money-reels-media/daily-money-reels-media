import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_sa"; os.makedirs(VO, exist_ok=True)
k = Kokoro("/home/claude/voices/kokoro-v1.0.onnx", "/home/claude/voices/voices-v1.0.bin")
VOICE = {"penny": ("af_heart", 1.15), "bill": ("am_puck", 1.12)}
scenes, voices = [], []
T = [0.0]; N = [0]


def tts(who, text):
    v, sp = VOICE[who]
    a, sr = k.create(text, voice=v, speed=sp, lang="en-us")
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0] - 600): idx[-1] + 1200]
    f = f"{VO}/{N[0]:02d}_{who}.wav"; N[0] += 1; sf.write(f, a, sr)
    hop = sr // 30
    env = [float(np.sqrt(np.mean(a[i:i + hop] ** 2))) for i in range(0, len(a), hop)]
    m = max(env) or 1
    return f, len(a) / sr, [round(min(1, (e / m) ** 0.7 * 1.15), 3) for e in env]


def say(items, start, gap=0.25):
    """items: (who, display, spoken[, extra]) -> timed lines; returns (lines, end)."""
    out = []; at = start
    for it in items:
        who, disp, spoken = it[0], it[1], it[2]
        f, d, env = tts(who, spoken)
        ln = {"who": who, "at": round(at, 2), "dur": round(d, 2), "env": env, "text": disp}
        if len(it) > 3: ln.update(it[3])
        out.append(ln); voices.append({"t": T[0] + at, "file": f})
        at += d + gap
    return out, at - gap


def add(sc):
    scenes.append(sc); T[0] += sc["duration"]


def run(debts, budget, order):
    d = [dict(x) for x in debts]; m = 0; interest = 0.0; first = None
    while any(x["b"] > 0.005 for x in d):
        m += 1
        for x in d:
            if x["b"] > 0: it = x["b"] * x["r"] / 12; x["b"] += it; interest += it
        pay = budget
        for x in d:
            if x["b"] > 0: p = min(x["min"], x["b"]); x["b"] -= p; pay -= p
        for x in sorted([x for x in d if x["b"] > 0], key=order):
            p = min(pay, x["b"]); x["b"] -= p; pay -= p
            if pay <= 0: break
        if first is None and any(x["b"] <= 0.005 for x in d): first = m
    return m, interest, first

# Example debts. 22.36% = Fed G.19 avg rate on cards assessed interest (Q3 2026); others are examples.
DEBTS = [{"b": 1000, "r": 0.08, "min": 40}, {"b": 5000, "r": 0.2236, "min": 120}, {"b": 3000, "r": 0.29, "min": 80}]
BUDGET = 400
SM, SI, SF = run(DEBTS, BUDGET, lambda x: x["b"])
AM, AI, AF = run(DEBTS, BUDGET, lambda x: -x["r"])
DIFF = round(SI - AI, -1)
assert (SM, round(SI), SF, AM, round(AI), AF, DIFF) == (31, 3019, 6, 30, 2740, 16, 280)

# S1 - hook
ls, end = say([("penny", f"Stop. Your debt snowball might cost you ${DIFF:.0f}.", "Stop. Your debt snowball might cost you two-eighty.", {"mood": "worried"}),
               ("bill", "But TikTok loves the snowball!", "But TikTok loves the snowball!", {"mood": "shock"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0],
     "props": [{"type": "note", "x": 560, "y": 560, "w": 600, "h": 360, "t": -1, "lines": ["LOAN $1,000", "CARD $5,000", "STORE CARD $3,000"], "size": 54}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] - 0.1, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 840, 1210]], "mood": "worried"}]})

# S2 - the two methods
ls, end = say([("penny", "Snowball: pay the smallest balance first.", "Snowball: pay the smallest balance first."),
               ("penny", "Avalanche: pay the highest rate first.", "Avalanche: pay the highest rate first.")], 0.2, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 560, "y": 560, "w": 600, "h": 420, "t": -1, "lines": ["SNOWBALL:", "SMALLEST FIRST", "AVALANCHE:", "HIGHEST % FIRST"], "size": 50}],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 300, 1180]], "mood": "worried"},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 850, 1210]], "mood": "smile"}]})

# S3 - the math
ls, end = say([("penny", f"Snowball: first debt gone in {SF} months. ${SI:,.0f} interest.", "Snowball: first debt gone in six months. Three thousand nineteen interest.", {"no_bubble": True}),
               ("penny", f"Avalanche: ${AI:,.0f}. About ${DIFF:.0f} less.", "Avalanche: twenty-seven forty. About two eighty less.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.6, 2), "lines": ls, "hits": [0.4, ls[1]["at"] + 0.4],
     "title": [f"$9,000 of debt, ${BUDGET}/month", "*(example)*"], "title_size": 58, "title_y": 230,
     "props": [{"type": "pop", "text": f"Snowball: ${SI:,.0f}", "sub": f"first win: month {SF}", "x": 540, "y": 560, "t": 0.4, "size": 88, "color": "accent2", "box": False, "sub_size": 46},
               {"type": "pop", "text": f"Avalanche: ${AI:,.0f}", "sub": f"first win: month {AF}", "x": 540, "y": 820, "t": ls[1]["at"] + 0.4, "size": 88, "color": "accent", "box": False, "sub_size": 46},
               {"type": "pop", "text": f"≈ ${DIFF:.0f} less", "x": 540, "y": 1080, "t": ls[1]["at"] + 1.6, "size": 110, "color": "accent", "box": False}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "smile"}]})

# S4 - the lesson
ls, end = say([("penny", f"But the avalanche's first win takes {AF} months.", "But the avalanche's first win takes sixteen months."),
               ("penny", "Pick the one you'll actually stick with.", "Pick the one you'll actually stick with.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "calendar", "x": 560, "y": 600, "w": 380, "h": 420, "pages": [["MONTH", str(SF), -1], ["MONTH", str(AF), 0.5]]}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried", "moods": [[ls[1]["at"], "smile"]]}]})

# S5 - the joke
ls, end = say([("bill", "I'll do both at once!", "I'll do both at once!", {"mood": "smile"}),
               ("penny", "That's called paying extra. Nice, Bill.", "That's called paying extra. Nice, Bill.", {"mood": "smile"})], 0.25, gap=0.4)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "kaching": [ls[1]["at"] + 0.3],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 320, 1180]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 840, 1210]], "mood": "smile"}]})

# S6 - outro, echoes "snowball"
ls, end = say([("penny", "Team snowball or avalanche? Follow us!", "Team snowball or avalanche? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Snowball or", "*avalanche?*"], "size": 104,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_sa_story_pro.mp4", "tag": "MONEY STORY",
        "source": "Example: $1,000 loan at 8%, $5,000 card at 22.36% (Fed G.19 avg rate on cards charged interest, Q3 2026), $3,000 store card at 29%; $400/month total, no new charges.",
        "scenes": scenes, "voices": voices, "captions": [], "preview_fracs": [0.0, 0.5, 0.95]}
json.dump(spec, open("/home/claude/reelkit/spec_sa.json", "w"))
print("total", round(T[0], 1), "s")
