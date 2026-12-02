# Reel toolkit

- `reel.py` – base renderer (charts, text, quiz, stat, outro scenes) from a JSON spec.
- `reel_pro.py` – adds Kokoro voices with lip sync, karaoke captions, camera push-ins, whip transitions, whooshes, hit/tick SFX and a high-quality encode. Run: `python3 reel_pro.py spec.json [--frames dir]`.
- `coin.py` – **Penny**, the copper-coin mascot who hosts every reel (`host` and `versus` scenes, plus a `"coin": {...}` overlay on any scene).
- `build_roth.py` – example script builder: writes Penny's lines, records them with Kokoro (`af_heart`, speed 1.17), times every scene to the audio and writes the spec.

Voices: `pip install --break-system-packages kokoro-onnx soundfile`, then download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 into `/home/claude/voices/`.

Final encode is capped at 12 Mbps (re-encode with `-crf 17 -maxrate 12M -bufsize 24M` if the file comes out larger).
