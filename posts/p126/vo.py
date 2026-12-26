# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per line. usage: <venv>/python vo.py <ttsdir> <outdir>
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "Push the fuel door: it stays shut. Push again: it pops open. How?",
 "Behind the door is a plunger. A spring pushes it out.",
 "On its side is a heart-shaped track. A pin on a sliding wire rides in it.",
 "Push the door in, and the pin slides up the left side, past the heart.",
 "Let go. The spring pushes back, and the pin drops into the notch. The door stays shut.",
 "Push again. The pin leaves the notch, and a slanted wall steers it to the right.",
 "Now nothing holds it. The spring pushes the plunger out. The door pops open.",
 "One heart, two pushes, one loop.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.2, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]), sum(d['dur'] for d in info))
