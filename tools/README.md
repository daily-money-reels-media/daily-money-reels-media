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
