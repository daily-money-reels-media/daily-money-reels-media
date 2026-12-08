# Reel toolkit

- `reel.py` – base renderer (charts, text, quiz, stat, outro scenes) from a JSON spec.
- `reel_pro.py` – adds Kokoro voices with lip sync, karaoke captions, camera push-ins, whip transitions, whooshes, hit/tick SFX and a high-quality encode. Run: `python3 reel_pro.py spec.json [--frames dir]`.
- `coin.py` – **Penny**, the copper-coin mascot who hosts every reel (`host` and `versus` scenes, plus a `"coin": {...}` overlay on any scene).
- `build_roth.py` – example script builder: writes Penny's lines, records them with Kokoro (`af_heart`, speed 1.17), times every scene to the audio and writes the spec.

Voices: `pip install --break-system-packages kokoro-onnx soundfile`, then download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 into `/home/claude/voices/`.

Final encode is capped at 12 Mbps (re-encode with `-crf 17 -maxrate 12M -bufsize 24M` if the file comes out larger).

## Retention rules (from the first week's data)
- The hook scene (`host`, scene 0) must set `"instant": true` so frame 0 is fully drawn (title, Penny, speech bubble). Early reels opened on a blank dark frame and 80-100% of viewers skipped in the first 3 seconds.
- Penny's first line starts at ~0.1 s and is a curiosity gap or surprising number, under ~10 words.
- Keep reels 25-32 seconds (average watch time was only 4-9 s on 40-48 s reels): hook, one chart or comparison, quiz, reveal, one-line takeaway, outro.

## Opening hooks (every reel starts with one)
Scene 0 is a `hook` scene (1.5-3 s) before Penny explains. Alternate styles day to day:
- `"style": "slam"`: `big` (the shocking number, e.g. "82¢"), `sub` (e.g. ["for *ONE* stamp?!"]), `"hits": [0.0]`, and Penny's reaction line ("Wait... eighty-two cents?!") at ~0.3 s.
- `"style": "buzzer"`: `title` (e.g. ["Quick question..."]), Penny says a common myth at ~0.1 s, then `buzz` = end of her line + 0.15 with `"buzz_sfx": [buzz]` and `"hits": [buzz]`; a red X stamps WRONG.
See `build_hookdemo.py` for both. After the hook, the `host` scene (with `"instant": true`) gives the real answer.

## Quality checks (tools/igtools, from Jakeschincariol/instagram-agent-skill, MIT)
Run all with `python3 -I`. They only read/write local text files.
1. Hook: write 3 candidate opening lines (Penny's first line) for the day's hook style, save one per line, and run
   `python3 -I tools/igtools/hookscore.py hooks.txt`. Use the top one; if it scores under 65, write better ones and rescore.
   Track record: the buzzer myth line scored 77 and had the week's lowest skip rate; number-slam lines scored ~60.
2. Timing: put Penny's full spoken script (one line per beat) in script.txt and run
   `python3 -I tools/igtools/beats.py script.txt --target 28`. Fix any hook over 3 s or beat over 4 s.
3. Caption: run `python3 -I tools/igtools/caption.py caption.txt` and fix every FAIL/WARN. The visible first lines
   (before "... more") must hold the hook number and exactly one ask (comment the quiz answer, or send to a friend).
4. Humanize: `python3 -I tools/igtools/humanize.py caption.txt --lexicon tools/igtools/slop.json -o caption.txt`,
   then `python3 -I tools/igtools/detect.py caption.txt --lexicon tools/igtools/slop.json`; aim for a HUMAN SCORE of
   70+ by varying sentence length and writing like a person talking. Keep sources and the disclaimer intact.
Report the hook score and caption verdict in the daily approval message.
