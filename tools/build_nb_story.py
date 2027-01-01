import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_nb"; os.makedirs(VO, exist_ok=True)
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


TOTAL = 81905                          # BLS Consumer Expenditures 2025: avg annual spending per household
HOUSING, TRANSPORT, FOOD = 33.9, 16.5, 13.0   # BLS shares of total spending, 2025
BIG3 = round(HOUSING + TRANSPORT + FOOD, 1)   # 63.4
BIG3_USD = TOTAL * BIG3 / 100
CUT5 = round(BIG3_USD * 0.05, -2)              # 5% trim on the big three
assert (BIG3, CUT5) == (63.4, 2600)

# S1 - hook
ls, end = say([("penny", "Stop. Your budget isn't about coffee.", "Stop. Your budget isn't about coffee.", {"mood": "worried"}),
               ("bill", "But cutting coffee is my whole plan!", "But cutting coffee is my whole plan!", {"mood": "shock"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0],
     "props": [{"type": "note", "x": 560, "y": 560, "w": 580, "h": 320, "t": -1, "lines": ["2027 BUDGET:", "NO MORE COFFEE"], "size": 58}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] - 0.1, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 840, 1210]], "mood": "worried"}]})

# S2 - the stat
ls, end = say([("penny", f"The average household spent ${TOTAL:,}.", "The average household spent about eighty-two grand.", {"no_bubble": True}),
               ("penny", "Housing, cars and food were 63% of it.", "Housing, cars and food were sixty-three percent of it.", {"no_bubble": True})], 0.4, gap=0.25)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.5, 4.0), 2), "lines": ls, "hits": [ls[1]["at"] + 0.2],
     "title": ["Where the *money* went", "(avg household, 2025)"], "title_size": 60, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": 63, "t": 0.1, "fill_time": 1.3},
               {"type": "pop", "text": f"{BIG3}%", "x": 540, "y": 1215, "t": ls[1]["at"] + 0.2, "size": 160, "color": "accent4", "box": False,
                "sub": "housing + transportation + food", "sub_size": 42}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "smile"}]})

# S3 - the breakdown
ls, end = say([("penny", "Housing alone was about 34%.", "Housing alone was about thirty-four percent."),
               ("penny", "So start with rent, your car and groceries.", "So start with rent, your car and groceries.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 360, "t": 0.2, "lines": [f"HOUSING {HOUSING}%", f"TRANSPORT {TRANSPORT}%", f"FOOD {FOOD}%"], "size": 56}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried"}]})

# S4 - the math
ls, end = say([("penny", f"Trim those three by just 5%?", "Trim those three by just five percent?"),
               ("penny", f"That's about ${CUT5:,.0f} a year.", "That's about twenty-six hundred a year.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "kaching": [ls[1]["at"] + 0.3],
     "props": [{"type": "note", "x": 560, "y": 560, "w": 600, "h": 300, "t": 0.3, "lines": ["5% OFF THE BIG 3", f"≈ ${CUT5:,.0f}/YEAR"], "size": 58}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried", "moods": [[ls[1]["at"] + 0.3, "smile"]]}]})

# S5 - the joke
ls, end = say([("bill", "Step one: a $15-a-month budgeting app!", "Step one: a fifteen dollar a month budgeting app!", {"mood": "smile"}),
               ("penny", "That's another bill, Bill.", "That's another bill, Bill.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "buzz_sfx": [ls[1]["at"] + 0.2],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] + 0.4, "worried"]]},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 840, 1210]], "mood": "smile"}]})

# S6 - outro, echoes "coffee"
ls, end = say([("penny", "Big bills first, coffee later. Follow us!", "Big bills first, coffee later. Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Big bills first,", "*coffee later.*"], "size": 96,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_nb_story_pro.mp4", "tag": "MONEY STORY",
        "source": "BLS Consumer Expenditures 2025: avg household spent $81,905; housing 33.9%, transportation 16.5%, food 13.0% of spending. 5% trim is an example.",
        "scenes": scenes, "voices": voices, "captions": [], "preview_fracs": [0.0, 0.5, 0.95]}
json.dump(spec, open("/home/claude/reelkit/spec_nb.json", "w"))
print("total", round(T[0], 1), "s")
