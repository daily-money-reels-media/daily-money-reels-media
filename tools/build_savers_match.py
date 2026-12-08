import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_savers"; os.makedirs(VO, exist_ok=True)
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








# 0 hook: buzzer, 100/100 hook
ls, end = lines_for([("$1,000 match? Only through your job, right?", "A thousand dollar match? Only through your job, right?", {"mood": "smug"})], 0.1, caption=False)
bz = round(end + 0.12, 2)
add({"type": "hook", "style": "buzzer", "duration": round(bz + 0.95, 2), "buzz": bz, "buzz_sfx": [bz], "hits": [bz],
     "title": ["Quick question..."], "lines": ls})

# 1 host
ls, end = lines_for([("Wrong! Starting in 2027, the government matches you.", "Wrong! Starting in twenty twenty-seven, the government matches you."),
                     ("Up to 50% of what you save.", "Up to fifty percent of what you save.")], 0.1, gap=0.2, caption=False)
add({"type": "host", "duration": round(end + 0.3, 2), "title": ["The *Saver's Match*"], "title_size": 86,
     "instant": True, "bubble_y": 780, "coin_y": 1110, "lines": ls})

# 2 bars
ls, end = lines_for([("Save $2,000. Get up to $1,000 free.", "Save two thousand. Get up to a thousand, free!")], 0.3)
add({"type": "bar_compare", "duration": round(max(3.8, end + 0.9), 2), "title": "Save $2,000, get up to $1,000", "prefix": "$",
     "bars": [{"label": "You save", "value": 2000, "color": "accent3"}, {"label": "Match", "value": 1000, "color": "accent"},
              {"label": "In account", "value": 3000, "color": "accent2"}],
     "lines_voice": ls, "coin": {"x": 130, "y": 520, "r": 60}})

# 3 quiz
ls, end = lines_for([("Quiz! Where does the match go?", "Quiz! Where does the match go?")], 0.15)
cs = end + 0.15; rv = cs + 2.4
ls2, end2 = lines_for([("B! Straight into your retirement account.", "B! Straight into your retirement account.", {"mood": "smug"})], rv + 0.2, caption=False)
add({"type": "quiz", "duration": round(end2 + 0.4, 2), "question": ["Where does the", "*$1,000 match* go?"],
     "options": ["Your paycheck", "Retirement account", "Your tax refund"], "opt_size": 54, "answer": 1, "count_start": round(cs, 2), "reveal": round(rv, 2),
     "reveal_text": "Deposited for you", "ticks": [round(cs + 0.8 * i, 2) for i in range(3)], "hits": [round(rv, 2)],
     "lines": ls + ls2, "coin": {"x": 930, "y": 1290, "r": 72}})

# 4 stat
ls, end = lines_for([("It's for low and moderate incomes.", "It's for low and moderate incomes."),
                     ("You claim it on your 2027 tax return.", "You claim it on your twenty twenty-seven tax return.")], 0.15, gap=0.2)
ct = min(1.2, end * 0.4)
add({"type": "stat", "duration": round(end + 0.4, 2), "label": "Max match, per person, per year", "value": 1000, "prefix": "$",
     "size": 230, "count_time": round(ct, 2), "sub": ["Low & moderate incomes", "Claim it on your 2027 return"],
     "ticks": [round(0.35 + 0.07 * i, 2) for i in range(int(ct / 0.07))], "hits": [round(0.35 + ct, 2)],
     "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72, "mood": "smug"}})

# 5 outro (loops back to the hook)
ls, end = lines_for([("Follow me. Your $1,000 match, no job needed.", "Follow me. Your thousand dollar match, no job needed!")], 0.25, caption=False)
add({"type": "outro", "duration": round(end + 0.7, 2), "lines": ["Your *$1,000* match.", "No job needed."], "size": 86,
     "cta": "Follow for a money fact every day", "note": "Educational only, not financial or tax advice.",
     "lines_voice": ls, "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_savers_match_pro.mp4",
        "source": "IRS: Saver's Match (IR-2026-148), starts with 2027 contributions; up to 50% of $2,000, max $1,000 per person. Eligibility rules apply.",
        "scenes": scenes, "voices": voices, "captions": captions}
json.dump(spec, open("/home/claude/reelkit/spec_savers.json", "w"))
print("total", round(T[0], 1), "s")
