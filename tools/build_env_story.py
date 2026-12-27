import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_env"; os.makedirs(VO, exist_ok=True)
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


# 100 envelope challenge: envelope k holds $k, one per day for 100 days.
TOTAL = sum(range(1, 101))            # 5050
PER_DAY = TOTAL / 100                 # 50.5
PER_MONTH = PER_DAY * 30              # 1515
LAST10 = sum(range(91, 101))          # 955
WEEKLY_MONTH = round(TOTAL / 100 * 52 / 12)   # 100 weeks instead of 100 days -> ~219/mo
assert (TOTAL, PER_DAY, PER_MONTH, LAST10, WEEKLY_MONTH) == (5050, 50.5, 1515.0, 955, 219)

# S1 - hook at home
ls, end = say([("penny", f"Stop. That challenge costs ${LAST10} in 10 days.", "Stop. That challenge costs nine fifty-five in ten days.", {"mood": "worried"}),
               ("bill", "But the envelope challenge saves five grand!", "But the envelope challenge saves five grand!", {"mood": "shock"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0],
     "props": [{"type": "note", "x": 560, "y": 560, "w": 560, "h": 300, "t": -1, "lines": ["100 ENVELOPE", "CHALLENGE"], "size": 60}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] - 0.1, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 840, 1210]], "mood": "worried"}]})

# S2 - day 1 vs day 100
ls, end = say([("bill", "Day one: one dollar. Easy!", "Day one: one dollar. Easy!", {"mood": "smile"}),
               ("penny", "Day 100? A hundred dollars.", "Day one hundred? A hundred dollars.", {"mood": "worried"})], 0.2, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "kaching": [0.3], "hits": [ls[1]["at"] + 0.3],
     "props": [{"type": "calendar", "x": 560, "y": 600, "w": 380, "h": 420, "pages": [["DAY", "1", -1], ["DAY", "100", ls[1]["at"] + 0.2]]}],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 300, 1180]], "mood": "smile", "moods": [[ls[1]["at"] + 0.3, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 850, 1210]], "mood": "worried"}]})

# S3 - the math
ls, end = say([("penny", f"${TOTAL:,} in 100 days is ${PER_DAY:.2f} a day.", "Fifty fifty in a hundred days is fifty dollars fifty a day.", {"no_bubble": True}),
               ("penny", f"That's about ${PER_MONTH:,.0f} a month.", "That's about fifteen fifteen a month.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.6, 2), "lines": ls, "hits": [0.6, ls[1]["at"] + 0.3],
     "title": ["*100 envelopes*", "$1 to $100"], "title_size": 64, "title_y": 230,
     "props": [{"type": "pop", "text": f"${TOTAL:,}", "sub": f"= ${PER_DAY:.2f} a day", "x": 540, "y": 620, "t": 0.6, "size": 150, "color": "accent", "box": False, "sub_size": 52},
               {"type": "pop", "text": f"${PER_MONTH:,.0f}/month", "sub": f"last 10 envelopes: ${LAST10}", "x": 540, "y": 980, "t": ls[1]["at"] + 0.3, "size": 96, "color": "accent4", "box": False, "sub_size": 46}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "worried"}]})

# S4 - the lesson
ls, end = say([("penny", f"Do 100 weeks instead: about ${WEEKLY_MONTH} a month.", "Do a hundred weeks instead: about two nineteen a month.", {"mood": "smile"}),
               ("penny", "Same envelopes. Way less pain.", "Same envelopes. Way less pain.", {"mood": "smile"})], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 640, "h": 340, "t": 0.2, "lines": ["100 WEEKS", f"~${WEEKLY_MONTH}/MONTH", f"STILL ${TOTAL:,}"], "size": 56}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried", "moods": [[ls[1]["at"], "smile"]]}]})

# S5 - the joke
ls, end = say([("bill", "New plan: I pick envelope one every day.", "New plan: I pick envelope one every day.", {"mood": "smile"}),
               ("penny", "That's a hundred bucks, Bill.", "That's a hundred bucks, Bill.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "buzz_sfx": [ls[1]["at"] + 0.2],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] + 0.3, "worried"]]},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 840, 1210]], "mood": "smile"}]})

# S6 - outro, echoes "envelope"
ls, end = say([("penny", "Doing the envelope challenge? Follow us!", "Doing the envelope challenge? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Same $5,050,", "*slower pace.*"], "size": 96,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_env_story_pro.mp4", "tag": "MONEY STORY",
        "source": "100 envelope challenge: envelope 1 holds $1 ... envelope 100 holds $100. Math: $1+$2+...+$100 = $5,050. Monthly figures use 30-day months and 52 weeks/12 months.",
        "scenes": scenes, "voices": voices, "captions": [], "preview_fracs": [0.0, 0.5, 0.95]}
json.dump(spec, open("/home/claude/reelkit/spec_env.json", "w"))
print("total", round(T[0], 1), "s")
