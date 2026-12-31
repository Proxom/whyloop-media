# p131 soda can stay-on tab "PULL THE TAB UP. / WHY DOES IT GO IN?" - track A (Kokoro af_heart 1.2) - group E - slot 2 Jan 2027 17:00 (run ig-kind-gates-1010-31dec)
Done: VO, kin.py (KIN PASS: nose/flap overlap max 1e-6 mm2, moving/fixed 0; contact 7.88 deg, tab max 72 -> flap 71), scene.html (previews checked), audio (I -15.0, TP -3.1, HP4k gap 20.7), post texts (spell OK, first comment 1,614 chars).
Left: final render -> HARD GATE -> fresh review -> schedule.
Rebuild: <venv>/python vo.py <ttsdir> vo; <venv>/python kin.py; <venv>/python audio.py; bash master_p131.sh vo_stem.wav bed_stem.wav mix.wav 4 -5 -15; <venv>/python mkpost.py
Render: node tools/render/render.js wip/p131/scene.html <frames> 30 1 0 770 0.75 0 0 1 1080 1920 1; encode.sh <frames> mix.wav <mp4> 25.66 30
