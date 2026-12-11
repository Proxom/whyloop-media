import json
caption = ("Why Does a Caulk Gun Only Push Forward? 🔧\nGuess: teeth on the rod, or something else? 👇\nSend this to someone who fixes things at home\n"
           "Follow @whyloop.hq for a new machine every day\n#howitworks #diy #engineering #mechanism #tools")
first = """Answer: a tipped metal plate that bites the rod 🪚

On a smooth-rod caulk gun, the rod passes through a hole in a flat steel plate (the gripping plate). The hole is a little wider than the rod.

1. Squeeze the trigger. Its top pushes the bottom of the plate forward, so the plate tips.
2. Tipped, the hole's edges catch the rod: across the rod, the tipped hole is no wider than the rod itself. The plate grips the rod and drags it forward, and the rod pushes the caulk out.
3. Let go. A spring pushes the plate back upright, the grip lets go, and the plate slides back along the rod on its own.
4. A second plate at the back (the release plate) sits tipped the other way. The rod can slide forward through it, but if the caulk pushes the rod back, it tips further and bites. Press it to pull the rod back and change the tube.

(Simplified 3D model, cut in half: the gap between the hole and the rod is exaggerated so you can see it. In the model the hole is 10 mm, the rod 8 mm and the plate 2.5 mm thick, so it bites at about 25 degrees. Real guns differ by brand; some use a toothed rod and a pawl instead.)

Sources:
US Patent 6,176,398 (the trigger cants the gripping plate until it grips the piston rod and urges it forward; on release the plate returns upright; a release plate at the rear becomes canted and engages the rod to prevent retraction; the user depresses it to free the rod): https://patents.google.com/patent/US6176398B1/en
US Patent 2,784,603 (pulling the hand lever tilts the clutch plate (a plate with a hole) on the rod from a perpendicular, disengaged position into a position where it grips the rod; a coil spring returns the plate and it releases the rod; holding means stop the rod moving back under the back pressure of the compound): https://patents.google.com/patent/US2784603A/en"""
alt = ("3D animation of a blue caulk gun with a white caulk tube, with a voiceover. Under the question Why only forward? the trigger is squeezed, a metal plate on the rod tips and the rod jumps forward, "
       "with a red circle around the plate. Then the whole gun is shown, labelled Caulk gun, and the side of the handle fades away to show it cut in half. "
       "1, squeeze: the plate tips. Close up, the rod passes through the hole in a steel plate; bars compare Hole 10 mm with Rod 8 mm. The trigger's top pushes the bottom of the plate, it tips, "
       "and the hole bar shrinks to 8 mm and turns green; green rings mark where the hole edges touch the rod, labelled Bites. "
       "2, tipped, it grabs the rod: the trigger squeezes further and the tipped plate drags the rod forward; a yellow band painted on the rod moves away from a dashed line, labelled Rod plus 8 mm. "
       "3, let go: a spring resets it. The spring between the plate and the tube glows, the plate stands upright and slides back alone, labelled Plate slides back, while the yellow band stays on its dashed line, labelled Rod stays put. "
       "4, a back plate blocks it: a second plate behind the handle sits tipped the other way, and an arrow labelled Caulk pushes back pushes on the rod. A thumb arrow labelled Push it upright stands the back plate up, and the rod slides back a little, labelled Upright: it slides. Let go, the back plate tips again, green rings show it biting the rod, and the band stops on a green dashed line, labelled Tipped again: stuck. "
       "The payoff reads A tipped plate bites, one way only, the trigger squeezes again, a follow line appears and the video loops.")
on = ['INSIDE IT', 'WHY ONLY', 'FORWARD?', 'SQUEEZE: THE PLATE TIPS', 'PLATE', 'ROD', 'HOLE 10.0 MM', 'HOLE 8.0 MM', 'ROD 8 MM', 'BITES!', 'TIPPED, IT GRABS THE ROD', 'TRIGGER', 'ROD +8 MM',
      'LET GO: A SPRING RESETS IT', 'SPRING', 'ROD STAYS PUT', 'A BACK PLATE BLOCKS IT', 'BACK PLATE', 'CAULK PUSHES BACK', 'PUSH IT UPRIGHT', 'UPRIGHT: IT SLIDES', 'TIPPED AGAIN: STUCK', 'CAULK GUN', 'PLATE SLIDES BACK', 'A TIPPED PLATE BITES', 'ONE WAY ONLY', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p111', track='A', group='E', slot='2026-12-13T17:00 Europe/London', topicKey='caulk gun',
  topicKeyLine='topic key: caulk gun (synonyms: caulking gun, sealant gun, silicone gun, drip-less gun, gripping plate / friction plate drive) - not in learnings/topics-used.md (checked 98 rows incl. not-published + in-progress lists; nearest: p034 ratchet winch and p048 ratchet wrench use toothed pawls, a different mechanism)',
  outlier='scorecard 7 Dec rule 1 (hand tool + why only one way; moving first frame); our own model, script, words and sound',
  topic='Smooth-rod caulk gun: the trigger tips the gripping plate until the hole edges bind on the rod, then drags it forward; a spring returns the plate upright so it slides back; a rear release plate tipped the other way stops the rod going back.',
  hook='WHY ONLY / FORWARD?', title='Why Does a Caulk Gun Only Push Forward? 🔧',
  principle='A plate with a hole slightly larger than the rod binds when canted: the opening across the rod, D cos(th) - t sin(th), falls to the rod diameter (10 mm hole, 8 mm rod, 2.5 mm plate: 25.1 deg), so the trigger-driven plate grips and advances the rod; the spring-returned plate releases; the rear plate canted the other way self-locks against back pressure.',
  tests='TEST D (send line in the caption): Reel 2 of 3; TEST E (number comparison bar, from the 9 Dec lesson): 2nd use',
  caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://patents.google.com/patent/US6176398B1/en', 'https://patents.google.com/patent/US2784603A/en'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
