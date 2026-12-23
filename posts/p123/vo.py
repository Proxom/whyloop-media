# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per line. usage: <venv>/python vo.py <ttsdir> <outdir>
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "Why can't a cam strap slip back?",
 "Inside the buckle, a spring pushes a toothed cam down onto the strap.",
 "Pull the tail, and the strap drags the teeth forward. The cam tips up, so the strap slides through.",
 "Now the load pulls back. The teeth drag the cam the other way. It swings down, into a smaller gap, so it squeezes harder.",
 "To let go, press the tab. It lifts the cam off the strap.",
 "Pulling back only swings the cam tighter.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.12, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]))
