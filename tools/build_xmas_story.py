import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_xmas"; os.makedirs(VO, exist_ok=True)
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


ONE_SET, LAST_YR, ALL364 = 52983.24, 51569.72, 223602.76   # PNC Christmas Price Index 2026
DRUMMERS_UP, LORDS = 8.4, 17000                             # biggest increase; most expensive gift
PERF_UP, GOODS_UP = 3.3, 1.6                                # performers vs physical goods
PCT = round((ONE_SET / LAST_YR - 1) * 100, 1)
assert PCT == 2.7

# S1 - Bill's big plan (hook)
ls, end = say([("penny", f"Bill wants to buy me all 12 Days. That's ${ONE_SET:,.0f}.", "Bill wants to buy me all twelve days. Fifty-three grand!", {"mood": "shock"}),
               ("bill", "True love has a budget?!", "True love has a budget?!", {"mood": "shock"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0], "kaching": [0.3],
     "props": [{"type": "note", "x": 540, "y": 520, "w": 600, "h": 380, "t": -1, "lines": ["BILL'S LIST:", "12 DAYS OF", "CHRISTMAS"], "size": 58},
               {"type": "pop", "text": f"${ONE_SET:,.0f}", "x": 540, "y": 240, "t": 0.0, "size": 110, "color": "accent2"}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] - 0.1, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 830, 1210]], "mood": "shock"}]})

# S2 - the index
ls, end = say([("penny", f"One of each: ${ONE_SET:,.0f}. Up {PCT}%.", "One of each: fifty-three grand. Up two point seven.", {"no_bubble": True}),
               ("penny", f"Every gift, every verse? ${ALL364:,.0f}.", "Every gift, every verse? Two twenty-three grand!", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.5, 2), "lines": ls, "hits": [0.4, ls[1]["at"] + 0.4],
     "title": ["The *Christmas*", "*Price Index*"], "title_size": 66, "title_y": 230,
     "props": [{"type": "pop", "text": f"${ONE_SET:,.2f}", "sub": f"one of each gift, +{PCT}%", "x": 540, "y": 600, "t": 0.4, "size": 120, "color": "accent2", "box": False, "sub_size": 44},
               {"type": "pop", "text": f"${ALL364:,.2f}", "sub": "all 364 gifts in the song", "x": 540, "y": 960, "t": ls[1]["at"] + 0.4, "size": 110, "color": "accent4", "box": False, "sub_size": 44}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "shock"}]})

# S3 - who got the raise
ls, end = say([("penny", f"Biggest jump? Twelve drummers, up {DRUMMERS_UP}%.", "Biggest jump? Twelve drummers, up eight point four percent.", {"no_bubble": True}),
               ("penny", "Performers' pay rose faster than the stuff.", "Performers' pay rose faster than the stuff.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.5, 2), "lines": ls, "hits": [0.6],
     "title": ["The band", "*got a raise*"], "title_size": 66, "title_y": 230,
     "props": [{"type": "pop", "text": f"+{DRUMMERS_UP}%", "sub": "12 drummers drumming", "x": 540, "y": 600, "t": 0.6, "size": 160, "color": "accent", "box": False, "sub_size": 46},
               {"type": "pop", "text": f"Performers +{PERF_UP}%", "x": 540, "y": 920, "t": ls[1]["at"] + 0.3, "size": 70, "color": "accent3", "box": False},
               {"type": "pop", "text": f"Goods +{GOODS_UP}%", "x": 540, "y": 1040, "t": ls[1]["at"] + 0.8, "size": 70, "color": "muted", "box": False}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "smile"}]})

# S4 - the lesson
ls, end = say([("penny", "That's inflation: services can rise faster.", "That's inflation. Services can rise faster."),
               ("penny", "So budget for the people, not just the presents.", "So budget for the people, not just the presents.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 660, "h": 380, "t": 0.2, "lines": ["GIFTS: +1.6%", "PEOPLE: +3.3%", "BUDGET FOR BOTH"], "size": 56}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried"}]})

# S5 - the joke
ls, end = say([("bill", "Fine. Just the partridge.", "Fine. Just the partridge.", {"mood": "smile"}),
               ("penny", "In a pear tree?", "In a pear tree?", {"mood": "smile"}),
               ("bill", "The tree costs EXTRA?!", "The tree costs EXTRA?!", {"mood": "shock"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 740, 1160]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 290, 1190]], "mood": "smile"}]})

# S6 - outro, loops back to "12 Days"
ls, end = say([("penny", "All 12 Days? Follow us!", "All twelve days? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Merry Christmas", "*from Penny & Bill*"], "size": 84,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_xmas_story_pro.mp4", "tag": "MONEY STORY",
        "source": "PNC Christmas Price Index 2026: one set of the 12 gifts $52,983.24 (+2.7% from $51,569.72); all 364 gifts $223,602.76; twelve drummers +8.4%; performers +3.3% vs goods +1.6%.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_xmas.json", "w"))
print("total", round(T[0], 1), "s")
