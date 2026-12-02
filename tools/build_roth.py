import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_roth"; os.makedirs(VO, exist_ok=True)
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


# 0 hook - Penny centre stage
ls, end = lines_for([("Roth IRA or *401(k)?* Let's settle it.",
                      "Roth I.R.A., or four oh one K? Let's settle it!")], 0.35, caption=False)
add({"type": "host", "duration": round(end + 0.45, 2), "title": ["*Roth IRA* vs *401(k)*"], "lines": ls})

# 1 versus part 1
ls, end = lines_for([
    ("401(k): through your job. Roth IRA: you open it.",
     "Four oh one K? Through your job. Roth I.R.A.? You open it yourself."),
    ("401(k): tax break now. Roth: tax-free later.",
     "Four oh one K: tax break now. Roth: tax free later."),
    ("2027 limits: $25,500 vs. $7,500.",
     "Twenty twenty-seven limits? Twenty-five thousand five hundred, versus seventy-five hundred.")],
    0.5, gap=0.25)
rows = [{"label": "Who opens it", "l": "Your job", "r": "You"},
        {"label": "Taxes", "l": "Break now", "l_sub": "taxed later*", "r": "Pay now", "r_sub": "tax-free later"},
        {"label": "2027 limit", "l": "$25,500", "r": "$7,500"}]
for row, ln in zip(rows, ls): row["at"] = ln["at"]; row["dur"] = ln["dur"]
add({"type": "versus", "duration": round(end + 0.45, 2), "left": "401(k)", "right": "Roth IRA", "rows": rows, "lines": ls, "coin_x": 965})

# 2 versus part 2
ls, end = lines_for([
    ("401(k)s often come with a free match. Roths never do.",
     "Four oh one Ks often come with a free match. Roths never do."),
    ("Roths have an income limit. Single? It starts at $158K.",
     "Roths have an income limit. Single? It starts at a hundred fifty-eight K."),
    ("Bonus: Roth contributions come out anytime, penalty-free.",
     "Bonus! What you put into a Roth comes out anytime, penalty free.", {"mood": "smug"})],
    0.4, gap=0.25)
rows = [{"label": "Free employer match", "l": True, "l_sub": "Often", "r": False, "r_sub": "Never"},
        {"label": "Income limit", "l": "None", "r": "Yes", "r_sub": "from $158K single"},
        {"label": "Take contributions out early", "l": False, "l_sub": "Penalty before 59½", "r": True, "r_sub": "Anytime"}]
for row, ln in zip(rows, ls): row["at"] = ln["at"]; row["dur"] = ln["dur"]
add({"type": "versus", "duration": round(end + 0.45, 2), "left": "401(k)", "right": "Roth IRA", "rows": rows, "lines": ls, "coin_x": 965})

# 3 quiz
ls, end = lines_for([("Quiz! Your job matches 4%. Where does your first dollar go?",
                      "Quiz! Your job matches four percent. Where does your first dollar go?")], 0.2)
cs = end + 0.2; rv = cs + 2.4
ls2, end2 = lines_for([("B! Free money first.", "B! Free money first.", {"mood": "smug"})], rv + 0.25, caption=False)
add({"type": "quiz", "duration": round(end2 + 0.5, 2), "question": ["Your job matches 4%.", "Your *first dollar* goes to...?"],
     "options": ["Roth IRA", "401(k) match", "Savings account"], "answer": 1, "count_start": round(cs, 2), "reveal": round(rv, 2),
     "reveal_text": "Free money first.", "ticks": [round(cs + 0.8 * i, 2) for i in range(3)], "hits": [round(rv, 2)],
     "lines": ls + ls2, "coin": {"x": 930, "y": 1290, "r": 72}})

# 4 stat
ls, end = lines_for([("On $60K, that's $2,400 a year. Free.",
                      "On sixty K, that's twenty-four hundred a year. Free!")], 0.15)
ct = min(1.6, end * 0.6)
add({"type": "stat", "duration": round(end + 0.7, 2), "label": "A 4% match on a $60K salary", "value": 2400, "prefix": "$", "suffix": "/yr",
     "size": 190, "count_time": round(ct, 2), "sub": ["Free money, every single year."],
     "ticks": [round(0.35 + 0.07 * i, 2) for i in range(int(ct / 0.07))], "hits": [round(0.35 + ct, 2)],
     "lines": ls, "coin": {"x": 930, "y": 1290, "r": 72, "mood": "shock"}})

# 5 common order
ls, end = lines_for([("A common order: match, then Roth, then back to the 401(k).",
                      "A common order? Match. Then Roth. Then back to the four oh one K.")], 0.3)
add({"type": "text", "duration": round(end + 0.7, 2), "lines": ["A common order:", "1. *401(k)* to the match", "2. *Roth IRA*", "3. Back to the *401(k)*"],
     "size": 74, "top": 520, "lines_": ls, "lines": ["A common order:", "1. *401(k)* to the match", "2. *Roth IRA*", "3. Back to the *401(k)*"],
     "coin": {"x": 930, "y": 1290, "r": 72}})
scenes[-1]["lines_voice"] = ls

# 6 outro
ls, end = lines_for([("Follow me. See you tomorrow!", "Follow me. See you tomorrow!")], 0.5, caption=False)
add({"type": "outro", "duration": round(end + 0.9, 2), "lines": ["Now you know", "*the difference.*"], "size": 88,
     "cta": "Follow for a money fact every day", "note": "Educational only, not financial advice.",
     "lines_voice": ls, "coin": {"x": 540, "y": 1210, "r": 105, "enter": True}})

spec = {"out": "/home/claude/reelkit/reel_roth_vs_401k_pro.mp4",
        "source": "*Traditional 401(k); many plans also offer a Roth 401(k). 2027 limits: IRS. Roth income limit for single filers. Not tax advice.",
        "scenes": scenes, "voices": voices, "captions": captions}
json.dump(spec, open("/home/claude/reelkit/spec_roth.json", "w"))
print("total", round(T[0], 1), "s")
