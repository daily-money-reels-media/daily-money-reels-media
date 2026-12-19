import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_ss"; os.makedirs(VO, exist_ok=True)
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


SHOPPERS, LAST_YR = 173.8, 158.9   # NRF/Prosper: Super Saturday (Dec 19, 2026) shoppers expected, millions; last year's expectation
DONE_PCT = 51                      # NRF: share of holiday shopping completed, on average, as of early December
GROWTH = round((SHOPPERS / LAST_YR - 1) * 100, 1)
ROUNDED = round(SHOPPERS)
assert (GROWTH, ROUNDED) == (9.4, 174)

# S1 - the store (hook)
ls, end = say([("penny", f"Stop. You're shopping with {ROUNDED} million people.", "Stop! You're shopping with one seventy-four million people.", {"mood": "worried"}),
               ("bill", "It's Super Saturday, baby!", "It's Super Saturday, baby!", {"mood": "smug"})], 0.1, gap=0.3)
add({"type": "story", "bg": "store", "register_text": "SUPER SAT", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0],
     "kaching": [ls[1]["at"] + 0.1, ls[1]["at"] + 0.35, ls[1]["at"] + 0.6],
     "props_back": [{"type": "bags", "x": 140, "y": 1335, "times": [-1, -1, ls[1]["at"] + 0.1, ls[1]["at"] + 0.35, ls[1]["at"] + 0.6], "dx": 70}],
     "props": [{"type": "pop", "text": "SUPER SATURDAY", "sub": "Dec 19", "sub_dark": True, "x": 540, "y": 250, "t": -1, "size": 84, "color": "accent2"}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 420, 1130]], "mood": "smile", "moods": [[ls[1]["at"] - 0.1, "smug"]]},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 850, 1500]], "mood": "worried"}]})

# S2 - the record
ls, end = say([("penny", f"A record {ROUNDED} million shoppers today.", "A record hundred seventy-four million shoppers today.", {"no_bubble": True}),
               ("penny", f"Up {GROWTH}% from last year.", "Up nine point four percent from last year.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.5, 2), "lines": ls, "hits": [0.4],
     "title": ["Expected to shop on", "*Super Saturday*"], "title_size": 64, "title_y": 230,
     "props": [{"type": "pop", "text": f"{SHOPPERS}M", "x": 540, "y": 700, "t": 0.4, "size": 190, "color": "accent2", "box": False},
               {"type": "pop", "text": f"+{GROWTH}% vs. last year", "x": 540, "y": 960, "t": ls[1]["at"] + 0.2, "size": 70, "color": "accent", "box": False}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "shock"}]})

# S3 - halfway done
ls, end = say([("penny", "In early December, the average shopper was only about halfway done.", "In early December, the average shopper was only about halfway done.", {"no_bubble": True})], 0.4)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.6, 4.0), 2), "lines": ls, "hits": [1.9],
     "title": ["Holiday shopping done", "by *early December*"], "title_size": 62, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": DONE_PCT, "t": 0.1, "fill_time": 1.4},
               {"type": "pop", "text": f"{DONE_PCT}%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent3", "box": False}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "smile"}]})

# S4 - the twist + lesson
notes = [{"t": 0.2, "title": "Card: -$48", "sub": "Gift for Mom"}, {"t": 0.45, "title": "Card: -$62", "sub": "Gift for Dad"},
         {"t": 0.7, "title": "Card: -$90", "sub": "Headphones (for me)"}, {"t": 0.95, "title": "Card: -$35", "sub": "Socks (also for me)"}]
ls, end = say([("bill", "Wait. Half of these are for ME?", "Wait. Half of these are for ME?", {"mood": "shock"}),
               ("penny", "Shop the list. Set a cap before you go.", "Shop the list. Set a cap before you go.")], 1.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "vibrate": [n["t"] for n in notes],
     "props": [{"type": "phone", "x": 540, "y": 640, "w": 520, "h": 760, "t0": -1, "header": "Today's charges", "style": "due", "notes": notes}],
     "actors": [{"id": "bill", "kind": "bill", "r": 100, "keys": [[0, 220, 1440]], "mood": "worried", "moods": [[ls[0]["at"] - 0.1, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 95, "keys": [[0, 870, 1460]], "mood": "smile"}]})

# S5 - the joke
ls, end = say([("bill", "One for them, one for me...", "One for them, one for me...", {"mood": "smile"}),
               ("penny", "Bill. That's the whole problem.", "Bill. That's the whole problem.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "store", "register_text": "SUPER SAT", "duration": round(end + 0.4, 2), "lines": ls,
     "props_back": [{"type": "bags", "x": 140, "y": 1335, "times": [-1, -1, -1, -1, -1, -1], "dx": 70}],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 430, 1120]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 850, 1500]], "mood": "smile"}]})

# S6 - outro, loops back to "shopping today"
ls, end = say([("penny", "Shopping today? Follow us!", "Shopping today? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Shop the list,", "*not the mood.*"], "size": 92,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_ss_story_pro.mp4", "tag": "MONEY STORY",
        "source": "NRF/Prosper Insights Super Saturday survey (Dec 14, 2026): record 173.8M shoppers expected Dec 19, vs 158.9M expected last year; shoppers had completed 51% of holiday shopping on average as of early December. Bill's charges are a made-up example.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_ss.json", "w"))
print("total", round(T[0], 1), "s")
