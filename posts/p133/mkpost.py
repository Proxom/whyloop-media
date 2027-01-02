import json, re
caption = ("Why Does a Self-Inking Stamp Flip Over? 📄\nGuess: a magnet, a motor, or a curved track? 👇\nSend this to someone who stamps papers all day\n"
           "Follow @whyloop.hq for a new machine every day\n#stamp #howitworks #engineering #mechanism #office")
first = """Answer: a curved track 📄

A self-inking stamp turns its rubber over every time you press it:

1. At rest, the rubber faces up, pressed against the ink pad at the top of the stamp.
2. The rubber plate turns on an axle. The legs of the handle carry that axle, and it slides straight down a slot in the frame.
3. A peg on the plate rides in a curved track in the frame. As the axle goes down, the track swings the peg around, so the plate makes a half turn (180 degrees).
4. At the bottom, the rubber faces down and presses its ink onto the paper.
5. Let go: a spring pushes the handle back up, and the track turns the plate back against the ink pad, ready for the next print.

Going down turns it over: ink on top, print below.

(Simplified 3D cut view, slowed down. Designs differ: some stamps turn the plate with a curved guide or cam like this one, others with a small toothed part that rolls along a fixed toothed stop.)

Sources:
US 7124684 B1, Ink pad holder for self-inking stamp (the printing plate is held against the ink pad by springs; the turning pivot in the ends of the handle's legs passes through a vertical channel in the frame; pushing the handle flips the stamp 180 degrees to face the paper): https://patents.google.com/patent/US7124684B1/en
US 6994025 B1, Self-inking hand stamp (the stamp is moved down and swiveled 180 degrees at the same time; pins in a vertical guide slot; control cams on the side walls reverse it; a pressure spring returns the handle to the inking position): https://patents.google.com/patent/US6994025B1/en
EP 0438067 A2, Self inking hand stamp (the axle slides down along curved slots, which brings the die through a half turn so it prints through the open bottom): https://patents.google.com/patent/EP0438067A2/en"""
alt = ("3D animation with a voiceover. A black self-inking stamp with a see-through blue frame stands on white paper, under the question Ink pad on top, how does it print? A red circle marks the ink pad, glowing pink inside the top of the frame. "
       "The handle is pressed: thunk. The stamp lifts, and a red APPROVED print is on the paper under it: but it prints below. "
       "Then a cut view, with the cut faces in red: 1, the ink pad at the top and the red rubber under it, facing up. "
       "2, the handle glows blue, labeled handle carries the axle; two slots in the frame's end wall: a straight slot with the axle, marked straight down, and a curved track with a yellow peg. "
       "3, slowed down: as the axle slides down, the peg follows the curved track and the plate turns over, going down equals turning. "
       "4, the rubber faces down and hits the paper: thunk, ink on the paper. 5, the spring glows green and pushes the handle back up, and the track turns the plate back onto the ink. "
       "The payoff card reads Going down turns it over. Ink on top, print below, while the stamp prints again. A follow line appears and the video loops.")
on = ['INSIDE IT', 'INK PAD ON TOP.', 'HOW DOES IT PRINT?', 'THUNK!', 'IT PRINTS BELOW', 'CUT VIEW', 'INK PAD', 'RUBBER, FACE UP', 'AXLE', 'STRAIGHT DOWN', 'PEG', 'CURVED TRACK',
      'GOING DOWN = TURNING', 'SLOWED DOWN', 'INK ON THE PAPER', 'RUBBER, FACE DOWN', 'BACK ONTO THE INK', 'RUBBER UP, ON THE INK', 'TWO SLOTS IN THE FRAME', 'THE TRACK TURNS IT',
      'FACE DOWN: PRINT', 'THE SPRING PUSHES BACK', 'GOING DOWN TURNS IT OVER.', 'INK ON TOP, PRINT BELOW.', 'APPROVED', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
src = ['https://patents.google.com/patent/US7124684B1/en', 'https://patents.google.com/patent/US6994025B1/en', 'https://patents.google.com/patent/EP0438067A2/en']
P = dict(id='p133', track='A', group='E', slot='2027-01-04T17:00 Europe/London', topicKey='self-inking stamp',
  topicKeyLine='topic key: self-inking stamp (synonyms: self-inker, rubber stamp, office stamp, pre-inked stamp, date stamp) - not in learnings/topics-used.md (checked 121 rows incl. not-published + in-progress lists: 0 rows for stamp; mechanism: curved guide track / cam slot, not rack and pinion (p020) - the toothed-stop variant is mentioned only in the first comment)',
  outlier='scorecard rules 1+2 (E turn after V; object people press every day + how does it print question); our own model, script, words and sound',
  topic='Self-inking stamp: the rubber plate turns on an axle carried by the handle legs; the axle slides straight down a slot in the frame while a peg on the plate follows a curved track in the frame, so going down turns the plate a half turn from the ink pad (face up) to the paper (face down); a spring returns it.',
  hook='INK PAD ON TOP. / HOW DOES IT PRINT?', title='Why Does a Self-Inking Stamp Flip Over? 📄',
  principle='Side plane: axle slides x=0 from y=25 (rubber on the pad, face y=30) to y=5 (face on the paper y=0), stroke 20 mm; plate angle theta(s) 0->180 (pchip knots, done by s=14, straight end); peg at 10.5 mm from the axle, phase 0 deg; track = peg path. kin.py checks (801 steps): plate/pad overlap 0, plate/walls 0, lowest plate y 0.000 (face flat on the paper only at s=20), track-to-axle-slot wall 2.75 mm, track inside the wall (y 3.7..32.0), transmission angle >= 5.4 deg while turning (first/last 10 deg: plate held by the pad / squared by the straight end).',
  tests='none (E after p132 V; max 3 in a row kept)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo, sources=src)
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
