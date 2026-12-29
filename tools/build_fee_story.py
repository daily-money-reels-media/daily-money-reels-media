import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_fee"; os.makedirs(VO, exist_ok=True)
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


P, R, Y = 200, 0.07, 30          # example: $200/month, 7% yearly return before fees, 30 years
LOW, HIGH = 0.0005, 0.01         # 0.05% index fund vs 1% fund
AVG96, AVG25 = 1.04, 0.40        # ICI: avg equity mutual fund expense ratio, 1996 vs 2025

def fv(p, r, y):
    m = r / 12
    return sum(p * (1 + m) ** (12 * y - k) for k in range(1, 12 * y + 1))

FL, FH = fv(P, R - LOW, Y), fv(P, R - HIGH, Y)
GAP = FL - FH
FLr, FHr, GAPr = round(FL, -2), round(FH, -2), round(GAP, -2)
assert (FLr, FHr, GAPr, P * 12 * Y) == (241600, 200900, 40700, 72000)

# S1 - hook
ls, end = say([("penny", "That 1% fund fee could cost you $40,000+.", "That one percent fund fee could cost you forty grand.", {"mood": "worried"}),
               ("bill", "One percent? That's basically nothing!", "One percent? That's basically nothing!", {"mood": "smile"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0],
     "props": [{"type": "phone", "x": 560, "y": 560, "w": 500, "h": 420, "t0": -1, "header": "New fund", "notes": [{"t": -0.5, "title": "Fund fee", "sub": "1.00% a year"}]}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 840, 1210]], "mood": "worried"}]})

# S2 - setup
ls, end = say([("penny", f"Say you invest ${P} a month for {Y} years.", "Say you invest two hundred a month for thirty years."),
               ("penny", "Same 7% return. Only the fee changes.", "Same seven percent return. Only the fee changes.")], 0.2, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 560, "y": 560, "w": 580, "h": 340, "t": -1, "lines": [f"${P}/MONTH", f"{Y} YEARS", "7% BEFORE FEES"], "size": 56}],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 300, 1180]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 850, 1210]], "mood": "smile"}]})

# S3 - the math
ls, end = say([("penny", f"0.05% fee: ${FLr:,.0f}.", "Point oh five percent: two forty-one six.", {"no_bubble": True}),
               ("penny", f"1% fee: ${FHr:,.0f}.", "One percent: two hundred thousand nine hundred.", {"no_bubble": True}),
               ("penny", "That's $40K+ gone.", "That's forty grand gone.", {"no_bubble": True})], 0.3, gap=0.25)
add({"type": "story", "bg": "plain", "duration": round(end + 0.6, 2), "lines": ls, "hits": [0.4, ls[1]["at"] + 0.4],
     "title": [f"${P}/mo for {Y} years", "*same 7% return*"], "title_size": 60, "title_y": 230,
     "props": [{"type": "pop", "text": f"0.05% fee: ${FLr:,.0f}", "x": 540, "y": 560, "t": 0.4, "size": 84, "color": "accent", "box": False},
               {"type": "pop", "text": f"1% fee: ${FHr:,.0f}", "x": 540, "y": 760, "t": ls[1]["at"] + 0.4, "size": 84, "color": "accent2", "box": False},
               {"type": "pop", "text": f"-${GAPr:,.0f}", "sub": "lost to the fee", "x": 540, "y": 1010, "t": ls[2]["at"], "size": 130, "color": "accent4", "box": False, "sub_size": 46}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "worried"}]})

# S4 - the lesson
ls, end = say([("penny", "Look up your fund's expense ratio.", "Look up your fund's expense ratio."),
               ("penny", f"Average stock fund in 2025: {AVG25:.2f}%.", "Average stock fund in twenty twenty-five? Point four percent.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 340, "t": 0.2, "lines": ["CHECK THE", "EXPENSE RATIO", f"AVG: {AVG25:.2f}%"], "size": 54}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried"}]})

# S5 - the joke
ls, end = say([("bill", "So the fund manager eats my lunch?", "So the fund manager eats my lunch?", {"mood": "worried"}),
               ("penny", "Every single day, Bill.", "Every single day, Bill.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 320, 1180]], "mood": "worried", "moods": [[ls[1]["at"] + 0.4, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 840, 1210]], "mood": "smile"}]})

# S6 - outro, echoes "fund fee"
ls, end = say([("penny", "Know your fund fee? Follow us!", "Know your fund fee? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Small fee,", "*big bill.*"], "size": 100,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_fee_story_pro.mp4", "tag": "MONEY STORY",
        "source": "Example: $200/month for 30 years, 7% yearly return before fees, monthly compounding, fees taken from the return. ICI: avg equity mutual fund expense ratio 0.40% (2025).",
        "scenes": scenes, "voices": voices, "captions": [], "preview_fracs": [0.0, 0.5, 0.95]}
json.dump(spec, open("/home/claude/reelkit/spec_fee.json", "w"))
print("total", round(T[0], 1), "s")
