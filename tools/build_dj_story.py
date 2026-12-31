import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_dj"; os.makedirs(VO, exist_ok=True)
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


ALC = 630                      # BLS Consumer Expenditures 2025: avg household spending on alcoholic beverages
MONTH = ALC / 12               # 52.5
assert MONTH == 52.5

# S1 - hook
ls, end = say([("penny", "Stop. Dry January is secretly a money challenge.", "Stop. Dry January is secretly a money challenge.", {"mood": "smile"}),
               ("bill", "Wait. I'm saving money?", "Wait. I'm saving money?", {"mood": "shock"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0],
     "props": [{"type": "note", "x": 560, "y": 560, "w": 560, "h": 300, "t": -1, "lines": ["DRY", "JANUARY"], "size": 72}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] - 0.1, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 840, 1210]], "mood": "smile"}]})

# S2 - the stat
ls, end = say([("penny", f"The average household spent ${ALC} on alcohol in 2025.", "The average household spent six thirty on alcohol in twenty twenty-five.", {"no_bubble": True}),
               ("penny", f"That's about ${MONTH:.2f} a month.", "That's about fifty-two fifty a month.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.6, 2), "lines": ls, "hits": [0.6, ls[1]["at"] + 0.3],
     "title": ["Avg household", "*alcohol spending*"], "title_size": 64, "title_y": 230,
     "props": [{"type": "pop", "text": f"${ALC}/year", "sub": "BLS, 2025", "x": 540, "y": 620, "t": 0.6, "size": 140, "color": "accent2", "box": False, "sub_size": 44},
               {"type": "pop", "text": f"${MONTH:.2f}/month", "x": 540, "y": 960, "t": ls[1]["at"] + 0.3, "size": 110, "color": "accent", "box": False}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "smile"}]})

# S3 - the lesson
ls, end = say([("penny", "On February 1st, move that money to savings.", "On February first, move that money to savings."),
               ("bill", "So I'm paying myself!", "So I'm paying myself!", {"mood": "smile"})], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "kaching": [ls[1]["at"] + 0.2],
     "props": [{"type": "calendar", "x": 560, "y": 600, "w": 380, "h": 420, "pages": [["JAN", "31", -1], ["FEB", "1", 0.8]]}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "smile"}]})

# S4 - keep going
ls, end = say([("penny", "Keep it up all year? Up to about $630.", "Keep it up all year? Up to about six thirty."),
               ("penny", "Even half saves you $315.", "Even half saves you three fifteen.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 600, "h": 300, "t": 0.2, "lines": [f"ALL YEAR: ${ALC}", f"HALF: ${ALC//2}"], "size": 60}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "smile"}]})

# S5 - the joke
ls, end = say([("bill", "Let's celebrate with a $15 mocktail!", "Let's celebrate with a fifteen dollar mocktail!", {"mood": "smile"}),
               ("penny", "That's not how saving works, Bill.", "That's not how saving works, Bill.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "buzz_sfx": [ls[1]["at"] + 0.2],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] + 0.4, "worried"]]},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 840, 1210]], "mood": "smile"}]})

# S6 - outro, echoes "Dry January"
ls, end = say([("penny", "Doing Dry January? Follow us!", "Doing Dry January? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Skip the drinks,", "*keep the cash.*"], "size": 96,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_dj_story_pro.mp4", "tag": "MONEY STORY",
        "source": "BLS Consumer Expenditures 2025: average household spent $630 on alcoholic beverages (all households, including non-drinkers). Monthly = $630 / 12.",
        "scenes": scenes, "voices": voices, "captions": [], "preview_fracs": [0.0, 0.5, 0.95]}
json.dump(spec, open("/home/claude/reelkit/spec_dj.json", "w"))
print("total", round(T[0], 1), "s")
