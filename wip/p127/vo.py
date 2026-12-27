# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per line. usage: <venv>/python vo.py <ttsdir> <outdir>
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "It clicks in with one push. But pull as hard as you want, and it won't come out. Why?",
 "Inside, the clip has two springy arms. Each one ends in a hook.",
 "Going in, the front of each hook is a slope. The edge slides along the slope and bends the arm in.",
 "Past the edge... Click! The arm springs back out, into the window.",
 "Now pull. The back of the hook is flat, so pulling just jams it against the edge. Nothing bends the arm in.",
 "Only your fingers can. Squeeze both hooks in, and they slip past the edge.",
 "A slope to get in. A flat back to stay in.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.2, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]), sum(d['dur'] for d in info))
