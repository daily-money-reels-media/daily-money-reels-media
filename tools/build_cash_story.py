import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_cash"; os.makedirs(VO, exist_ok=True)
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


GIFT, RATE = 100, 0.07     # hypothetical: $100 gift, 7% average yearly return, compounded yearly
grow = lambda p, y: p * (1 + RATE) ** y
Y10, Y30, Y50 = round(grow(GIFT, 10)), round(grow(GIFT, 30)), round(grow(GIFT, 50))
HALF50 = round(grow(GIFT / 2, 50))
assert (Y10, Y30, Y50, HALF50) == (197, 761, 2946, 1473)

# S1 - the card from Grandma (hook)
ls, end = say([("penny", "Don't spend your Christmas money yet.", "Don't spend your Christmas money yet!", {"mood": "smile"}),
               ("bill", "But it's a hundred bucks from Grandma!", "But it's a hundred bucks from Grandma!", {"mood": "smug"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0], "kaching": [0.4],
     "props": [{"type": "note", "x": 540, "y": 500, "w": 560, "h": 340, "t": -1, "lines": ["MERRY XMAS!", "LOVE, GRANDMA", f"${GIFT}"], "size": 56}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 700, 1220]], "mood": "smile"}]})

# S2 - the growth
ls, end = say([("penny", f"Say it grows 7% a year. In 10 years, ${Y10}.", "Say it grows seven percent a year. In ten years, a hundred ninety-seven.", {"no_bubble": True}),
               ("penny", f"In 30 years, ${Y30}.", "In thirty years, seven sixty-one.", {"no_bubble": True}),
               ("penny", f"In 50 years? ${Y50:,}.", "In fifty years? Twenty-nine forty-six!", {"no_bubble": True})], 0.3, gap=0.25)
add({"type": "story", "bg": "plain", "duration": round(end + 0.6, 2), "lines": ls, "hits": [ls[2]["at"] + 0.9],
     "title": [f"${GIFT} at 7% a year", "*(example)*"], "title_size": 64, "title_y": 230,
     "props": [{"type": "pop", "text": f"10 yrs: ${Y10}", "x": 540, "y": 560, "t": ls[0]["at"] + 2.2, "size": 90, "color": "accent3", "box": False},
               {"type": "pop", "text": f"30 yrs: ${Y30}", "x": 540, "y": 760, "t": ls[1]["at"] + 0.8, "size": 100, "color": "accent2", "box": False},
               {"type": "pop", "text": f"${Y50:,}", "sub": "after 50 years", "x": 540, "y": 1060, "t": ls[2]["at"] + 0.9, "size": 190, "color": "accent", "box": False, "sub_size": 46}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "smile"}]})

# S3 - the twist
ls, end = say([("bill", "From ONE card?!", "From ONE card?!", {"mood": "shock"}),
               ("penny", "That's compounding: your money earns money on its earnings.", "That's compounding. Your money earns money on its earnings.")], 0.25, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 320, 1160]], "mood": "shock"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 780, 1190]], "mood": "smile"}]})

# S4 - the lesson
ls, end = say([("penny", "You don't have to save all of it.", "You don't have to save all of it."),
               ("penny", f"Even half could be ${HALF50:,} someday.", "Even half could be fourteen seventy-three someday.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 380, "t": 0.2, "lines": ["SPEND SOME", "SAVE SOME", "LET SOME GROW"], "size": 58}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "smile"}]})

# S5 - the joke
ls, end = say([("bill", "So Grandma's basically a hedge fund.", "So Grandma's basically a hedge fund.", {"mood": "smug"}),
               ("penny", "Grandma's the best investor we know.", "Grandma's the best investor we know.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 740, 1160]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 290, 1190]], "mood": "smile"}]})

# S6 - outro, loops back to "Christmas money"
ls, end = say([("penny", "Got Christmas money? Follow us!", "Got Christmas money? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Spend some.", "*Let some grow.*"], "size": 96,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice. Returns are not guaranteed.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_cash_story_pro.mp4", "tag": "MONEY STORY",
        "source": "Hypothetical: $100 growing 7% a year, compounded yearly, no fees or taxes; real returns vary and can be negative. $100 -> $197 (10 yrs), $761 (30 yrs), $2,946 (50 yrs). Bill's gift is a made-up example.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_cash.json", "w"))
print("total", round(T[0], 1), "s")
