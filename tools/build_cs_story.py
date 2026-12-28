import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_cs"; os.makedirs(VO, exist_ok=True)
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


CASH = 5000                 # example amount kept in cash envelopes for a year
NAT = 0.0043                # FDIC national savings rate, Dec 2026
HY = 0.04                   # example high-yield savings APY (many accounts pay 4%+ in Dec 2026)
E0, ENAT, EHY = 0, round(CASH * NAT, 2), round(CASH * HY, 2)
assert (ENAT, EHY) == (21.5, 200.0)

# S1 - hook
ls, end = say([("penny", f"Cash stuffing? Your ${CASH:,} just earned $0.", "Cash stuffing? Your five grand just earned zero.", {"mood": "worried"}),
               ("bill", "Zero? But my envelopes are so cute!", "Zero? But my envelopes are so cute!", {"mood": "shock"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0],
     "props": [{"type": "note", "x": 560, "y": 560, "w": 580, "h": 320, "t": -1, "lines": ["CASH ENVELOPES", f"${CASH:,}"], "size": 60}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] - 0.1, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 840, 1210]], "mood": "worried"}]})

# S2 - setup
ls, end = say([("bill", "Rent, groceries, fun. All in cash!", "Rent, groceries, fun. All in cash!", {"mood": "smile"}),
               ("penny", "Great for spending. Bad for saving.", "Great for spending. Bad for saving.", {"mood": "smile"})], 0.2, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "kaching": [0.3],
     "props": [{"type": "note", "x": 560, "y": 560, "w": 580, "h": 340, "t": -1, "lines": ["RENT", "GROCERIES", "FUN"], "size": 60}],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 300, 1180]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 850, 1210]], "mood": "smile"}]})

# S3 - the math
ls, end = say([("penny", f"Average savings account? About ${ENAT:.2f} a year.", "Average savings account? About twenty-one fifty a year.", {"no_bubble": True}),
               ("penny", f"A 4% high-yield account? ${EHY:.0f}.", "A four percent high-yield account? Two hundred dollars.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.6, 2), "lines": ls, "hits": [0.4, ls[0]["at"] + 0.6, ls[1]["at"] + 0.4],
     "title": [f"${CASH:,} for *one year*"], "title_size": 64, "title_y": 250,
     "props": [{"type": "pop", "text": "Envelopes: $0", "x": 540, "y": 480, "t": 0.4, "size": 84, "color": "accent4", "box": False},
               {"type": "pop", "text": f"Avg savings: ${ENAT:.2f}", "sub": f"{NAT*100:.2f}% national rate", "x": 540, "y": 700, "t": ls[0]["at"] + 0.6, "size": 84, "color": "accent2", "box": False, "sub_size": 44},
               {"type": "pop", "text": f"High-yield: ${EHY:.0f}", "sub": f"{HY*100:.0f}% APY example", "x": 540, "y": 960, "t": ls[1]["at"] + 0.4, "size": 96, "color": "accent", "box": False, "sub_size": 44}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "smile"}]})

# S4 - the lesson
ls, end = say([("penny", "Keep spending cash in envelopes.", "Keep spending cash in envelopes."),
               ("penny", "Put savings in a high-yield account.", "Put savings in a high-yield account.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 340, "t": 0.2, "lines": ["SPENDING: ENVELOPES", "SAVINGS: HIGH-YIELD", "LABEL BOTH"], "size": 48}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried", "moods": [[ls[1]["at"], "smile"]]}]})

# S5 - the joke
ls, end = say([("bill", "But cash can't get hacked!", "But cash can't get hacked!", {"mood": "smile"}),
               ("penny", "It can get lost in the couch, Bill.", "It can get lost in the couch, Bill.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] + 0.4, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 840, 1210]], "mood": "smile"}]})

# S6 - outro, echoes "cash stuffing"
ls, end = say([("penny", "Still cash stuffing? Follow us!", "Still cash stuffing? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Spend in cash,", "*save at 4%.*"], "size": 96,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_cs_story_pro.mp4", "tag": "MONEY STORY",
        "source": "FDIC national savings rate: 0.43% (Dec 2026). 4% APY is an example; many high-yield accounts paid 4%+ in Dec 2026. $5,000 example, one year, no deposits.",
        "scenes": scenes, "voices": voices, "captions": [], "preview_fracs": [0.0, 0.5, 0.95]}
json.dump(spec, open("/home/claude/reelkit/spec_cs.json", "w"))
print("total", round(T[0], 1), "s")
