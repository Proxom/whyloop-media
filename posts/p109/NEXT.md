# p109 desk hole punch "HOW DOES IT CUT / A PERFECT CIRCLE?" - track A (Kokoro af_heart) - group E - SCHEDULED 14 Dec 2026 17:00 (Metricool 465041553, run ig-kind-gates-lqso3s-1010-12dec; v1 built 9 Dec)
topic key: hole punch (paper punch, punch and die, chad) - not in the registry. Facts verified (post.json sources: Wikipedia Hole punch + Punching, US 2007/0044618 A1, Univ. Manchester structural concepts PDF).
Built: kin.py (lever 7 deg, pin stroke 7.5 mm, spring 8-15.5 mm, chad pushed out then falls), scene.html (half section, red cut faces, housing fades), vo.py, audio.py (-15.1 LUFS, -3.1 dBTP, HP4k gap 20.3 dB), mkpost.py.
HARD GATE technical PASS. Fresh review (9 Dec 10:41): clarity NO, visual 4 -> NOT scheduled (rule B).
Reviewer: the real 0.05 mm gap is invisible, so "two edges slide past" is never shown; the back half-cylinder of the die/guide holes reads as more pin below the paper; press and release look alike in the wide shot;
only ~1 s of outside view; labels collide in step 3 (CLEAN ROUND HOLE / SPRING PUSHES IT UP); SNIP burst crosses the gap label; old chads intersect in the tray.
If retried: exaggerated gap (labelled not to scale), die drawn as a separate coloured plate with a visible top rim, no back half-cylinder in pin colour, bigger lever travel in a wider shot, 1.5 s exterior first.
Media: wip/p109/punch_reel_v1.mp4 + punch_cover_v1.jpg (reference only).

## v2 (12 Dec 10:10 run ig-kind-gates-lqso3s-1010-12dec): rebuilt once from the 9 Dec reviewer list (11 Dec lesson)
Changes: gap exaggerated (hole r 3.9 vs pin r 3.0, label TINY GAP (DRAWN BIGGER); first comment already says the gap is drawn bigger), paper stack 1.2 mm (gap 0.9 < stack, kin assert), hole plate = separate brass part (own hatched cut face, dark inner wall, bright rim) instead of a grey/red slab,
pivot moved to a hinge post at x -45 (lever 7 -> 9.6 deg, more handle travel), exterior 2.4-3.9 s (1.5 s) with opaque housing + press arrow on the grip, flat non-overlapping old chads, step 3 labels no longer collide, LET GO arrow up on the handle (press vs release distinct).
v2 fresh review (12 Dec ~10:25): visual 5 (6/5/6/5/5/3), clarity YES -> rule B band 5: ONE fix pass, no re-score:
  (1) payoff now SHOWN: after the spring return the sheet is pulled out through the slot (white arrow; pin is up above the guide plate, no contact) and the camera looks down on the clean round hole (CLEAN ROUND HOLE);
  (2) VO line 2 reordered so the spoken "Snip!" lands on the cut (shear 8.55-12.4 s, snip 9.78 s, spoken Snip ~9.74-10.08 s);
  (3) no blue tint on the pin (looked like a material swap / glitch at 0.5 s), paper hole walls darker grey so the hole reads as a hole.
Not fixed (noted): flat lighting/materials (kit-level), red cut faces loud, exterior is a plain box.
Render: node tools/render/render.js wip/p109/scene.html <frames> 30 1 0 660 0.75 0 0 1 1080 1920 1 (~0.47 s/frame, ~5.5 min); encode.sh <frames> wip/p109/mix.wav media/p109/punch_reel_v2.mp4 22.0 30; cover = 1.0 s frame.
TTS now: vo.py <ttsdir with kokoro-v1.0.int8.onnx + voices-v1.0.bin> vo
