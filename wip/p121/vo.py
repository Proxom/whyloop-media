# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per line. usage: <venv>/python vo.py <ttsdir> <outdir>
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "How does a torque wrench know when to click?",
 "Inside, a spring pushes a small block against the head's arm. That holds the arm straight.",
 "When you pull, the bolt pushes the arm sideways into the block. Below the setting, the spring wins, so the wrench is one solid bar.",
 "At the setting, your pull beats the spring. The block tips, the arm swings, and it hits the tube. Click!",
 "Twist the handle to squeeze the spring harder, and it clicks later.",
 "The spring sets the click.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.12, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]))
