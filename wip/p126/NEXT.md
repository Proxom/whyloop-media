# p126 fuel door push-push latch "PUSH IT SHUT. / PUSH IT OPEN?" - track A (Kokoro af_heart 1.2) - group V - slot 28 Dec 2026 17:00 (run ig-kind-gates-1009-26dec)
Done: VO, kin.py (KIN PASS), scene.html (preview checked), audio (I -15.1, TP -3.1, HP4k gap 19.8), post texts (spell OK).
Left: final render -> encode -> HARD GATE -> fresh review -> schedule.
Rebuild: <venv>/python vo.py <ttsdir> vo; <venv>/python kin.py; <venv>/python audio.py; bash master_p126.sh vo_stem.wav bed_stem.wav mix.wav 4 -5 -15; <venv>/python mkpost.py
Render: node tools/render/render.js wip/p126/scene.html <frames> 30 1 0 1000 0.75 0 0 1 1080 1920 1 (0.34 s/frame); encode.sh <frames> mix.wav <mp4> 33.33 30
