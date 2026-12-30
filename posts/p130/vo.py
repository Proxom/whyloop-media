# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per clip. usage: <venv>/python vo.py <ttsdir> <outdir>
# Clips that start with "Thud!" are placed on the event itself (shoes hit the drum).
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "The truck loses its air, and...",
 "Thud! The brakes go on, all by themselves. Why?",
 "This brake chamber hides a big, strong spring.",
 "The spring wants to push the rod out. But air pushes back, and holds the spring in.",
 "So while there's air, the brakes stay off, and the wheel turns.",
 "Now the air leaks out. Below about half pressure, the spring wins.",
 "It pushes the rod out. The rod swings the lever, the lever turns the cam, and the cam spreads the shoes...",
 "Thud! They press on the drum, and the wheel stops.",
 "Air holds the brakes off. No air, and the spring puts them on.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.2, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]), sum(d['dur'] for d in info))
