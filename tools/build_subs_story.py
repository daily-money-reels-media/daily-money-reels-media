import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_sub"; os.makedirs(VO, exist_ok=True)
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


PRICE, NSUB, YEARS = 15, 6, 10          # hypothetical: 6 subscriptions at $15/month
MONTHLY = PRICE * NSUB; YEARLY = MONTHLY * 12; TEN = YEARLY * YEARS
assert (MONTHLY, YEARLY, TEN) == (90, 1080, 10800)
money = lambda v: f"${v:,}"

# S1 - the renewals (hook)
names = ["Streaming #1", "Music", "Cloud storage", "Fitness app", "Streaming #2", "Streaming #3"]
notes = [{"t": -0.6 + i * 0.12 if i < 3 else 0.15 + (i - 3) * 0.25, "title": nm, "sub": f"Renewed \u00b7 ${PRICE}/mo"} for i, nm in enumerate(names)]
ls, end = say([("penny", f"{money(TEN)} on subscriptions you forgot about.", "Ten thousand eight hundred dollars, on subscriptions you forgot about.", {"mood": "worried"}),
               ("bill", f"Huh? They're only ${PRICE} each!", f"Huh? They're only fifteen bucks each!", {"mood": "smug"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0], "kaching": [0.15, 0.4, 0.65],
     "props": [{"type": "phone", "x": 540, "y": 600, "w": 520, "h": 1000, "t0": -1, "header": "Subscriptions", "notes": notes}],
     "actors": [{"id": "bill", "kind": "bill", "r": 100, "keys": [[0, 230, 1450]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 95, "keys": [[0, 860, 1470]], "mood": "worried"}]})

# S2 - the math
ls, end = say([("penny", f"Six at ${PRICE} a month is ${MONTHLY}.", "Six at fifteen a month is ninety dollars.", {"no_bubble": True}),
               ("penny", f"That's {money(YEARLY)} a year.", "That's one thousand eighty a year.", {"no_bubble": True}),
               ("penny", f"And {money(TEN)} in ten years.", "And ten thousand eight hundred in ten years!", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.5, 2), "lines": ls, "hits": [ls[2]["at"] + 0.3],
     "title": ["Subscription *creep*", f"{NSUB} subs x ${PRICE}/month"], "title_size": 62, "title_y": 230,
     "props": [{"type": "pop", "text": f"${MONTHLY}/mo", "x": 540, "y": 560, "t": ls[0]["at"] + 0.8, "size": 110, "color": "accent3", "box": False},
               {"type": "pop", "text": f"{money(YEARLY)}/yr", "x": 540, "y": 820, "t": ls[1]["at"] + 0.3, "size": 120, "color": "accent2", "box": False},
               {"type": "pop", "text": money(TEN), "sub": "in 10 years", "x": 540, "y": 1110, "t": ls[2]["at"] + 0.3, "size": 170, "color": "accent4", "box": False}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "shock"}]})

# S3 - the lesson
ls, end = say([("penny", "Check your statement.", "Check your bank statement."),
               ("penny", "Cancel the ones you forgot.", "Cancel the ones you forgot about."),
               ("bill", "Even the free trials?", "Even the free trials?", {"mood": "worried"}),
               ("penny", "Especially those. Trials turn into charges.", "Especially those. Trials turn into charges.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 660, "h": 380, "t": 0.2, "lines": ["LIST THEM", "CANCEL THE EXTRAS", "SET TRIAL REMINDERS"], "size": 52}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried"}]})

# S4 - the joke
ls, end = say([("bill", "Why do I pay for THREE streaming apps?", "Why do I pay for THREE streaming apps?", {"mood": "shock"}),
               ("penny", "Because cancelling felt like work.", "Because cancelling felt like work.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "vibrate": [0.1],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 740, 1160]], "mood": "shock"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 290, 1190]], "mood": "smile"}]})

# S5 - outro, loops back to "forgot"
ls, end = say([("penny", "Forgot one? Follow us!", "Forgot one? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Cancel what", "*you forgot.*"], "size": 96,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_subs_story_pro.mp4", "tag": "MONEY STORY",
        "source": "Hypothetical: 6 subscriptions at $15/month, no price increases, not invested. $90/month = $1,080/year = $10,800 over 10 years. Bill is a made-up example.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_sub.json", "w"))
print("total", round(T[0], 1), "s")
