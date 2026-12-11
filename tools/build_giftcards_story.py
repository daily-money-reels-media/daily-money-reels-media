import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_gift"; os.makedirs(VO, exist_ok=True)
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


# S1 - junk drawer (hook)
cards = [{"t": 0.0, "label": "$25", "x": 330, "y": 720, "rot": -14}, {"t": 0.25, "label": "$50", "x": 520, "y": 690, "rot": 6},
         {"t": 0.5, "label": "$40", "x": 720, "y": 720, "rot": 16}, {"t": 0.75, "label": "$129", "x": 520, "y": 830, "rot": -4}]
ls, end = say([("bill", "I just found $244 in my junk drawer!", "I just found two hundred forty-four bucks in my junk drawer!", {"mood": "shock"}),
               ("penny", "Gift cards, Bill?", "Gift cards, Bill?", {"mood": "smug"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0], "kaching": [0.25, 0.5, 0.75],
     "props_back": [{"type": "drawer_cards", "x": 540, "y": 960, "cards": cards}],
     "props": [{"type": "pop", "text": "$244", "x": 540, "y": 250, "t": 0.0, "size": 120, "color": "accent"}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 210, 1180]], "mood": "shock", "gesture": True},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[ls[1]["at"] - 0.6, 1250, 1200], [ls[1]["at"] - 0.05, 880, 1200]], "mood": "smug"}]})

# S2 - the phone shows the balances
notes = [{"t": 0.2, "title": "Coffee card", "sub": "$25 left"}, {"t": 0.45, "title": "Pizza card", "sub": "$50 left"},
         {"t": 0.7, "title": "Movie card", "sub": "$40 left"}, {"t": 0.95, "title": "Store credit", "sub": "$129 left"}]
assert sum(int(n["sub"][1:].split()[0]) for n in notes) == 244
ls, end = say([("penny", "That's the average for people with unused gift cards.", "That's the average for people with unused gift cards.")], 1.1)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "kaching": [n["t"] for n in notes],
     "props": [{"type": "phone", "x": 540, "y": 700, "w": 520, "h": 740, "t0": 0.0, "header": "Balances", "notes": notes},
               {"type": "pop", "text": "$244 avg", "x": 540, "y": 225, "t": 1.3, "size": 100, "color": "accent2"}],
     "actors": [{"id": "penny", "kind": "penny", "r": 95, "keys": [[0, 900, 1450]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 100, "keys": [[0, 190, 1440]], "mood": "shock", "gesture": False}]})

# S3 - the stat
ls, end = say([("penny", "43% of us have at least one we never used.", "Forty-three percent of us have at least one we never used.", {"no_bubble": True}),
               ("penny", "That's about $27 billion, just sitting there.", "That's about twenty-seven billion dollars, just sitting there.", {"no_bubble": True})], 0.4)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.7, 4.0), 2), "lines": ls, "hits": [1.9],
     "title": ["Have an *unused* gift card", "or store credit"], "title_size": 62, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": 43, "t": 0.1, "fill_time": 1.6},
               {"type": "pop", "text": "43%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent4", "box": False,
                "sub": "about $27 billion sitting unused", "sub_size": 44}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "shock"}]})

# S4 - the lesson + joke
ls, end = say([("penny", "Gift cards are real money.", "Gift cards are real money."),
               ("penny", "Use them, or regift them.", "Use them, or regift them."),
               ("bill", "So... I'm rich?", "So... I'm rich?", {"mood": "smile"}),
               ("penny", "You're $244 rich.", "You're two hundred forty-four dollars rich.", {"mood": "smug"})], 0.3, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.5, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 380, "t": 0.2, "lines": ["USE IT", "REGIFT IT", "CHECK THE BALANCE"], "size": 54}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "smile"}]})

# S5 - outro, loops back to the junk drawer
ls, end = say([("penny", "Now go check your junk drawer!", "Now go check YOUR junk drawer!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Check your", "*junk drawer.*"], "size": 96,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_gift_story_pro.mp4", "tag": "MONEY STORY",
        "source": "Bankrate/YouGov gift card survey (Aug 2024; latest): 43% of US adults hold an unused gift card, voucher or store credit, $244 average, ~$27B total. Bill's cards are a made-up example.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_gift.json", "w"))
print("total", round(T[0], 1), "s")
