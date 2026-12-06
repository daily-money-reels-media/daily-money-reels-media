import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VO = "/home/claude/reelkit/vo_hookdemo"; os.makedirs(VO, exist_ok=True)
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






# Style 1: number slam
ls, end = lines_for([("Wait... 82 cents?!", "Wait... eighty-two cents?!", {"wave": False})], 0.3, caption=False)
add({"type": "hook", "style": "slam", "duration": round(end + 0.5, 2), "big": "82\u00a2", "sub": ["for *ONE* stamp?!"],
     "hits": [0.0], "lines": ls})
# Style 2: wrong answer
ls, end = lines_for([("Stamps still cost like 30\u00a2, right?", "Stamps still cost like thirty cents, right?")], 0.1, caption=False)
bz = round(end + 0.15, 2)
add({"type": "hook", "style": "buzzer", "duration": round(bz + 1.1, 2), "buzz": bz, "buzz_sfx": [bz], "hits": [bz],
     "title": ["Quick question..."], "lines": ls})
spec = {"out": "/home/claude/reelkit/hook_demo.mp4", "source": "Demo of opening hooks", "scenes": scenes, "voices": voices, "captions": captions}
json.dump(spec, open("/home/claude/reelkit/spec_hookdemo.json", "w"))
print("total", round(T[0], 1), "s")
