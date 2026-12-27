# p127 side-release buckle "IT CLICKS IN. / WHY NOT OUT?" - track A (Kokoro af_heart 1.2) - group E - slot 29 Dec 2026 17:00 (run ig-kind-gates-1010-27dec)
Done: VO, kin.py (KIN PASS), scene.html (previews checked), audio (I -15.0, TP -3.1, HP4k gap 20.1), post texts (spell OK).
Left: final render -> encode -> HARD GATE stills -> fresh review (clarity + visual) -> schedule.
Rebuild: <venv>/python vo.py <ttsdir> vo; <venv>/python kin.py; <venv>/python audio.py; bash master_p127.sh vo_stem.wav bed_stem.wav mix.wav 4 -5 -15; <venv>/python mkpost.py
Render: node tools/render/render.js wip/p127/scene.html <frames> 30 1 0 1003 0.75 0 0 1 1080 1920 1 (0.43 s/frame); encode.sh <frames> mix.wav <mp4> 33.41 30
