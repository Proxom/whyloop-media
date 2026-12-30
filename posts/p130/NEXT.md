# p130 truck spring brake "THE AIR RUNS OUT. / WHY DO BRAKES GO ON?" - track A (Kokoro af_heart 1.2) - group V - slot 1 Jan 2027 17:00 (run ig-kind-gates-1010-30dec)
Done: VO, kin.py (KIN PASS), scene.html (previews checked), audio (I -15.1, TP -3.1, HP4k gap 20.2), post texts (spell OK, first comment 1,719 chars).
HARD GATE (final) PASS; fresh review v1: clarity YES, visual 4.7; one fix pass done (no re-score).
Status: SCHEDULED 1 Jan 2027 17:00 (media/p130, Metricool 493881728 PENDING).
Rebuild: <venv>/python vo.py <ttsdir> vo; <venv>/python kin.py; <venv>/python audio.py; bash master_p130.sh vo_stem.wav bed_stem.wav mix.wav 4 -5 -15; <venv>/python mkpost.py
Render: node tools/render/render.js posts/p130/scene.html <frames> 30 1 0 985 0.75 0 0 1 1080 1920 1 (0.53 s/frame); encode.sh <frames> mix.wav <mp4> 32.82 30
