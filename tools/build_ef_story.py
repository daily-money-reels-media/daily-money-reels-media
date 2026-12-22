import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_ef"; os.makedirs(VO, exist_ok=True)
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


HAVE_FUNDS, FROM_SAVINGS, INTO_DEBT = 47, 30, 33   # Bankrate Emergency Savings Report (Jan 2026), $1,000 emergency
WEEKLY, WEEKS = 20, 52                             # hypothetical savings habit
YEAR_TOTAL = WEEKLY * WEEKS
CANT = 100 - HAVE_FUNDS
assert (YEAR_TOTAL, CANT) == (1040, 53)

# S1 - the surprise bill (hook)
note = [{"t": -0.5, "title": "Car repair estimate", "sub": "Total due: $1,000"}]
ls, end = say([("penny", "Could you cover $1,000 right now? Most can't.", "Could you cover a thousand bucks right now? Most can't.", {"mood": "worried"}),
               ("bill", "A thousand?! It's Christmas week!", "A thousand?! It's Christmas week!", {"mood": "shock"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0], "vibrate": [0.0],
     "props": [{"type": "phone", "x": 560, "y": 560, "w": 500, "h": 420, "t0": -1, "header": "Mechanic", "style": "due", "notes": note}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "shock"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 840, 1210]], "mood": "worried"}]})

# S2 - the stat
ls, end = say([("penny", f"Only {FROM_SAVINGS}% would pay it from savings.", "Only thirty percent would pay it from savings.", {"no_bubble": True}),
               ("penny", "A third would go into debt.", "A third would go into debt.", {"no_bubble": True})], 0.4)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.5, 4.0), 2), "lines": ls, "hits": [1.9],
     "title": ["Would pay a $1,000 emergency", "*from savings*"], "title_size": 58, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": FROM_SAVINGS, "t": 0.1, "fill_time": 1.3},
               {"type": "pop", "text": f"{FROM_SAVINGS}%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent", "box": False,
                "sub": f"{INTO_DEBT}% would go into debt", "sub_size": 46}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "worried"}]})

# S3 - the plan
ls, end = say([("penny", f"Start small. ${WEEKLY} a week.", "Start small. Twenty bucks a week.", {"no_bubble": True}),
               ("penny", f"That's ${YEAR_TOTAL:,} in a year.", "That's one thousand forty dollars in a year.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.6, 2), "lines": ls, "hits": [ls[1]["at"] + 0.4],
     "title": ["Build the", "*emergency fund*"], "title_size": 64, "title_y": 230,
     "props": [{"type": "pop", "text": f"${WEEKLY}/week x {WEEKS}", "x": 540, "y": 640, "t": 0.5, "size": 90, "color": "accent3", "box": False},
               {"type": "pop", "text": f"${YEAR_TOTAL:,}", "sub": "example, before any interest", "x": 540, "y": 980, "t": ls[1]["at"] + 0.4, "size": 200, "color": "accent", "box": False, "sub_size": 40}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "smile"}]})

# S4 - the lesson
ls, end = say([("penny", "Automate it, into its own account.", "Automate it, into its own account."),
               ("penny", "And only touch it for real emergencies.", "And only touch it for real emergencies.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 380, "t": 0.2, "lines": ["AUTOMATE IT", "SEPARATE ACCOUNT", "EMERGENCIES ONLY"], "size": 52}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried"}]})

# S5 - the joke
ls, end = say([("bill", "My emergency fund is a jar of pennies.", "My emergency fund is a jar of pennies.", {"mood": "smile"}),
               ("penny", "...Hey!", "Hey!", {"mood": "shock"})], 0.25, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.6, 2), "lines": ls,
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 740, 1160]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 290, 1190]], "mood": "smile"}]})

# S6 - outro, loops back to "$1,000"
ls, end = say([("penny", "Could you cover $1,000? Follow us!", "Could you cover a thousand? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Start with", "*$20 a week.*"], "size": 96,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_ef_story_pro.mp4", "tag": "MONEY STORY",
        "source": "Bankrate Emergency Savings Report (Jan 2026): 47% have enough to cover a $1,000 emergency; 30% would pay from savings; 33% would go into debt. $1,040 is a hypothetical: $20/week x 52 weeks. The repair bill is a made-up example.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_ef.json", "w"))
print("total", round(T[0], 1), "s")
