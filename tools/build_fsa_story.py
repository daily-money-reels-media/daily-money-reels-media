import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_fsa"; os.makedirs(VO, exist_ok=True)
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


AVG_LOSS = 404      # EBRI: average forfeiture among FSA holders who forfeited, 2024
PCT_LOST = 40       # EBRI: about 40% of FSA holders forfeited money in 2024
CARRY_2026 = 680    # IRS Rev. Proc. 2025-32: max health FSA carryover for 2026 plan years
from datetime import date
DAYS_LEFT = (date(2026, 12, 31) - date(2026, 12, 15)).days
assert DAYS_LEFT == 16

# S1 - the notification (hook)
note = [{"t": -0.5, "title": "FSA balance: $404", "sub": "Use it by Dec 31"}]
ls, end = say([("bill", "Use it or lose $404 by New Year's?!", "Use it or lose four-oh-four bucks by New Year's?!", {"mood": "shock"}),
               ("penny", "That's your FSA, Bill.", "That's your F.S.A., Bill.", {"mood": "worried"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0], "vibrate": [0.0, 0.5],
     "props": [{"type": "phone", "x": 690, "y": 560, "w": 440, "h": 420, "t0": -1, "header": "Benefits", "style": "due", "notes": note}],
     "actors": [{"id": "bill", "kind": "bill", "r": 130, "keys": [[0, 330, 1180]], "mood": "shock"},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[ls[1]["at"] - 0.6, 1250, 1220], [ls[1]["at"] - 0.05, 820, 1220]], "mood": "worried"}]})

# S2 - the stat
ls, end = say([("penny", f"About {PCT_LOST}% of FSA users lost money in 2024.", "About forty percent of F.S.A. users lost money in 2024.", {"no_bubble": True}),
               ("penny", f"The average loss? ${AVG_LOSS}.", "The average loss? Four hundred four dollars.", {"no_bubble": True})], 0.4)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.5, 4.0), 2), "lines": ls, "hits": [1.9],
     "title": ["FSA users who *lost*", "money in 2024"], "title_size": 64, "title_y": 230,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": PCT_LOST, "t": 0.1, "fill_time": 1.4},
               {"type": "pop", "text": f"{PCT_LOST}%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent4", "box": False,
                "sub": f"average loss: ${AVG_LOSS}", "sub_size": 46}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "shock"}]})

# S3 - shopping spree
ls, end = say([("penny", "Spend it on eligible stuff: prescriptions, glasses, first aid.", "Spend it on eligible stuff. Prescriptions, glasses, first aid."),
               ("bill", "Shopping? Say less!", "Shopping? Say less!", {"mood": "smile"})], 0.3, gap=0.3)
add({"type": "story", "bg": "store", "register_text": "FSA OK", "duration": round(end + 0.4, 2), "lines": ls,
     "kaching": [ls[1]["at"] + 0.2, ls[1]["at"] + 0.45, ls[1]["at"] + 0.7],
     "props_back": [{"type": "bags", "x": 170, "y": 1335, "times": [ls[1]["at"] + 0.2, ls[1]["at"] + 0.45, ls[1]["at"] + 0.7], "dx": 80}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 420, 1130]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 840, 1500]], "mood": "smile"}]})

# S4 - the deadline
ls, end = say([("penny", f"Check your plan. Some let up to ${CARRY_2026} carry over.", "Check your plan. Some let up to six hundred eighty dollars carry over.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "calendar", "x": 760, "y": 520, "w": 330, "h": 380, "pages": [["DEC", "15", 0], ["DEC", "31", 0.7]]}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 320, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 110, "keys": [[0, 790, 1170]], "mood": "worried"}]})

# S5 - the joke
ls, end = say([("bill", "I now own 300 bandages.", "I now own three hundred bandages.", {"mood": "smile"}),
               ("penny", f"Better than losing ${AVG_LOSS}.", "Better than losing four hundred four bucks.", {"mood": "smile"})], 0.25, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props_back": [{"type": "bags", "x": 560, "y": 1335, "times": [-1, -1, -1, -1], "dx": 85}],
     "actors": [{"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 760, 1010]], "mood": "smile"},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 270, 1190]], "mood": "smile"}]})

# S6 - outro, loops back to "use it or lose it"
ls, end = say([("penny", "Use it or lose it. Follow us!", "Use it or lose it. Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Use it or", "*lose it.*"], "size": 100,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial or tax advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_fsa_story_pro.mp4", "tag": "MONEY STORY",
        "source": "EBRI FSA report (Oct 2026): ~40% of FSA holders forfeited money in 2024, average $404 among them. IRS Rev. Proc. 2025-32: 2026 carryover max $680 if your plan allows. Deadlines vary by plan. Bill is a made-up example.",
        "scenes": scenes, "voices": voices, "captions": []}
json.dump(spec, open("/home/claude/reelkit/spec_fsa.json", "w"))
print("total", round(T[0], 1), "s")
