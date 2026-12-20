# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per line. usage: <venv>/python vo.py <ttsdir> <outdir>
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "Why doesn't a trailer pop off the ball on a bump?",
 "Pull the pin, lift the lever, and a steel clamp slides back. Now the coupler lifts right off.",
 "Close the lever: the clamp slides in under the ball's widest part. Now the way out is smaller than the ball.",
 "So on a bump, the coupler jumps up, but the clamp hits the ball's lower curve and stops.",
 "And a pin through the lever keeps the clamp from sliding back.",
 "The ball is trapped below its widest part.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.12, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]))
