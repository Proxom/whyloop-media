# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per line. usage: <venv>/python vo.py <ttsdir> <outdir>
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "How do train cars lock together, with nobody between them?",
 "Push the cars together, and the other coupler shoves this open knuckle shut, around its pin.",
 "A heavy lock was resting on the knuckle's tail. The tail swings away, so the lock drops right behind it.",
 "Now pull. The knuckle tries to swing open, but its tail hits the lock.",
 "To let go, a lever lifts the lock, and the knuckle swings open.",
 "The knuckle swings shut, and gravity drops the lock.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.12, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]))
