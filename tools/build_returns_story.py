import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_ret"; os.makedirs(VO, exist_ok=True)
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


HOLIDAY_SALES = 1.013e12   # NRF 2026 Nov-Dec forecast
RET_RATE = 0.17            # NRF/Happy Returns: retailers expect 17% of holiday sales returned
RETURNS_B = round(HOLIDAY_SALES * RET_RATE / 1e9)
assert RETURNS_B == 172

# S1 - the ugly sweater (hook)
ls, end = say([("penny", "Hate your gift? You're not alone: $172 billion.", "Hate your gift? You're not alone. A hundred seventy-two billion dollars!", {"mood": "smile"}),
               ("bill", "Grandma knitted my FACE on it.", "Grandma knitted my FACE on it.", {"mood": "worried"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0],
     "props": [{"type": "sweater", "x": 600, "y": 1120, "t": -2, "scale": 0.95},
               {"type": "pop", "text": f"${RETURNS_B}B", "sub": "in holiday returns", "sub_dark": True, "x": 540, "y": 240, "t": 0.0, "size": 110, "color": "accent2"}],
     "actors": [{"id": "bill", "kind": "bill", "r": 105, "keys": [[0, 600, 860]], "mood": "worried", "gesture": False},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 900, 1500]], "mood": "smile"}]})

# S2 - the stat
ls, end = say([("penny", "Stores expect 17% of holiday sales to come back.", "Stores expect seventeen percent of holiday sales to come back.", {"no_bubble": True}),
               ("penny", "That's about 1 in 6 gifts.", "That's about one in six gifts!", {"no_bubble": True})], 0.4)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.5, 4.0), 2), "lines": ls, "hits": [1.9],
     "title": ["Holiday sales stores", "expect to come *back*"], "title_size": 62, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": 17, "t": 0.1, "fill_time": 1.2},
               {"type": "pop", "text": "17%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent4", "box": False,
                "sub": f"about ${RETURNS_B}B of a $1.013T season", "sub_size": 42}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "shock"}]})

# S3 - the returns counter twist
ls, end = say([("penny", "But returns have rules. Got the gift receipt?", "But returns have rules. Got the gift receipt?"),
               ("bill", "I used it as a napkin.", "I used it as a napkin.", {"mood": "shock"})], 0.3, gap=0.3)
add({"type": "story", "bg": "store", "register_text": "RETURNS", "duration": round(end + 0.4, 2), "lines": ls,
     "buzz_sfx": [ls[1]["at"] + ls[1]["dur"] - 0.1],
     "props": [{"type": "sweater", "x": 760, "y": 960, "t": -2, "scale": 0.55}],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 320, 1170]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 95, "keys": [[0, 820, 1500]], "mood": "worried"}]})

# S4 - the lesson
ls, end = say([("penny", "No receipt can mean store credit, or no refund.", "No receipt can mean store credit, or no refund at all."),
               ("penny", "Keep receipts. Check the deadline.", "Keep the receipt. Check the deadline.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 380, "t": 0.2, "lines": ["GIFT RECEIPT", "RETURN DEADLINE", "DON'T WAIT"], "size": 54}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried"}]})

# S5 - the joke
ls, end = say([("bill", "Guess I'm keeping the sweater.", "Guess I'm keeping the sweater.", {"mood": "worried"}),
               ("penny", "Honestly? It suits you.", "Honestly? It suits you.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "sweater", "x": 690, "y": 1180, "t": -2, "scale": 0.8}],
     "actors": [{"id": "bill", "kind": "bill", "r": 95, "keys": [[0, 690, 970]], "mood": "worried", "gesture": False},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 260, 1190]], "mood": "smile"}]})

# S6 - outro, loops back to "gift"
ls, end = say([("penny", "Hate your gift? Follow us!", "Hate your gift? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Keep the", "*gift receipt.*"], "size": 96,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_returns_story_pro.mp4", "tag": "MONEY STORY",
        "source": "NRF/Happy Returns 2025 Retail Returns Landscape (retailers expect 17% of holiday sales returned). NRF 2026 forecast: $1.013T Nov-Dec sales. $172B = 17% x $1.013T (our estimate). Bill's sweater is a made-up example.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_ret.json", "w"))
print("total", round(T[0], 1), "s")
