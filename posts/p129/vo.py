# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per line. usage: <venv>/python vo.py <ttsdir> <outdir>
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "No battery. You never wind it. So what keeps this watch running?",
 "Inside, there's a heavy half-moon weight on a pivot. Gravity pulls its heavy side down.",
 "When you walk, your arm swings, and the watch tilts. But the weight stays down, so it swings around inside the watch.",
 "Gears catch every swing, either way, and turn them all in one direction...",
 "...winding a coiled spring, tighter and tighter.",
 "That spring runs the watch. Fully wound, it lasts about two days.",
 "Your arm moves the watch. Gravity holds the weight. That winds it.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.2, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]), sum(d['dur'] for d in info))
