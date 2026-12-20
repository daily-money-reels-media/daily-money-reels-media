import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_nsj"; os.makedirs(VO, exist_ok=True)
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


TRIED, THIS_YR = 26, 12      # NerdWallet/Harris Poll (Jan 2026): tried No Spend January ever; took part in Jan 2026
PER_DAY, DAYS = 15, 31       # hypothetical: $15/day of extras paused for January
SAVED = PER_DAY * DAYS
assert SAVED == 465

# S1 - the plan (hook)
ls, end = say([("penny", "Stop. Your rent doesn't care about No Spend January.", "Stop. Your rent doesn't care about No Spend January.", {"mood": "smile"}),
               ("bill", "But I'm spending ZERO dollars!", "But I'm spending ZERO dollars!", {"mood": "smile"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0],
     "props": [{"type": "calendar", "x": 790, "y": 470, "w": 300, "h": 340, "pages": [["JAN", "1", 0]]},
               {"type": "pop", "text": "$0 IN JANUARY", "x": 330, "y": 260, "t": -1, "size": 72, "color": "accent"}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 330, 1160]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 830, 1200]], "mood": "smile"}]})

# S2 - the stat
ls, end = say([("penny", f"About 1 in 4 Americans have tried No Spend January.", "About one in four Americans have tried No Spend January.", {"no_bubble": True}),
               ("penny", f"This year, {THIS_YR}% took part.", "This year, twelve percent took part.", {"no_bubble": True})], 0.4)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.5, 4.0), 2), "lines": ls, "hits": [1.9],
     "title": ["Have tried", "*No Spend January*"], "title_size": 64, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": TRIED, "t": 0.1, "fill_time": 1.3},
               {"type": "pop", "text": f"{TRIED}%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent", "box": False,
                "sub": f"{THIS_YR}% did it in January 2026", "sub_size": 44}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "smile"}]})

# S3 - extras vs bills
notes = [{"t": 0.2, "title": "Rent", "sub": "Still due \u2713"}, {"t": 0.45, "title": "Electric bill", "sub": "Still due \u2713"},
         {"t": 0.8, "title": "Coffee run", "sub": "Paused"}, {"t": 1.05, "title": "Takeout", "sub": "Paused"}]
ls, end = say([("penny", "It pauses the extras. Not the bills.", "It pauses the extras. Not the bills.")], 1.4)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "kaching": [0.8, 1.05],
     "props": [{"type": "phone", "x": 540, "y": 640, "w": 520, "h": 760, "t0": -1, "header": "January", "notes": notes}],
     "actors": [{"id": "bill", "kind": "bill", "r": 100, "keys": [[0, 220, 1440]], "mood": "worried"},
                {"id": "penny", "kind": "penny", "r": 95, "keys": [[0, 870, 1460]], "mood": "smile"}]})

# S4 - the math
ls, end = say([("penny", f"Skip ${PER_DAY} a day of extras.", "Skip fifteen dollars a day of extras.", {"no_bubble": True}),
               ("penny", f"That's ${SAVED} by February.", "That's four hundred sixty-five dollars by February.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.6, 2), "lines": ls, "hits": [ls[1]["at"] + 0.4],
     "title": ["One month of", "*paused extras*"], "title_size": 62, "title_y": 230,
     "props": [{"type": "pop", "text": f"${PER_DAY}/day x {DAYS} days", "x": 540, "y": 640, "t": 0.5, "size": 84, "color": "accent3", "box": False},
               {"type": "pop", "text": f"${SAVED}", "sub": "example, not a promise", "x": 540, "y": 980, "t": ls[1]["at"] + 0.4, "size": 200, "color": "accent", "box": False, "sub_size": 40}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "smug"}]})

# S5 - the lesson + joke
ls, end = say([("penny", "Give that money a job before January starts.", "Give that money a job before January starts."),
               ("bill", "Do free trials count as no spend?", "Do free trials count as no spend?", {"mood": "smug"}),
               ("penny", "Not when they renew, Bill.", "Not when they renew, Bill.", {"mood": "smile"})], 0.3, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 380, "t": 0.2, "lines": ["PAY THE BILLS", "PAUSE THE EXTRAS", "PICK A GOAL"], "size": 54}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "smile"}]})

# S6 - outro, loops back to "No Spend January"
ls, end = say([("penny", "No Spend January? Follow us!", "No Spend January? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Pause the extras,", "*not the bills.*"], "size": 86,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_nsj_story_pro.mp4", "tag": "MONEY STORY",
        "source": "NerdWallet/Harris Poll survey (Jan 2026): 26% of US adults have tried No Spend January; 12% took part in 2026. $465 is a hypothetical: $15/day of extras x 31 days.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_nsj.json", "w"))
print("total", round(T[0], 1), "s")
