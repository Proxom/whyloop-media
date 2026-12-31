import json, re
caption = ("Why Does a Soda Can Tab Push the Lid IN? 🥤\nGuess: a spring, a magnet, or a lever? 👇\nSend this to someone who opens a can every day\n"
           "Follow @whyloop.hq for a new machine every day\n#sodacan #howitworks #engineering #mechanism #design")
first = """Answer: a lever 🥤

The "stay-on tab" of a drink can opens it without coming off:

1. The tab is riveted to the lid. The rivet is formed from the lid itself.
2. Around the opening, the lid has a score line: a thin groove where the metal is weaker.
3. Lift the tail: the tab works as a lever, and its nose presses down on the lid next to the groove.
4. The metal cracks along the groove. (Fun detail: at the very first moment, the nose presses on the flap while the tab pulls up on the rivet, and that starts the crack next to the rivet.)
5. Keep lifting: the tab pivots near the rivet, and the nose pushes the flap down, into the can.
6. One short part of the outline has no groove. It stays as a hinge, so the flap folds under and stays on the can.

Tail up, nose down: the flap folds in.

Why: older pull-tabs came off completely and ended up on the ground. The stay-on tab, launched in 1975, stays on the can.

(Simplified 3D cut view, drawn thicker: real lids are much thinner, and designs differ between cans.)

Sources:
Wikipedia, Drink can (the tab is a lever that pushes down a scored part of the lid, which folds underneath; the metal at the end of the crack acts as a hinge; integral rivet formed in the lid; Sta-Tab by Daniel F. Cudzik of Reynolds Metals, launched in 1975): https://en.wikipedia.org/wiki/Drink_can
US 3967752 A, Easy-open wall (Reynolds Metals; lifting the rear of the tab pushes its front against the panel; the score first ruptures next to the rivet; then the tab pivots near the rivet and swings the panel down about an integral hinge): https://patents.google.com/patent/US3967752A/en"""
alt = ("3D animation with a voiceover. A blue drink can with a plain white band, seen from above at an angle, under the question Pull the tab up, why does it go in? A red circle marks the tab's tail; the tail lifts, and with a crack the opening in the lid swings down into the can: the lid goes in. "
       "Then a cut view of the can top, drawn thicker, with the cut faces in red and dark soda below: 1, labels show the tab and the rivet that holds it in the middle, and yellow rings mark a thin groove around the opening. "
       "2, the tab glows blue; a yellow pivot dot sits near the rivet, with a dashed white line to the tail and a yellow one to the nose; an arrow lifts the tail and an arrow pushes the nose down: tail up equals nose down. "
       "3, crack: an orange line runs along the groove, it tears here. 4, the tab tilts up and its nose pushes the orange flap down into the can, pushed into the can. 5, a ring marks the one short part with no groove, the hinge, and the flap stays on. "
       "The payoff card reads Tail up, nose down. The flap folds in, while a fresh can opens again. A closed can returns, a follow line appears and the video loops.")
on = ['INSIDE IT', 'PULL THE TAB UP.', 'WHY DOES IT GO IN?', 'CRACK!', 'THE LID GOES IN', 'CUT VIEW, DRAWN THICKER', 'TAB', 'RIVET', 'THIN GROOVE', 'PIVOT', 'TAIL', 'NOSE',
      'TAIL UP = NOSE DOWN', 'IT TEARS HERE', 'FLAP', 'PUSHED INTO THE CAN', 'NO GROOVE: HINGE', 'IT STAYS ON', 'TAIL UP, NOSE DOWN.', 'THE FLAP FOLDS IN.',
      'A TAB ON A RIVET', "IT'S A LEVER", 'THE GROOVE TEARS', 'THE FLAP FOLDS IN', 'THE HINGE HOLDS IT', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
src = ['https://en.wikipedia.org/wiki/Drink_can', 'https://patents.google.com/patent/US3967752A/en']
P = dict(id='p131', track='A', group='E', slot='2027-01-02T17:00 Europe/London', topicKey='can tab',
  topicKeyLine='topic key: can tab (synonyms: stay-on tab, Sta-Tab, ring pull, pull tab, pop tab, soda can opener, easy-open end) - not in learnings/topics-used.md (checked 119 rows incl. not-published + in-progress lists: 0 rows for can tab / pull tab / drink can; nearest: p080 can opener (a separate tool with cutting and traction wheels, different mechanism), p046 door handle torque (lever arm idea, different object))',
  outlier='scorecard rules 1+2 (E turn; object touched every day + why does it go in question); our own model, script, words and sound',
  topic='Soda can stay-on tab: the tab is a lever riveted to the lid; lifting the tail pushes the nose down on the lid next to the score line; the metal tears along the thin groove and the nose pushes the flap into the can; an unscored short part stays as a hinge, so the flap stays on.',
  hook='PULL THE TAB UP. / WHY DOES IT GO IN?', title='Why Does a Soda Can Tab Push the Lid IN? 🥤',
  principle='Section along the tab axis: tab body pivots about its hinge line at x=1.5 (bottom face, 1.0 mm above the lid, drawn bigger), tail at -17, nose at 9.5; flap 1.5..21 hinged at (1.5,-0.3). Every frame (120 Hz): flap angle = smallest angle >= previous with the nose clear (shapely bisection); contact at 7.88 deg, tab max 60 deg -> flap 56.8 deg. 3D check: no point of the tab bottom goes below the lid outside the opening (flap 10.8 mm wide at the hinge, tab nose 9.8 mm).',
  tests='none (E after p128 V / p129 E / p130 V; max 3 in a row kept)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo, sources=src)
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
