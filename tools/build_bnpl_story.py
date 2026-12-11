import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_bnpl"; os.makedirs(VO, exist_ok=True)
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


# S1 - the store (hook)
ls, end = say([("bill", "I got $400 of gifts for $100. Genius.", "I got four hundred bucks of gifts for a hundred. Genius!", {"mood": "smug"}),
               ("penny", "Bill... that's pay in 4.", "Bill... that's pay in four.", {"mood": "worried"})], 0.1, gap=0.35)
add({"type": "story", "bg": "store", "duration": round(end + 0.35, 2), "lines": ls,
     "kaching": [0.0, 0.55], "hits": [0.0],
     "props_back": [{"type": "bags", "x": 170, "y": 1335, "times": [0.0, 0.2, 0.4, 0.6, 0.8], "dx": 75}],
     "props": [{"type": "pop", "text": "$100 TODAY", "x": 540, "y": 230, "t": 0.0, "size": 96, "color": "accent"}],
     "actors": [{"id": "bill", "kind": "bill", "r": 150, "keys": [[0, 400, 1130]], "mood": "smug"},
                {"id": "penny", "kind": "penny", "r": 120, "keys": [[ls[1]["at"] - 0.6, 1260, 1170], [ls[1]["at"] - 0.05, 820, 1170]], "mood": "worried"}]})

# S2 - phone montage: plan after plan
ls, end = say([("penny", "He's not alone. $21.3 billion on BNPL this season!",
                "He's not alone. Twenty-one point three billion dollars on B.N.P.L. this season!")], 1.1)
notes = [{"t": 0.2, "title": "Approved ✓", "sub": "Shoes · 4 x $30"},
         {"t": 0.45, "title": "Approved ✓", "sub": "Headphones · 4 x $40"},
         {"t": 0.7, "title": "Approved ✓", "sub": "Toys · 4 x $20"},
         {"t": 0.95, "title": "Approved ✓", "sub": "Jacket · 4 x $10"}]
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "kaching": [n["t"] for n in notes],
     "props": [{"type": "phone", "x": 540, "y": 700, "w": 520, "h": 740, "t0": 0.0, "header": "Pay in 4", "notes": notes},
               {"type": "pop", "text": "$21.3B", "x": 540, "y": 225, "t": ls[0]["at"] + 1.2, "size": 100, "color": "accent2"}],
     "actors": [{"id": "penny", "kind": "penny", "r": 95, "keys": [[0, 900, 1450]], "mood": "worried"},
                {"id": "bill", "kind": "bill", "r": 100, "keys": [[0, 190, 1440]], "mood": "smug", "gesture": False}]})

# S3 - January: everything is due
dues = [{"t": 1.0, "title": "Due Fri", "sub": "Shoes · $30"}, {"t": 1.35, "title": "Due Fri", "sub": "Headphones · $40"},
        {"t": 1.7, "title": "Due Fri", "sub": "Toys · $20"}, {"t": 2.05, "title": "Due Fri", "sub": "Jacket · $10"}]
ls, end = say([("bill", "Wait... they're ALL due this week?!", "Wait... they're ALL due this week?!", {"mood": "shock"})], 2.6)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "vibrate": [n["t"] for n in dues],
     "props": [{"type": "calendar", "x": 790, "y": 470, "w": 330, "h": 380, "pages": [["DEC", "24", 0], ["JAN", "2", 0.6]]},
               {"type": "phone", "x": 330, "y": 900, "w": 470, "h": 780, "t0": 0.8, "header": "Payments due", "style": "due", "notes": dues}],
     "actors": [{"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 800, 1180]], "mood": "worried", "moods": [[1.0, "shock"]]}]})

# S4 - the stat
ls, end = say([("penny", "Almost half of them paid late!", "Almost half of them paid late!", {"no_bubble": True})], 0.4)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.6, 4.2), 2), "lines": ls, "hits": [1.9],
     "title": ["Paid a pay-in-4 bill *late*", "in the past year"], "title_size": 62, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": 47, "t": 0.1, "fill_time": 1.6},
               {"type": "pop", "text": "47%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent4", "box": False}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "worried"}]})

# S5 - the lesson
ls, end = say([("penny", "Pay in 4 isn't free money.", "Pay in four isn't free money."),
               ("penny", "Treat every plan like a bill.", "Treat every plan like a bill."),
               ("bill", "Like... me?", "Like... me?", {"mood": "worried"}),
               ("penny", "Exactly.", "Exactly!", {"mood": "smug"})], 0.3, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.5, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 380, "t": 0.2, "lines": ["PAY IN 4", "= 4 BILLS", "Track every one"], "size": 58}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried"}]})

# S6 - outro
ls, end = say([("penny", "Follow for the real genius move.", "Follow for the real genius move.")], 0.25)
add({"type": "outro", "duration": round(end + 0.8, 2), "lines": ["Pay in 4", "*isn't free money.*"], "size": 90,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_bnpl_story_pro.mp4", "tag": "MONEY STORY",
        "source": "Adobe 2026 holiday forecast ($21.3B BNPL, Nov-Dec). LendingTree 2026 BNPL survey (47% paid late in past year). Bill's purchases are a hypothetical example.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_bnpl.json", "w"))
print("total", round(T[0], 1), "s")
