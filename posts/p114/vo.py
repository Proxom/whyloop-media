# Kokoro-82M int8 (Apache-2.0) voiceover, one wav per line. usage: <venv>/python vo.py <ttsdir> <outdir>
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "Why doesn't a kickstand fall down while you ride?",
 "A spring pulls the leg up. Its pull runs above the pivot, so bumps can't drop it.",
 "Kick it down. The spring stretches, and its pull moves toward the pivot.",
 "Dead center.",
 "Push it past. Snap!",
 "Now the same spring pulls it down, so it stays down.",
 "One spring. Above the pivot, it holds up. Below, it holds down.",
]
k = Kokoro(f'{TTS}/model_q8.onnx', f'{TTS}/voices.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.12, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps(info))
