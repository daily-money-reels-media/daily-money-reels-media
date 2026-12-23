import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_res"; os.makedirs(VO, exist_ok=True)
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


CONSIDERING, BETTER_OFF = 63, 68   # Fidelity 18th annual Financial Resolutions Study (Nov 30, 2026)
PER_PAYDAY, PAYDAYS = 50, 26       # hypothetical: $50 every biweekly payday
YEAR_TOTAL = PER_PAYDAY * PAYDAYS
assert YEAR_TOTAL == 1300

# S1 - the vague resolution (hook)
ls, end = say([("penny", f"\"Save more\" isn't a plan. ${PER_PAYDAY} a payday is.", "Save more isn't a plan. Fifty a payday is.", {"mood": "smile"}),
               ("bill", "But save more sounds so nice!", "But save more sounds so nice!", {"mood": "worried"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0],
     "props": [{"type": "calendar", "x": 800, "y": 470, "w": 280, "h": 320, "pages": [["JAN", "1", 0]]},
               {"type": "note", "x": 330, "y": 470, "w": 460, "h": 260, "t": -1, "lines": ["2027 GOAL:", "SAVE MORE?"], "size": 56}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] - 0.1, "worried"]]},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 830, 1210]], "mood": "smile"}]})

# S2 - the stat
ls, end = say([("penny", f"{CONSIDERING}% are considering a money resolution.", "Sixty-three percent are considering a money resolution.", {"no_bubble": True})], 0.4)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.6, 4.0), 2), "lines": ls, "hits": [1.9],
     "title": ["Considering a money", "resolution for *2027*"], "title_size": 64, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": CONSIDERING, "t": 0.1, "fill_time": 1.4},
               {"type": "pop", "text": f"{CONSIDERING}%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent", "box": False,
                "sub": f"{BETTER_OFF}% expect to be better off in 2027", "sub_size": 42}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "smile"}]})

# S3 - make it specific
ls, end = say([("penny", f"Make it specific. ${PER_PAYDAY} every payday.", "Make it specific. Fifty dollars every payday.", {"no_bubble": True}),
               ("penny", f"Paid every two weeks? That's ${YEAR_TOTAL:,} by next December.", "Paid every two weeks? That's thirteen hundred by next December.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.6, 2), "lines": ls, "hits": [ls[1]["at"] + 1.2],
     "title": ["A resolution", "*with a number*"], "title_size": 64, "title_y": 230,
     "props": [{"type": "pop", "text": f"${PER_PAYDAY} x {PAYDAYS} paydays", "x": 540, "y": 640, "t": 0.6, "size": 88, "color": "accent3", "box": False},
               {"type": "pop", "text": f"${YEAR_TOTAL:,}", "sub": "example, before any interest", "x": 540, "y": 980, "t": ls[1]["at"] + 1.2, "size": 200, "color": "accent", "box": False, "sub_size": 40}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "smile"}]})

# S4 - the lesson
ls, end = say([("penny", "Set it to move automatically on payday.", "Set it to move automatically on payday."),
               ("penny", "Then you don't need willpower.", "Then you don't need willpower.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 380, "t": 0.2, "lines": ["PICK A NUMBER", "AUTOMATE IT", "CHECK IN MONTHLY"], "size": 54}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "smile"}]})

# S5 - the joke
ls, end = say([("bill", "New resolution: be rich by Tuesday.", "New resolution: be rich by Tuesday.", {"mood": "smug"}),
               ("penny", "Bill. Fifty bucks. Every payday.", "Bill. Fifty bucks. Every payday.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 740, 1160]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 290, 1190]], "mood": "smile"}]})

# S6 - outro, loops back to "resolution"
ls, end = say([("penny", "$50 a payday. Follow us!", "Fifty a payday. Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Give your resolution", "*a number.*"], "size": 84,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_res_story_pro.mp4", "tag": "MONEY STORY",
        "source": "Fidelity 18th annual Financial Resolutions Study (Nov 30, 2026): 63% considering a financial resolution; 68% expect to be better off in 2027. $1,300 is a hypothetical: $50 x 26 biweekly paydays.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_res.json", "w"))
print("total", round(T[0], 1), "s")
