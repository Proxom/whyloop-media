import json
caption = ("Can the Rope Get Out of a Carabiner? 🧗\nGuess: yes or no? 👇\nSend this to a friend who climbs\n"
           "Follow @whyloop.hq for a new machine every day\n#climbing #howitworks #engineering #mechanism #carabiner")
first = """Answer: no. The gate only opens inward 🔒

A carabiner's gate is hinged at one end. Push a rope against it from the outside and the gate swings in, into the carabiner, so the rope can slip past its tip. Then a spring inside the gate (a small pin and spring) pushes it back, and it snaps shut against the nose.

Now pull the rope back out: it pushes on the gate from the inside, outward. But the closed gate rests against the nose, so it can't swing out. The harder you pull, the harder the gate presses on the nose. The only way to open it is to push it in from the outside.

Bonus: the closed gate also makes the carabiner much stronger. Climbing carabiners are typically rated at least 20 kN (about 2,000 kg of force) with the gate closed, but only about 7 kN with the gate open.

(Simplified 3D model, slowed down; the front of the rope is cut away so you see it end-on, and the gate is given a little play so you can see it hit the nose; a real gate sits right against it. Real noses often use a keylock or a notch shape. And a rope can still get out if something presses the gate open from the outside, which is why climbers use locking carabiners at the most important points.)

Sources:
Wikipedia, Carabiner (a metal loop with a spring-loaded gate; solid gates have separate pin and spring mechanisms; keylock nose; at least 20 kN gate closed and 7 kN gate open): https://en.wikipedia.org/wiki/Carabiner
Fire Engineering, Consider the Carabiner (the keeper opens inward and is spring-loaded so that it snaps shut, which prevents the rope from losing its hold): https://www.fireengineering.com/firefighting/consider-the-carabiner/
Climbing, How to Choose the Best Carabiner (the gate is the spring-loaded pivoting piece that swings shut against the nose; the nose is where the gate latches while closed): https://www.climbing.com/gear/which-carabiner-to-buy-history-types-safety-ratings
Petzl, Examples of dangerous carabiner loading (the gate can come open if the rock, the rope or equipment presses on it in the direction of opening; gate open is only about 30% of the major axis strength): https://www.petzl.com/US/en/Sport/Examples-of-dangerous-carabiner-loading-"""
alt = ("3D animation of a blue climbing carabiner hanging upright from a white sling, seen from the front, with a red rope and a voiceover. The front of the rope is cut away, so the rope shows as a red and white circle passing through the carabiner, with the rest of it rising behind. "
       "Under the question Can the rope get out? the rope is pushed against the silver gate, the gate swings in and snaps shut behind the rope, with a red circle on the gate. "
       "1, push: the gate swings in. The parts are labelled Rope (cut view), Gate, Nose and Hinge; the rope presses on the gate from outside, the gate swings inward on its hinge at the bottom, "
       "and a close-up bubble labelled Spring inside shows a small spring and pin in the end of the gate being squeezed. "
       "2, a spring snaps it shut: once the rope slips past the tip, the gate swings back in slow motion and clicks shut against the nose, labelled Click: shut. "
       "3, pull: the nose blocks it. An arrow drags the rope against the inside of the gate; the gate swings out a little and stops against the lip of the nose, and the carabiner jolts. This happens three times. A red arrow labelled Pushes out points outward through the gate, the nose glows green, labelled Gate hits the nose, and a red crossed-out arrow shows the gate cannot swing out. "
       "The payoff reads Opens only inward, the rope can't get out, the view pulls back, a follow line appears and the video loops.")
on = ['INSIDE IT', 'CAN THE ROPE', 'GET OUT?', 'PUSH: THE GATE SWINGS IN', 'ROPE (CUT VIEW)', 'GATE', 'NOSE', 'HINGE', 'SPRING INSIDE', 'A SPRING SNAPS IT SHUT', 'CLICK: SHUT',
      'PULL: THE NOSE BLOCKS IT', 'PUSHES OUT', 'GATE HITS THE NOSE', 'OPENS ONLY INWARD', "THE ROPE CAN'T GET OUT", 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p108', track='A', group='E', slot='2026-12-15T17:00 Europe/London', version='v2 (13 Dec 2026, rebuilt once from the 9 Dec reviewer list)', topicKey='carabiner gate',
  topicKeyLine='topic key: carabiner gate (synonyms: carabiner, karabiner, snap link, climbing clip, spring gate hook) - not in learnings/topics-used.md (re-checked 13 Dec: 101 rows, still not used; checked 97 rows incl. not-published + in-progress lists; p067 gate latch is a garden-gate gravity latch, unrelated)',
  outlier='scorecard 7 Dec rule 1: handheld object + one-way / lock question, moving first frame; our own model, script, words and sound',
  topic='Carabiner: the spring-loaded gate swings only inward; a rope pushed from outside opens it and the spring snaps it shut; pulled from inside, the gate rests against the nose and cannot swing out.',
  hook='CAN THE ROPE / GET OUT?', title='Can the Rope Get Out of a Carabiner? 🧗',
  principle='The gate is hinged at one end and closes against the nose; it can rotate only inward, so a load from inside presses it onto the nose (blocked) while a push from outside opens it; a spring-loaded pin in the gate returns it to closed.',
  tests='TEST D (send line in the caption): Reel 1 of 3; TEST C not used (hook is a direct question)',
  caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://en.wikipedia.org/wiki/Carabiner', 'https://www.fireengineering.com/firefighting/consider-the-carabiner/',
           'https://www.climbing.com/gear/which-carabiner-to-buy-history-types-safety-ratings', 'https://www.petzl.com/US/en/Sport/Examples-of-dangerous-carabiner-loading-',
           'https://blog.weighmyrack.com/gate-types-for-non-locking-carabiners'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
