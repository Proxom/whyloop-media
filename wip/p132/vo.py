# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per clip. usage: <venv>/python vo.py <ttsdir> <outdir>
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "You click to change gear... but nothing happens until you pedal. Why?",
 "The chain runs on one cog of the cassette.",
 "Below it, the derailleur feeds the chain in through a small guide wheel.",
 "Click! The cable pulls the derailleur sideways, under the bigger cog.",
 "But the pedals are still, so the chain just runs at an angle.",
 "Now pedal. The chain runs in at an angle...",
 "and the teeth of the bigger cog catch it, link by link.",
 "The derailleur only steers. Pedaling moves the chain over.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.2, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]), sum(d['dur'] for d in info))
