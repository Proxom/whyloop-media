# p129 automatic watch "NO BATTERY. / WHO WINDS IT?" - track A (Kokoro af_heart 1.2) - group E - slot 31 Dec 2026 17:00 (run ig-kind-gates-1010-29dec)
Done: VO, kin.py (KIN PASS), scene.html, audio (I -15.0, TP -2.9, HP4k gap 20.7), post texts (spell OK).
HARD GATE (final v2) PASS; fresh review v1: clarity YES, visual 4.3; one fix pass done (no re-score).
Rebuild: <venv>/python vo.py <ttsdir> vo; <venv>/python kin.py; <venv>/python audio.py; bash master_p129.sh vo_stem.wav bed_stem.wav mix.wav 4 -5 -15; <venv>/python mkpost.py
Render: node tools/render/render.js posts/p129/scene.html <frames> 30 1 0 948 0.75 0 0 1 1080 1920 1 (0.46 s/frame); encode.sh <frames> mix.wav <mp4> 31.6 30
Status: SCHEDULED 31 Dec 2026 17:00 (media/p129, Metricool 491833494 PENDING).
