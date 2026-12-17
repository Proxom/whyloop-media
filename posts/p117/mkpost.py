import json
caption = ("Why Do Locking Pliers Stay Locked? 🔧\nGuess: a ratchet, a spring, or the grip itself? 👇\nSend this to someone who never lets go of their locking pliers\n"
           "Follow @whyloop.hq for a new machine every day\n#howitworks #engineering #mechanism #tools #mechanic")
first = """Answer: the grip itself 🔧

Locking pliers are a four-bar linkage: the handle with the screw, the lower handle, the moving jaw, and a short link between the handles.

1. Squeeze the handle, and the link pushes the jaw shut.
2. Watch three pins: where the jaw meets the lower handle, where the link meets the handle, and the tip of the screw. As you squeeze, they come into a straight line. That is the tightest point.
3. Keep squeezing and the middle pin goes just past the line, onto a stop.
4. Now the clamped pipe (and the springy steel of the pliers) push back. But past the line, that push only drives the middle pin harder into the stop. To open, the jaws would first have to get tighter, so they stay shut with no hand on them. This is called over-center locking.
5. To open, the release lever pushes the link back over the line, and a spring pulls the jaw open.

The screw sets how far the jaws close, so you can set the grip for the size of the part.

William Petersen patented the over-center lock in 1924 (the first Vise-Grip locking pliers); the release lever was added in 1957.

(Simplified 3D model, slowed down; the middle pin goes 3.5 mm past the line here, drawn a little bigger than on most real pliers. The parts are laid out flat to show the linkage: real pliers have a channel-shaped handle around the link, and layouts vary.)

Sources:
Wikipedia, Locking pliers (over-center: past the tightest point the jaws release slightly, so to open they must be tightened): https://en.wikipedia.org/wiki/Locking_pliers
Popular Mechanics, How to Use Locking Pliers (a four-bar linkage): https://www.popularmechanics.com/home/a41833498/locking-pliers
Alloy Artifacts, Petersen Manufacturing (1924 patent: a strut moves past its center to lock; release lever from 1957): http://alloy-artifacts.org/petersen-mfg.html
US 1,489,458, W. Petersen, 1924 (a spring opens the jaw): https://patents.google.com/patent/US1489458A/en
CA 2321087, Locking pliers wrench (the release lever forces it back over center): https://patentimages.storage.googleapis.com/f3/56/e2/a9a7e99ba86dc2/CA2321087A1.pdf"""
alt = ("3D animation of locking pliers with a red grip lying on a wooden workbench, clamped on a short copper pipe, with a voiceover. Under the question Why does it stay locked? an arrow squeezes the handle, the pliers snap shut, a red circle marks the middle pin, the hand lets go, labelled Hands off, and a tug does not open them. "
       "1, squeeze the handle: labels show Jaw, Handle, Link and Screw; the link pushes the jaw closed on the pipe. "
       "2, the middle pin goes past the line: three pins are marked with dots and a dashed line; as the handle closes they come into line, labelled In line = tightest, then the middle pin snaps just past the line onto a stop pin, labelled Stop, Past and Just past the line. "
       "3, the grip pushes it shut: orange arrows labelled Pipe pushes show the pipe pushing back on the jaw and up the handle, and an arrow pushes the middle pin further past the line, against the stop, labelled It only pushes it harder; a pull on the handle, labelled Pull open, moves the middle pin back toward the line and the jaw squeezes harder, labelled Tighter! and It must get tighter first, then it settles back. "
       "The payoff reads The grip holds it shut, to open: push it back; an arrow presses the yellow release lever, the card says Release lever pushes it back over the line, the jaw springs open, a follow line appears and the video loops.")
on = ['INSIDE IT', 'WHY DOES IT', 'STAY LOCKED?', 'HANDS OFF', 'SQUEEZE THE HANDLE', 'JAW', 'HANDLE', 'LINK', 'SCREW', 'THE JAW CLOSES ON THE PIPE', 'MIDDLE PIN GOES PAST THE LINE', '3 PINS', 'IN LINE = TIGHTEST', 'STOP',
      'JUST PAST THE LINE', 'PAST', 'THE GRIP PUSHES IT SHUT', 'PIPE PUSHES', 'IT ONLY PUSHES IT HARDER', 'PULL OPEN', 'TIGHTER!', 'IT MUST GET TIGHTER FIRST', 'THE GRIP HOLDS IT SHUT', 'TO OPEN: PUSH IT BACK',
      'RELEASE LEVER PUSHES IT', 'BACK OVER THE LINE', 'RELEASE LEVER', 'THE SPRING OPENS THE JAW', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p117', track='A', group='E', slot='2026-12-19T17:00 Europe/London', topicKey='locking pliers',
  topicKeyLine='topic key: locking pliers (synonyms: Vise-Grip, mole grips, vise grips, over-center / toggle clamp) - not in learnings/topics-used.md (checked 105 lines incl. not-published + in-progress lists; nearest: p061 bike quick release (over-the-top cam, never published), p113 binder clip (spring), p058 handbrake (ratchet) = different objects and mechanisms)',
  outlier='scorecard 14 Dec rule 1 (held tool + why does it lock); our own model, script, words and sound',
  topic='Locking pliers: a four-bar linkage; squeezing brings three pins (jaw-handle, handle-link, link-screw) into line (tightest), then just past it onto a stop; the clamping reaction then pushes the middle pin harder into the stop, so opening would first need more clamping: over-center lock. The release lever pushes it back over the line; a spring opens the jaw.',
  hook='WHY DOES IT / STAY LOCKED?', title='Why Do Locking Pliers Stay Locked? 🔧',
  principle='Over-center toggle: the jaw-handle pin, the handle-link pin and the screw-tip pin pass through collinear (maximum clamp) to slightly past it against a stop, so the compressive clamping reaction produces a moment that holds the linkage against the stop.',
  tests='none (E after the 18 Dec V)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://en.wikipedia.org/wiki/Locking_pliers', 'https://www.popularmechanics.com/home/a41833498/locking-pliers', 'http://alloy-artifacts.org/petersen-mfg.html', 'https://patents.google.com/patent/US1489458A/en', 'https://patentimages.storage.googleapis.com/f3/56/e2/a9a7e99ba86dc2/CA2321087A1.pdf'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
