# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per clip. usage: <venv>/python vo.py <ttsdir> <outdir>
# Lines are split at the sound word so the clip that starts with "Clunk!" is placed on the event itself.
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "Key out. Turn the wheel a little, and...",
 "Clunk! Now it won't turn. Why?",
 "Inside the column, the steering shaft has a steel collar with a notch.",
 "Above it sits a steel bolt. A spring pushes it down, but the key's cam holds it up.",
 "Turn the key off, and the cam lets go. The bolt drops onto the collar.",
 "Turn the wheel, and the notch comes around...",
 "Clunk! The bolt drops in. Now the wheel can't turn either way.",
 "Key in and turn it: the cam lifts the bolt out, and the wheel is free.",
 "The key holds the bolt up. No key, and it drops into the notch.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.2, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]), sum(d['dur'] for d in info))
