# p128 steering lock "KEY OUT. / WHY WON'T IT TURN?" - track A (Kokoro af_heart 1.2) - group V - slot 30 Dec 2026 17:00 (run ig-kind-gates-1009-28dec)
Done: VO, kin.py (KIN PASS), scene.html (previews checked), audio (I -15.1, TP -3.1, HP4k gap 19.8), post texts (spell OK).
HARD GATE (final v2) PASS; fresh review v1: clarity YES, visual 4.7; one fix pass done (no re-score).
Rebuild: <venv>/python vo.py <ttsdir> vo; <venv>/python kin.py; <venv>/python audio.py; bash master_p128.sh vo_stem.wav bed_stem.wav mix.wav 4 -5 -15; <venv>/python mkpost.py
Render: node tools/render/render.js posts/p128/scene.html <frames> 30 1 0 977 0.75 0 0 1 1080 1920 1 (0.35-0.44 s/frame); encode.sh <frames> mix.wav <mp4> 32.57 30
Status: SCHEDULED 30 Dec 2026 17:00 (media/p128, Metricool 489732162 PENDING).
