import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_cola"; os.makedirs(VO, exist_ok=True)
k = Kokoro("/home/claude/voices/kokoro-v1.0.onnx", "/home/claude/voices/voices-v1.0.bin")
PENNY = ("af_heart", 1.17)
scenes, voices, captions = [], [], []
T = [0.0]; N = [0]


def tts(text):
    a, sr = k.create(text, voice=PENNY[0], speed=PENNY[1], lang="en-us")
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0] - 600): idx[-1] + 1200]
    f = f"{VO}/{N[0]:02d}.wav"; N[0] += 1; sf.write(f, a, sr)
    hop = sr // 30
    env = [float(np.sqrt(np.mean(a[i:i + hop] ** 2))) for i in range(0, len(a), hop)]
    m = max(env) or 1
    return f, len(a) / sr, [round(min(1, (e / m) ** 0.7 * 1.15), 3) for e in env]


def lines_for(items, start, gap=0.3, caption=True, mood=None):
    """items: (display_text, spoken_text[, extra]) -> line dicts timed from start; returns (lines, end)."""
    out = []; at = start
    for it in items:
        disp, spoken = it[0], it[1]
        f, d, env = tts(spoken)
        ln = {"at": round(at, 2), "dur": round(d, 2), "env": env, "text": disp}
        if len(it) > 2: ln.update(it[2])
        out.append(ln)
        voices.append({"t": T[0] + at, "file": f})
        if caption:
            captions.append({"t0": T[0] + at, "t1": T[0] + at + d, "text": disp, "scene": len(scenes)})
        at += d + gap
    return out, at - gap


def add(sc):
    scenes.append(sc); T[0] += sc["duration"]









# 0 hook: buzzer (100/100)
ls, end = lines_for([("$75 raise? Only if you activate it, right?", "A seventy-five dollar raise? Only if you activate it, right?", {"mood": "smug"})], 0.1, caption=False)
bz = round(end + 0.12, 2)
add({"type": "hook", "style": "buzzer", "duration": round(bz + 0.95, 2), "buzz": bz, "buzz_sfx": [bz], "hits": [bz],
     "title": ["Quick question..."], "lines": ls})

# 1 host
ls, end = lines_for([("Wrong! Social Security's 3.6% raise is automatic.", "Wrong! Social Security's three point six percent raise is automatic."),
                     ("It starts with January checks.", "It starts with January checks.")], 0.1, gap=0.2, caption=False)
add({"type": "host", "duration": round(end + 0.3, 2), "title": ["The *2027* raise"], "title_size": 90,
     "instant": True, "bubble_y": 780, "coin_y": 1110, "lines": ls})

# 2 bars
ls, end = lines_for([("2026 got 2.8%. 2027 gets 3.6%.", "Twenty twenty-six got two point eight. Twenty twenty-seven gets three point six.")], 0.3)
add({"type": "bar_compare", "duration": round(max(3.8, end + 0.6), 2), "title": "Social Security raise (COLA)", "suffix": "%", "decimals": 1,
     "bars": [{"label": "2026", "value": 2.8, "color": "accent3"}, {"label": "2027", "value": 3.6, "color": "accent"}],
     "lines_voice": ls, "coin": {"x": 130, "y": 520, "r": 60}})

# 3 quiz
ls, end = lines_for([("Quiz! How much does the average check go up?", "Quiz! How much does the average retirement check go up?")], 0.15)
cs = end + 0.15; rv = cs + 2.4
ls2, end2 = lines_for([("B! About $75 a month.", "B! About seventy-five dollars a month.", {"mood": "smug"})], rv + 0.2, caption=False)
add({"type": "quiz", "duration": round(end2 + 0.4, 2), "question": ["Average retirement check", "goes up about...?"],
     "options": ["$25/month", "$75/month", "$150/month"], "opt_size": 58, "answer": 1, "count_start": round(cs, 2), "reveal": round(rv, 2),
     "reveal_text": "Starting in January", "ticks": [round(cs + 0.8 * i, 2) for i in range(3)], "hits": [round(rv, 2)],
     "lines": ls + ls2, "coin": {"x": 930, "y": 1290, "r": 72}})

# 4 stat
ls, end = lines_for([("That's about $900 more a year.", "That's about nine hundred more a year.")], 0.15)
ct = min(1.2, end * 0.6)
add({"type": "stat", "duration": round(end + 0.6, 2), "label": "Average extra per year", "value": 900, "prefix": "$",
     "size": 240, "count_time": round(ct, 2), "sub": ["$75/month x 12, on average"],
     "ticks": [round(0.35 + 0.07 * i, 2) for i in range(int(ct / 0.07))], "hits": [round(0.35 + ct, 2)],
     "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72, "mood": "smug"}})

# 5 scam warning
ls, end = lines_for([("Anyone asking you to activate it? That's a scam.", "Anyone asking you to activate it? That's a scam!", {"mood": "shock"})], 0.2)
add({"type": "text", "duration": round(end + 0.5, 2), "lines": ["Asked to *activate*", "your raise?", "That's a *scam.*"], "size": 84, "top": 520,
     "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72, "mood": "shock"}})

# 6 outro (loops on "activate")
ls, end = lines_for([("Nothing to activate. Follow me.", "Nothing to activate. Follow me!")], 0.25, caption=False)
add({"type": "outro", "duration": round(end + 0.7, 2), "lines": ["It's *automatic.*", "Nothing to activate."], "size": 86,
     "cta": "Follow for a money fact every day", "note": "Educational only, not financial advice.",
     "lines_voice": ls, "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_cola_pro.mp4",
        "source": "Social Security Administration: 2027 COLA 3.6% (2026: 2.8%), average retirement benefit up about $75/month starting January 2027.",
        "scenes": scenes, "voices": voices, "captions": captions}
json.dump(spec, open("/home/claude/reelkit/spec_cola.json", "w"))
print("total", round(T[0], 1), "s")
