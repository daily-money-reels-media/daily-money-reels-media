import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_lb"; os.makedirs(VO, exist_ok=True)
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


LB = 42                      # BofA 2026 Better Money Habits (Ipsos): % of Gen Z (18-29) who practice loud budgeting
TICKET, RIDE = 150, 60       # example New Year's Eve costs
PLAN = TICKET + RIDE         # 210
ALT = 40                     # example: potluck at home
SAVED = PLAN - ALT
assert (PLAN, SAVED) == (210, 170)

# S1 - hook
ls, end = say([("penny", f"Stop. That ${PLAN} New Year's party? Say it loud.", "Stop. That two-ten New Year's party? Say it loud.", {"mood": "worried"}),
               ("bill", "Say what loud?", "Say what loud?", {"mood": "shock"})], 0.1, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.35, 2), "lines": ls, "hits": [0.0], "vibrate": [0.0],
     "props": [{"type": "phone", "x": 560, "y": 560, "w": 500, "h": 440, "t0": -1, "header": "NYE party", "style": "due",
                "notes": [{"t": -0.6, "title": "Party ticket", "sub": f"${TICKET}"}, {"t": -0.4, "title": "Ride there + back", "sub": f"${RIDE}"}]}],
     "actors": [{"id": "bill", "kind": "bill", "r": 125, "keys": [[0, 320, 1180]], "mood": "smile", "moods": [[ls[1]["at"] - 0.1, "shock"]]},
                {"id": "penny", "kind": "penny", "r": 105, "keys": [[0, 840, 1210]], "mood": "worried"}]})

# S2 - what it is
ls, end = say([("penny", "Your budget. That's loud budgeting.", "Your budget. That's loud budgeting."),
               ("penny", f"\"I'm in, but my limit is ${ALT}.\"", "I'm in, but my limit is forty dollars."),
               ("bill", "Won't my friends think I'm broke?", "Won't my friends think I'm broke?", {"mood": "worried"})], 0.2, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls,
     "props": [{"type": "note", "x": 560, "y": 560, "w": 580, "h": 300, "t": 0.2, "lines": ["MY LIMIT:", f"${ALT}"], "size": 64}],
     "actors": [{"id": "bill", "kind": "bill", "r": 120, "keys": [[0, 300, 1180]], "mood": "worried"},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 850, 1210]], "mood": "smile"}]})

# S3 - the stat
ls, end = say([("penny", f"{LB}% of Gen Z already do it.", "Forty-two percent of Gen Z already do it.", {"no_bubble": True}),
               ("penny", "They tell friends what they can't afford.", "They tell friends what they can't afford.", {"no_bubble": True})], 0.4, gap=0.25)
add({"type": "story", "bg": "plain", "duration": round(max(end + 0.5, 4.0), 2), "lines": ls, "hits": [1.9],
     "title": ["Gen Z who *loud budget*"], "title_size": 64, "title_y": 250,
     "props": [{"type": "dots", "x": 540, "y": 520, "red": LB, "t": 0.1, "fill_time": 1.3},
               {"type": "pop", "text": f"{LB}%", "x": 540, "y": 1215, "t": 1.9, "size": 170, "color": "accent", "box": False,
                "sub": "Bank of America, 2026", "sub_size": 44}],
     "actors": [{"id": "penny", "kind": "penny", "r": 90, "keys": [[0, 900, 1620]], "mood": "smile"}]})

# S4 - the math / lesson
ls, end = say([("penny", f"Potluck at yours instead? About ${ALT}.", "Potluck at yours instead? About forty bucks."),
               ("penny", f"That's ${SAVED} back in your pocket.", "That's a hundred seventy back in your pocket.")], 0.3, gap=0.25)
add({"type": "story", "bg": "home", "duration": round(end + 0.4, 2), "lines": ls, "kaching": [ls[1]["at"] + 0.3],
     "props": [{"type": "note", "x": 560, "y": 560, "w": 600, "h": 300, "t": 0.3, "lines": [f"${PLAN} → ${ALT}", f"+${SAVED} SAVED"], "size": 64}],
     "actors": [{"id": "penny", "kind": "penny", "r": 110, "keys": [[0, 300, 1170]], "mood": "smile"},
                {"id": "bill", "kind": "bill", "r": 115, "keys": [[0, 780, 1160]], "mood": "worried", "moods": [[ls[1]["at"] + 0.3, "smile"]]}]})

# S5 - the joke
ls, end = say([("bill", "I HAVE A BUDGET!", "I have a budget!", {"mood": "shock"}),
               ("penny", "Not that loud, Bill.", "Not that loud, Bill.", {"mood": "smile"})], 0.25, gap=0.3)
add({"type": "story", "bg": "home", "duration": round(end + 0.5, 2), "lines": ls, "hits": [0.25],
     "actors": [{"id": "bill", "kind": "bill", "r": 130, "keys": [[0, 320, 1180]], "mood": "shock", "moods": [[ls[1]["at"] + 0.4, "smile"]]},
                {"id": "penny", "kind": "penny", "r": 100, "keys": [[0, 840, 1210]], "mood": "smile"}]})

# S6 - outro, echoes "loud"
ls, end = say([("penny", "Say your budget loud. Follow us!", "Say your budget loud. Follow us!")], 0.25)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Say it", "*out loud.*"], "size": 104,
     "cta": "Follow for a money story every day", "note": "Educational only, not financial advice.",
     "lines_voice": [dict(l, who="penny") for l in ls], "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_lb_story_pro.mp4", "tag": "MONEY STORY",
        "source": "Bank of America 2026 Better Money Habits study (Ipsos, Gen Z ages 18-29): 42% practice loud budgeting. Party, ride and potluck costs are examples.",
        "scenes": scenes, "voices": voices, "captions": [], "preview_fracs": [0.0, 0.5, 0.95]}
json.dump(spec, open("/home/claude/reelkit/spec_lb.json", "w"))
print("total", round(T[0], 1), "s")
