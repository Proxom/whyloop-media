# p127 side-release buckle "IT CLICKS IN. / WHY NOT OUT?" - track A (Kokoro af_heart 1.2) - group E - slot 29 Dec 2026 17:00 (run ig-kind-gates-1010-27dec)
Done: VO, kin.py (KIN PASS), scene.html (previews checked), audio (I -15.0, TP -3.1, HP4k gap 20.1), post texts (spell OK).
HARD GATE (final v2): 1080x1920 30 fps H.264 High yuv420p, AAC 48 kHz, 33.41 s, -15.1 LUFS, TP -2.8, HP4k gap 20.1 dB, first/last luma 79.0/75.6, KIN PASS, safe zones checked, spelling OK, sources 3.
Fresh review (v1): clarity YES (first round), visual 4.8 (5/5/5/4/5/5). Notes: 'edge' never labelled, arm colour switched grey mid-explanation, pull close-up cropped the left hook, unlabelled green arrow, squeeze arrows stayed on the housing after the hooks left, arms stayed bent outside, plug slid out without a cause, 'drawn bigger' text vs same size.
ONE fix pass (rule: score ~5 -> fix once, no re-score): all of the above except materials/lighting (kit-level).
Rebuild: <venv>/python vo.py <ttsdir> vo; <venv>/python kin.py; <venv>/python audio.py; bash master_p127.sh vo_stem.wav bed_stem.wav mix.wav 4 -5 -15; <venv>/python mkpost.py
Render: node tools/render/render.js posts/p127/scene.html <frames> 30 1 0 1003 0.75 0 0 1 1080 1920 1 (0.43 s/frame); encode.sh <frames> mix.wav <mp4> 33.41 30
Status: SCHEDULED 29 Dec 2026 17:00 (media/p127, Metricool 488002253 PENDING).
