# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per clip. usage: <venv>/python vo.py <ttsdir> <outdir>
# Clips that start with "Crack!" are placed on the event itself (the groove tears).
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "Pull the tab up...",
 "Crack! But the lid goes in, not up. Why?",
 "The tab is held down by a rivet in the middle.",
 "And around the opening, the lid has a thin groove.",
 "The tab is a lever. Lift the tail, and the nose pushes down.",
 "Crack! The metal tears along the groove.",
 "Now the nose pushes the flap down, into the can.",
 "One short part has no groove, so the flap bends there and stays on.",
 "Tail up, nose down. The flap folds in.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.2, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]), sum(d['dur'] for d in info))
