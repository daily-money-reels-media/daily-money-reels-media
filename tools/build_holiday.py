import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_holiday"; os.makedirs(VO, exist_ok=True)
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






avg26, avg25 = 1654, 1595
monthly = avg26 / 12
print("monthly", round(monthly, 2), "pct", round((avg26 - avg25) / avg25 * 100, 1))

# 0 hook: slam
ls, end = lines_for([("Wait... $1,654?!", "Wait... sixteen fifty-four?!", {"wave": False})], 0.3, caption=False)
add({"type": "hook", "style": "slam", "duration": round(end + 0.45, 2), "big": "$1,654", "sub": ["on the *holidays?!*"],
     "size": 230, "hits": [0.0], "lines": ls})

# 1 host
ls, end = lines_for([("That's what the average household plans to spend this holiday season.",
                      "That's what the average household plans to spend this holiday season.")], 0.1, caption=False)
add({"type": "host", "duration": round(end + 0.35, 2), "title": ["Holiday spending *2026*"], "title_size": 84,
     "instant": True, "bubble_y": 760, "coin_y": 1100, "lines": ls})

# 2 bars
ls, end = lines_for([("Up 4% from last year.", "Up four percent from last year.")], 0.3)
add({"type": "bar_compare", "duration": round(max(3.6, end + 1.2), 2), "title": "Planned holiday spend", "prefix": "$",
     "bars": [{"label": "2025", "value": avg25, "color": "accent3"}, {"label": "2026", "value": avg26, "color": "accent4"}],
     "lines_voice": ls, "coin": {"x": 130, "y": 520, "r": 60}})

# 3 quiz
ls, end = lines_for([("Quiz! Who's spending more this year?", "Quiz! Who's driving the spending this year?")], 0.15)
cs = end + 0.15; rv = cs + 2.4
ls2, end2 = lines_for([("B! Half of all holiday spending.", "B! For the first time, they're half of all holiday spending.", {"mood": "shock"})], rv + 0.2, caption=False)
add({"type": "quiz", "duration": round(end2 + 0.4, 2), "question": ["Who's driving", "holiday spending *up?*"],
     "options": ["Boomers", "Gen Z & millennials", "Gen X"], "opt_size": 50, "answer": 1, "count_start": round(cs, 2), "reveal": round(rv, 2),
     "reveal_text": "50% of the spend", "ticks": [round(cs + 0.8 * i, 2) for i in range(3)], "hits": [round(rv, 2)],
     "lines": ls + ls2, "coin": {"x": 930, "y": 1290, "r": 72}})

# 4 stat: money move
ls, end = lines_for([("Money move: save $138 a month and next year's holidays are paid in cash.",
                      "Money move? Save a hundred thirty-eight a month, and next year's holidays are paid in cash.")], 0.15)
ct = min(1.3, end * 0.5)
add({"type": "stat", "duration": round(end + 0.5, 2), "label": "Save this much a month", "value": round(monthly), "prefix": "$",
     "size": 230, "count_time": round(ct, 2), "sub": ["= $1,654 by next December"],
     "ticks": [round(0.35 + 0.07 * i, 2) for i in range(int(ct / 0.07))], "hits": [round(0.35 + ct, 2)],
     "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72, "mood": "smug"}})

# 5 outro
ls, end = lines_for([("Follow me. See you tomorrow!", "Follow me. See you tomorrow!")], 0.3, caption=False)
add({"type": "outro", "duration": round(end + 0.8, 2), "lines": ["Plan it now.", "*No debt in January.*"], "size": 86,
     "cta": "Follow for a money fact every day", "note": "Educational only, not financial advice.",
     "lines_voice": ls, "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_holiday_pro.mp4",
        "source": "Deloitte 2026 Holiday Retail Survey: average planned household holiday spend. Savings math: $1,654 / 12 months.",
        "scenes": scenes, "voices": voices, "captions": captions}
json.dump(spec, open("/home/claude/reelkit/spec_holiday.json", "w"))
print("total", round(T[0], 1), "s")
