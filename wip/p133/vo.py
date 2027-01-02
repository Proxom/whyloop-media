# Kokoro-82M q8 (Apache-2.0) voiceover, one wav per clip. usage: <venv>/python vo.py <ttsdir> <outdir>
# Clips that contain "Thunk!" are placed so the word lands on the contact event.
import sys, os, json, soundfile as sf
from kokoro_onnx import Kokoro
TTS = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LINES = [
 "Press the stamp...",
 "Thunk! But the ink pad is on top. So how does it print below?",
 "Inside, the rubber faces up, pressed against the ink pad.",
 "Push the handle, and the axle slides straight down.",
 "But a peg on the plate rides in a curved track.",
 "The track bends, so the peg swings around, and the plate turns over.",
 "Face down now...",
 "Thunk! It prints.",
 "Let go, and the spring lifts it. The track turns it back onto the ink.",
 "Going down turns it over. Ink on top, print below.",
]
k = Kokoro(f'{TTS}/kokoro-v1.0.int8.onnx', f'{TTS}/voices-v1.0.bin')
info = []
for i, L in enumerate(LINES):
    s, sr = k.create(L, voice='af_heart', speed=1.2, lang='en-us')
    sf.write(f'{OUT}/vo{i}.wav', s, sr); info.append({'i': i, 'text': L, 'dur': round(len(s) / sr, 3)})
json.dump(info, open(f'{OUT}/vo.json', 'w'), indent=1); print(json.dumps([d['dur'] for d in info]), sum(d['dur'] for d in info))
