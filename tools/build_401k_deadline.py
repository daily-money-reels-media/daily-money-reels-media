import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_401k"; os.makedirs(VO, exist_ok=True)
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







import datetime
days_left = (datetime.date(2026, 12, 31) - datetime.date(2026, 12, 7)).days
lim, catch = 24500, 24500 + 8000
print("days", days_left, "50+", catch)

# 0 hook: buzzer
ls, end = lines_for([("I can add to my 2026 401(k) until April, right?", "I can add to my twenty twenty-six four oh one K until April, right?", {"mood": "smug"})], 0.1, caption=False)
bz = round(end + 0.15, 2)
add({"type": "hook", "style": "buzzer", "duration": round(bz + 1.0, 2), "buzz": bz, "buzz_sfx": [bz], "hits": [bz],
     "title": ["Quick question..."], "lines": ls})

# 1 host
ls, end = lines_for([("Nope! It comes from your paycheck, so December 31 is it.",
                      "Nope! It comes from your paycheck, so December thirty-first is it.")], 0.1, caption=False)
add({"type": "host", "duration": round(end + 0.3, 2), "title": ["The *Dec 31* deadline"], "title_size": 84,
     "instant": True, "bubble_y": 780, "coin_y": 1110, "lines": ls})

# 2 bars
ls, end = lines_for([("Limit: $24,500, or $32,500 if you're 50+.",
                      "The limit? Twenty-four five. Thirty-two five if you're fifty plus.")], 0.3)
add({"type": "bar_compare", "duration": round(max(4.0, end + 0.5), 2), "title": "2026 contribution limits", "prefix": "$",
     "bars": [{"label": "401(k)", "value": lim, "color": "accent"}, {"label": "401(k) 50+", "value": catch, "color": "accent2"},
              {"label": "IRA", "value": 7500, "color": "accent3"}],
     "lines_voice": ls, "coin": {"x": 130, "y": 520, "r": 60}})

# 3 quiz
ls, end = lines_for([("Quiz! When's the 2026 IRA deadline?", "Quiz! When's the I.R.A. deadline?")], 0.15)
cs = end + 0.15; rv = cs + 2.4
ls2, end2 = lines_for([("B! April 15.", "B! April fifteenth.", {"mood": "smug"})], rv + 0.2, caption=False)
add({"type": "quiz", "duration": round(end2 + 0.4, 2), "question": ["Deadline for *2026*", "IRA contributions?"],
     "options": ["Dec 31, 2026", "Apr 15, 2027", "Jun 30, 2027"], "opt_size": 56, "answer": 1, "count_start": round(cs, 2), "reveal": round(rv, 2),
     "reveal_text": "401(k)s don't get that.", "ticks": [round(cs + 0.8 * i, 2) for i in range(3)], "hits": [round(rv, 2)],
     "lines": ls + ls2, "coin": {"x": 930, "y": 1290, "r": 72}})

# 4 stat: days left
ls, end = lines_for([("24 days left. Bump your % now.", "Twenty-four days left. Bump your percentage now!")], 0.15)
ct = min(1.2, end * 0.5)
add({"type": "stat", "duration": round(end + 0.5, 2), "label": "Days left for 2026 401(k) money", "value": days_left,
     "size": 260, "count_time": round(ct, 2), "sub": ["Raise your % before your last paycheck"],
     "ticks": [round(0.35 + 0.07 * i, 2) for i in range(int(ct / 0.07))], "hits": [round(0.35 + ct, 2)],
     "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72, "mood": "shock"}})

# 5 outro
ls, end = lines_for([("Follow me. See you tomorrow!", "Follow me. See you tomorrow!")], 0.3, caption=False)
add({"type": "outro", "duration": round(end + 0.8, 2), "lines": ["401(k) deadline:", "*December 31.*"], "size": 86,
     "cta": "Follow for a money fact every day", "note": "Educational only, not financial or tax advice.",
     "lines_voice": ls, "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_401k_deadline_pro.mp4",
        "source": "IRS: 2026 limits ($24,500; $8,000 catch-up at 50+; IRA $7,500) and IRA deadline April 15, 2027. Plan rules vary; check with HR.",
        "scenes": scenes, "voices": voices, "captions": captions}
json.dump(spec, open("/home/claude/reelkit/spec_401k.json", "w"))
print("total", round(T[0], 1), "s")
