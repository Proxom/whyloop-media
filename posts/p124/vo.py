# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per line. usage: <venv>/python vo.py <ttsdir> <outdir>
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "Why doesn't a bike chain come apart at the quick link?",
 "A quick link is two plates. Each one has a pin, and a keyhole slot for the other pin.",
 "When you pedal, the chain pulls the ends apart. That slides each pin into the narrow end of its slot.",
 "The pin's head is wider than that narrow end, so the plate can't lift off. As long as the chain pulls, it stays locked.",
 "To open it, squeeze the ends together. The pins slide back to the wide end, and the plate lifts off.",
 "The chain's own pull locks the link.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.15, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]), sum(d['dur'] for d in info))
