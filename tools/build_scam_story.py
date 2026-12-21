import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_scam"; os.makedirs(VO, exist_ok=True)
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


LOSS_2025_B, LOSS_2024_B = 15.9, 12.5   # FTC Consumer Sentinel: record reported fraud losses 2025 vs 2024 ($B)
UP = round((LOSS_2025_B / LOSS_2024_B - 1) * 100)
assert UP == 27

# S1 - the text (hook)
note = [{"t": -0.5, "title": "Package on hold", "sub": "Tap link to pay $1.99"}]
ls, end = say([("penny", "Don't tap that. This $1.99 text is a scam.", "Don't tap that! This one ninety-nine text is a scam.", {"mood": "shock"}),
               ("bill", "But it's only a buck ninety-nine!", "But it's only a buck ninety-nine!", {"mood": "smile"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0], "vibrate": [0.0], "buzz_sfx": [0.35],
     "props": [{"type": "phone", "x": 560, "y": 560, "w": 500, "h": 420, "t0": -1, "header": "Messages", "style": "due", "notes": note}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 840, 1210]], "mood": "shock"}]})

# S2 - the record
ls, end = say([("penny", f"A record ${LOSS_2025_B} billion reported lost to fraud last year.", "A record fifteen point nine billion, lost to fraud last year.", {"no_bubble": True}),
               ("penny", "And texts were the top way scammers reached them.", "And texts were the top way scammers reached them.", {"no_bubble": True})], 0.3, gap=0.3)
add({"type": "story", "bg": "plain", "duration": round(end + 0.5, 2), "lines": ls, "hits": [0.4],
     "title": ["Reported fraud losses", "in *2025*"], "title_size": 64, "title_y": 230,
     "props": [{"type": "pop", "text": f"${LOSS_2025_B}B", "sub": f"up {UP}% from ${LOSS_2024_B}B in 2024", "x": 540, "y": 640, "t": 0.4, "size": 200, "color": "accent4", "box": False, "sub_size": 46},
               {"type": "pop", "text": "#1 contact method: TEXT", "x": 540, "y": 1050, "t": ls[1]["at"] + 0.6, "size": 64, "color": "accent2", "box": False}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "shock"}]})

# S3 - the top text scam
ls, end = say([("penny", "The most common text scam? Fake delivery problems.", "The most common text scam? Fake delivery problems.", {"no_bubble": True})], 0.3)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.6, 3.4), 2), "lines": ls, "hits": [0.9],
     "title": ["Top text scam in", "FTC reports (2024)"], "title_size": 62, "title_y": 230,
     "props": [{"type": "pop", "text": "FAKE PACKAGE", "x": 540, "y": 640, "t": 0.9, "size": 110, "color": "accent2", "box": False},
               {"type": "pop", "text": "DELIVERY TEXTS", "x": 540, "y": 790, "t": 1.1, "size": 110, "color": "accent2", "box": False}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 880, 1600]], "mood": "worried"}]})

# S4 - the lesson
ls, end = say([("penny", "Don't tap the link. Check tracking in the real app.", "Don't tap the link. Check tracking in the real app."),
               ("penny", "Then forward the text to 7726.", "Then forward the text to seven seven two six.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 540, "y": 560, "w": 660, "h": 380, "t": 0.2, "lines": ["DON'T TAP LINKS", "USE THE REAL APP", "FORWARD TO 7726"], "size": 54}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried"}]})

# S5 - the joke
ls, end = say([("bill", "Wait... I didn't even order anything.", "Wait... I didn't even order anything.", {"mood": "shock"}),
               ("penny", "That's the biggest clue, Bill.", "That's the biggest clue, Bill.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 740, 1160]], "mood": "shock"},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 290, 1190]], "mood": "smile"}]})

# S6 - outro, loops back to the $1.99 text
ls, end = say([("penny", "Got a $1.99 text? Follow us!", "Got a one ninety-nine text? Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Don't tap.", "*Check the real app.*"], "size": 90,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial or legal advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_scam_story_pro.mp4", "tag": "MONEY STORY",
        "source": "FTC Consumer Sentinel: record $15.9B in reported fraud losses in 2025 (vs $12.5B in 2024); text was the top reported contact method in 2025. FTC Data Spotlight: fake package delivery problems were the top text scam (2024). The text shown is a made-up example.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_scam.json", "w"))
print("total", round(T[0], 1), "s")
