import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_hd"; os.makedirs(VO, exist_ok=True)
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


TOOK_ON, AVG_DEBT = 26, 1240    # LendingTree 2026 holiday debt survey
APR = 0.2236                    # Fed G.19, Q3 2026: avg rate on credit card accounts assessed interest

def payoff(b, apr, p):
    r = apr / 12; m = 0; i = 0.0
    while b > 0.005:
        it = b * r; i += it; b = b + it - p; m += 1
    return m, i

M50, I50 = payoff(AVG_DEBT, APR, 50)
M125, I125 = payoff(AVG_DEBT, APR, 125)
I50r, I125r, SAVED = round(I50), round(I125), round(I50 - I125)
assert (M50, I50r, M125, I125r, SAVED) == (34, 440, 12, 144, 296)

# S1 - the statement (hook)
note = [{"t": -0.5, "title": "Card statement", "sub": f"New balance: ${AVG_DEBT:,}"}]
ls, end = say([("penny", f"That ${AVG_DEBT:,} Christmas could cost you ${I50r} more.", "That twelve-forty Christmas could cost you four-forty more.", {"mood": "worried"}),
               ("bill", "More?! Christmas is OVER!", "More?! Christmas is OVER!", {"mood": "shock"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0], "vibrate": [0.0],
     "props": [{"type": "phone", "x": 560, "y": 560, "w": 500, "h": 420, "t0": -1, "header": "Statement", "style": "due", "notes": note}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "worried", "moods": [[ls[1]["at"] - 0.1, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 840, 1210]], "mood": "worried"}]})

# S2 - the stat
ls, end = say([("penny", f"About 1 in 4 Americans took on holiday debt this year.", "About one in four Americans took on holiday debt this year.", {"no_bubble": True}),
               ("penny", f"The average? ${AVG_DEBT:,}.", "The average? Twelve hundred forty dollars.", {"no_bubble": True})], 0.4)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.5, 4.0), 2), "lines": ls, "hits": [1.9],
     "title": ["Took on *holiday debt*", "this season"], "title_size": 64, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": TOOK_ON, "t": 0.1, "fill_time": 1.3},
               {"type": "pop", "text": f"{TOOK_ON}%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent4", "box": False,
                "sub": f"average: ${AVG_DEBT:,}", "sub_size": 46}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "worried"}]})

# S3 - the math
ls, end = say([("penny", f"Pay $50 a month? {M50} months, ${I50r} in interest.", "Pay fifty a month? Thirty-four months, four-forty in interest.", {"no_bubble": True}),
               ("penny", f"Pay $125? {M125} months, about ${I125r}.", "Pay one twenty-five? Twelve months, about one forty-four.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.6, 2), "lines": ls, "hits": [ls[1]["at"] + 0.4],
     "title": [f"${AVG_DEBT:,} at {APR*100:.2f}% APR", "*(example)*"], "title_size": 62, "title_y": 230,
     "props": [{"type": "pop", "text": f"$50/mo: {M50} months", "sub": f"${I50r} interest", "x": 540, "y": 600, "t": 0.6, "size": 84, "color": "accent4", "box": False, "sub_size": 48},
               {"type": "pop", "text": f"$125/mo: {M125} months", "sub": f"${I125r} interest", "x": 540, "y": 920, "t": ls[1]["at"] + 0.4, "size": 84, "color": "accent", "box": False, "sub_size": 48}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "smile"}]})

# S4 - the lesson
ls, end = say([("penny", f"Paying more each month saves about ${SAVED}.", "Paying more each month saves about two ninety-six."),
               ("penny", "Pick a payoff date, then set the autopay.", "Pick a payoff date, then set the autopay.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 660, "h": 380, "t": 0.2, "lines": ["PAY MORE THAN MIN", "PICK A PAYOFF DATE", "SET AUTOPAY"], "size": 52}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried"}]})

# S5 - the joke
ls, end = say([("bill", "Can I return Christmas?", "Can I return Christmas?", {"mood": "worried"}),
               ("penny", "Not without the gift receipt, Bill.", "Not without the gift receipt, Bill.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "sweater", "x": 690, "y": 1180, "t": -2, "scale": 0.8}],
     "actors": [{"id": "bill", "kind": "bill", "r": 95, "keys": [[0, 690, 970]], "mood": "worried", "gesture": False},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 260, 1190]], "mood": "smile"}]})

# S6 - outro, loops back to "Christmas"
ls, end = say([("penny", "Still paying for Christmas? Follow us!", "Still paying for Christmas? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Pay more,", "*pay less.*"], "size": 100,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_hd_story_pro.mp4", "tag": "MONEY STORY",
        "source": "LendingTree 2026 holiday debt survey: 26% took on holiday debt, average $1,240. Fed G.19 Q3 2026: 22.36% average rate on cards assessed interest. Payoff math is an example: fixed payments, no new charges.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_hd.json", "w"))
print("total", round(T[0], 1), "s")
