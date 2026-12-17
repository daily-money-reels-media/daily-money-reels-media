import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_trip"; os.makedirs(VO, exist_ok=True)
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


MILES, MPG = 600, 25                 # hypothetical round trip and car
GAS_NOW, GAS_LY = 3.4631, 2.94       # AAA national average regular, Dec 10 2026 and one year earlier
CAR_M, ALL_M = 108.4, 121.46         # AAA year-end forecast, Dec 23 - Jan 3 (millions)
GAL = MILES / MPG
COST, COST_LY = round(GAL * GAS_NOW), round(GAL * GAS_LY)
EXTRA = round(GAL * GAS_NOW - GAL * GAS_LY, 2)
PCT_CAR = round(CAR_M / ALL_M * 100)
assert (GAL, COST, COST_LY, EXTRA, PCT_CAR) == (24, 83, 71, 12.55, 89)

# S1 - packing the car (hook)
ls, end = say([("penny", f"Stop. Your drive to Grandma's costs ${COST} now.", "Stop. Your drive to Grandma's costs eighty-three now.", {"mood": "worried"}),
               ("bill", "In GAS?!", "In GAS?!", {"mood": "shock"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0],
     "props_back": [{"type": "bags", "x": 560, "y": 1335, "times": [-1, -1, -1], "dx": 90}],
     "props": [{"type": "pop", "text": f"${COST} in gas", "sub": f"{MILES}-mile round trip, {MPG} mpg", "sub_dark": True, "x": 540, "y": 250, "t": 0.0, "size": 100, "color": "accent2"}],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 300, 1160]], "mood": "smile", "moods": [[ls[1]["at"] - 0.1, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 860, 1450]], "mood": "worried"}]})

# S2 - the stat: almost everyone drives
ls, end = say([("penny", f"You're one of {CAR_M} million people driving this holiday.", "You're one of a hundred eight million people driving this holiday.", {"no_bubble": True}),
               ("penny", "That's nearly 9 in 10 travelers.", "That's nearly nine in ten travelers!", {"no_bubble": True})], 0.4)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.5, 4.0), 2), "lines": ls, "hits": [1.9],
     "title": ["Holiday travelers", "going *by car*"], "title_size": 64, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": PCT_CAR, "t": 0.1, "fill_time": 1.6},
               {"type": "pop", "text": f"{PCT_CAR}%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent2", "box": False,
                "sub": f"{CAR_M} million drivers, Dec 23 - Jan 3", "sub_size": 42}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "smile"}]})

# S3 - the gas math
ls, end = say([("penny", f"{MILES} miles at {MPG} mpg is {GAL:.0f} gallons.", "Six hundred miles at twenty-five m p g is twenty-four gallons.", {"no_bubble": True}),
               ("penny", f"At ${GAS_NOW:.2f}, that's ${COST}.", "At three forty-six a gallon, that's eighty-three dollars.", {"no_bubble": True}),
               ("penny", f"Last year? About ${COST_LY}.", "Last year? About seventy-one.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.5, 2), "lines": ls, "hits": [ls[2]["at"] + 0.3],
     "title": ["Gas for one", "holiday road trip"], "title_size": 62, "title_y": 230,
     "props": [{"type": "pop", "text": f"{GAL:.0f} gallons", "x": 540, "y": 560, "t": ls[0]["at"] + 1.4, "size": 100, "color": "accent3", "box": False},
               {"type": "pop", "text": f"${COST} now", "x": 540, "y": 820, "t": ls[1]["at"] + 1.0, "size": 130, "color": "accent4", "box": False},
               {"type": "pop", "text": f"${COST_LY} last year", "sub": f"+${EXTRA:.2f} this trip", "x": 540, "y": 1080, "t": ls[2]["at"] + 0.4, "size": 90, "color": "muted", "box": False, "sub_size": 52}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "shock"}]})

# S4 - the lesson
ls, end = say([("penny", "Budget the gas before you go.", "Budget the gas before you go."),
               ("penny", "Compare prices, or split the ride.", "Compare prices, or split the ride.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 380, "t": 0.2, "lines": ["BUDGET THE GAS", "COMPARE PRICES", "SPLIT THE RIDE"], "size": 54}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried"}]})

# S5 - the joke
ls, end = say([("bill", "Think Grandma will chip in for gas?", "Think Grandma will chip in for gas?", {"mood": "smile"}),
               ("penny", "She already knitted you a sweater.", "She already knitted you a sweater.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "sweater", "x": 690, "y": 1180, "t": -2, "scale": 0.8}],
     "actors": [{"id": "bill", "kind": "bill", "r": 95, "keys": [[0, 690, 970]], "mood": "smile", "gesture": False},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 260, 1190]], "mood": "smile"}]})

# S6 - outro, loops back to "Grandma's"
ls, end = say([("penny", "Driving to Grandma's? Follow us!", "Driving to Grandma's? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Budget the", "*gas first.*"], "size": 96,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_trip_story_pro.mp4", "tag": "MONEY STORY",
        "source": "AAA year-end forecast (Dec 2026): 121.46M travelers, 108.4M by car, Dec 23-Jan 3. AAA national average regular gas $3.46 (Dec 10, 2026) vs $2.94 a year earlier. Trip is hypothetical: 600 miles, 25 mpg.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_trip.json", "w"))
print("total", round(T[0], 1), "s")
