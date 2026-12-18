import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_tip"; os.makedirs(VO, exist_ok=True)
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


OBLIGATED = 38          # Bankrate 2025 Holiday Tipping Survey: feel obligated to tip regardless of service
USPS_GIFT, USPS_YEAR = 20, 50   # USPS: noncash gift worth $20 or less per occasion, $50 per customer per year; never cash
assert USPS_YEAR > USPS_GIFT

# S1 - the envelope (hook)
ls, end = say([("penny", f"Your mail carrier can't take this ${USPS_GIFT}.", "Your mail carrier can't take this twenty.", {"mood": "worried"}),
               ("bill", "Not even a holiday tip?!", "Not even a holiday tip?!", {"mood": "shock"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0], "buzz_sfx": [0.05],
     "props": [{"type": "pop", "text": f"${USPS_GIFT} TIP", "sub": "cash in an envelope", "sub_dark": True, "x": 540, "y": 250, "t": -1, "size": 110, "color": "accent"}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1160]], "mood": "smile", "moods": [[ls[1]["at"] - 0.1, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 830, 1200]], "mood": "worried"}]})

# S2 - the rule
ls, end = say([("penny", "Federal ethics rules: no cash, checks, or cash-like gift cards.", "Federal ethics rules. No cash, no checks, no cash-like gift cards.", {"no_bubble": True}),
               ("penny", f"A gift worth ${USPS_GIFT} or less is OK.", "A gift worth twenty dollars or less is O.K.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.5, 2), "lines": ls, "hits": [ls[1]["at"] + 0.2],
     "title": ["Tipping your", "*mail carrier*"], "title_size": 66, "title_y": 230,
     "props": [{"type": "pop", "text": "NO CASH", "x": 540, "y": 560, "t": 0.5, "size": 120, "color": "accent4", "box": False},
               {"type": "pop", "text": "No checks or Visa-type cards", "x": 540, "y": 760, "t": 1.4, "size": 52, "color": "fg", "box": False},
               {"type": "pop", "text": f"Gift up to ${USPS_GIFT}", "sub": f"max ${USPS_YEAR} per customer per year", "x": 540, "y": 1040, "t": ls[1]["at"] + 0.2, "size": 110, "color": "accent", "box": False, "sub_size": 44}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "smile"}]})

# S3 - the stat
ls, end = say([("penny", f"And {OBLIGATED}% of us tip because we feel we have to.", "And thirty-eight percent of us tip because we feel we have to.", {"no_bubble": True}),
               ("penny", "Not because of the service.", "Not because of the service.", {"no_bubble": True})], 0.4)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.5, 4.0), 2), "lines": ls, "hits": [1.9],
     "title": ["Feel *obligated* to tip,", "no matter the service"], "title_size": 60, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": OBLIGATED, "t": 0.1, "fill_time": 1.4},
               {"type": "pop", "text": f"{OBLIGATED}%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent4", "box": False}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "shock"}]})

# S4 - the lesson + joke
ls, end = say([("penny", "Set a tip budget. Start with who went above and beyond.", "Set a tip budget. Start with who went above and beyond."),
               ("bill", "So... cookies for the mail carrier?", "So... cookies for the mail carrier?", {"mood": "smile"}),
               ("penny", "Cookies count.", "Cookies count!", {"mood": "smile"})], 0.3, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 380, "t": 0.2, "lines": ["SET A TIP BUDGET", "ABOVE & BEYOND FIRST", "CHECK THE RULES"], "size": 52}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "smile"}]})

# S5 - outro, loops back to the tip
ls, end = say([("penny", "Tipping your mail carrier? Follow us!", "Tipping your mail carrier? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Tip smart,", "*not cash.*"], "size": 96,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_tip_story_pro.mp4", "tag": "MONEY STORY",
        "source": "USPS gift rules for carriers: noncash gifts of $20 or less per occasion, $50 per customer per year; no cash or cash equivalents. Bankrate 2025 Holiday Tipping Survey (latest): 38% feel obligated to tip regardless of service.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_tip.json", "w"))
print("total", round(T[0], 1), "s")
