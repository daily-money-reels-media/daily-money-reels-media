import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_stamp"; os.makedirs(VO, exist_ok=True)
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





print("16x:", round(82/5,1), "2007->2026:", 82/41)

# 0 hook - fast open
ls, end = lines_for([("In 1963, a stamp cost *5 cents.* Guess what it costs now.", "In nineteen sixty-three, a stamp cost five cents. Guess what it costs now!")], 0.12, caption=False)
add({"type": "host", "duration": round(end + 0.3, 2), "title": ["A stamp cost *5¢*"], "title_size": 96, "bubble_y": 760, "coin_y": 1100, "lines": ls})

# 1 bars
ls, end = lines_for([("1963: 5¢. 1985: 22¢. 2007: 41¢. Today: 82¢.",
                      "Nineteen sixty-three, five cents. Nineteen eighty-five, twenty-two. Two thousand seven, forty-one. Today? Eighty-two!")], 0.3)
add({"type": "bar_compare", "duration": round(max(5.0, end + 0.6), 2), "title": "One First-Class stamp", "suffix": "¢",
     "bars": [{"label": "1963", "value": 5, "color": "accent3"}, {"label": "1985", "value": 22, "color": "accent3"},
              {"label": "2007", "value": 41, "color": "accent2"}, {"label": "2026", "value": 82, "color": "accent4"}],
     "lines_voice": ls, "coin": {"x": 130, "y": 520, "r": 60}})

# 2 quiz
ls, end = lines_for([("Quiz! From 2007 to 2026, the stamp price went up...?", "Quiz! From two thousand seven to now, the stamp price went up by how much?")], 0.2)
cs = end + 0.2; rv = cs + 2.4
ls2, end2 = lines_for([("B! It doubled.", "B! It doubled. Forty-one cents to eighty-two.", {"mood": "shock"})], rv + 0.25, caption=False)
add({"type": "quiz", "duration": round(end2 + 0.5, 2), "question": ["2007 → 2026:", "the stamp price went up...?"],
     "options": ["1.5x", "2x", "3x"], "answer": 1, "count_start": round(cs, 2), "reveal": round(rv, 2),
     "reveal_text": "41¢ → 82¢", "ticks": [round(cs + 0.8 * i, 2) for i in range(3)], "hits": [round(rv, 2)],
     "lines": ls + ls2, "coin": {"x": 930, "y": 1290, "r": 72}})

# 3 stat
ls, end = lines_for([("That's 16 times the 1963 price.", "That's sixteen times the nineteen sixty-three price!")], 0.15)
ct = min(1.3, end * 0.6)
add({"type": "stat", "duration": round(end + 0.7, 2), "label": "A stamp today", "value": 82, "suffix": "¢",
     "size": 240, "count_time": round(ct, 2), "sub": ["16x the 1963 price of 5¢"],
     "ticks": [round(0.35 + 0.07 * i, 2) for i in range(int(ct / 0.07))], "hits": [round(0.35 + ct, 2)],
     "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72, "mood": "shock"}})

# 4 twist
ls, end = lines_for([("Twist: USPS says since about 1980, stamp prices have roughly kept pace with inflation.",
                      "Plot twist. The Postal Service says since about nineteen eighty, stamp prices have roughly kept pace with inflation.")], 0.3)
add({"type": "text", "duration": round(end + 0.6, 2), "lines": ["Plot twist:", "since ~1980, stamps", "roughly *kept pace*", "with inflation"],
     "sub": ["Source: USPS"], "size": 76, "top": 470, "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72, "mood": "smug"}})

# 5 money move
ls, end = lines_for([("Money move: Forever stamps never expire. Buy before a price hike, and they still mail a letter later.",
                      "Money move? Forever stamps never expire. Buy them before a price hike, and they still mail a letter later.")], 0.3)
add({"type": "text", "duration": round(end + 0.6, 2), "lines": ["Money move:", "*Forever* stamps", "never expire.", "Buy *before* a hike."],
     "size": 78, "top": 470, "lines_voice": ls, "coin": {"x": 930, "y": 1290, "r": 72}})

# 6 outro
ls, end = lines_for([("Follow me. See you tomorrow!", "Follow me. See you tomorrow!")], 0.4, caption=False)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Same stamp.", "*Double* the price."], "size": 88,
     "cta": "Follow for a money fact every day", "note": "Educational only, not financial advice.",
     "lines_voice": ls, "coin": {"x": 540, "y": 1300, "r": 90, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_stamps_pro.mp4",
        "source": "First-Class one-ounce stamp prices: USPS postal history and Postal Regulatory Commission (82\u00a2 since July 2026).",
        "scenes": scenes, "voices": voices, "captions": captions}
json.dump(spec, open("/home/claude/reelkit/spec_stamps.json", "w"))
print("total", round(T[0], 1), "s")
