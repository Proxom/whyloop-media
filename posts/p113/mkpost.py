import json
caption = ("What Keeps a Binder Clip Shut? 📎\nGuess: a hidden spring, or no spring at all? 👇\nSend this to someone with a messy desk\n"
           "Follow @whyloop.hq for a new machine every day\n#howitworks #office #engineering #mechanism #physics")
first = """Answer: the whole black body is the spring 🖤

A binder clip is one strip of spring steel bent into a triangle. The two sides are bent so they press toward each other, and that squeeze is what holds the paper. The rolled edges at the jaws stop the steel edges cutting the paper, and they also hold the two wire handles.

1. Raise the handles. Their wires rest on the back corners of the clip.
2. Squeeze the handle ends together. Each handle is a lever: it pivots on the back corner and pries its jaw outward, bending the steel. The jaws open.
3. Let go with paper inside, and the steel springs back and clamps the paper.
4. Fold the handles down. The steel is still bent around the paper, so it keeps squeezing. The handles were only there to open it.

(Simplified 3D model, not to scale; the bending of the steel is shown as each side turning at its back corner.)

Sources:
Wikipedia, Binder clip (a strip of spring steel bent into an isosceles triangle with loops at the apex; the loops hold the two wire handles used to open the clip; the handles can be folded down once the clip is attached): https://en.wikipedia.org/wiki/Binder_clip
US Patent 1,139,627, Louis E. Baltzley, Paper-binding clip (handles operate as levers with the back or the edges between the back and the sides as fulcrums, to spread the sides against the tension of the metal): https://patents.google.com/patent/US1139627A/en
US Patent 7,120,969, Binder clip (side panels spring-biased toward one another form the jaws; forcing the handles toward one another opens the jaws; clip body made of spring steel): https://patents.google.com/patent/US7120969B2/en"""
alt = ("3D animation of a black binder clip on a stack of white paper, with a voiceover. Under the question What keeps it shut? the silver wire handles are squeezed and the clip snaps shut on the paper, "
       "with a red circle on the jaws. Then the view pulls back to the stack of paper with the clip on its top edge, the paper seated deep inside the jaws. "
       "1, the body is a steel spring: labels show the Spring steel body, the Jaws and the Paper, and green arrows show the sides pressing the jaws together. "
       "2, the handles are levers: a label marks the Handle (lever) and a yellow ring marks the Pivot on the back corner; arrows squeeze the handle ends together, labelled Squeeze the handles, and the jaws pry open, labelled Jaws pry open. "
       "3, let go: it snaps shut. Arrows show the handles spring back out, labelled Let go, and the jaws snap back onto the paper with a burst, green rings mark the jaws, labelled Snap: clamped. "
       "4, fold the handles: still shut. Arrows fold both handles down along the paper, and the green rings stay on the jaws, labelled Still clamped. "
       "The payoff reads The steel is the spring, handles just open it, a follow line appears and the video loops.")
on = ['INSIDE IT', 'WHAT KEEPS IT', 'SHUT?', 'THE BODY IS A STEEL SPRING', 'SPRING STEEL BODY', 'JAWS', 'PAPER', 'THE HANDLES ARE LEVERS', 'HANDLE (LEVER)', 'PIVOT', 'SQUEEZE THE HANDLES', 'JAWS PRY OPEN',
      'LET GO: IT SNAPS SHUT', 'LET GO', 'SNAP: CLAMPED', 'FOLD THE HANDLES: STILL SHUT', 'STILL CLAMPED', 'THE STEEL IS THE SPRING', 'HANDLES JUST OPEN IT', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p113', track='A', group='E', slot='2026-12-12T17:00 Europe/London', topicKey='binder clip',
  topicKeyLine='topic key: binder clip (synonyms: bulldog clip, foldback clip, paper clamp; spring-steel body + wire lever handles) - not in learnings/topics-used.md (checked 98 rows incl. not-published + in-progress lists; nearest: p046 door handle torque = lever arm on a door, p065 mousetrap = spring trap, other objects)',
  outlier='scorecard 7 Dec rule 1 (everyday hand-held object + what holds it; moving first frame); our own model, script, words and sound',
  topic='Binder clip: the triangular spring-steel body squeezes the jaws together; the wire handles act as levers on the back corners to pry the jaws open; released, the steel clamps the paper; folding the handles down leaves the spring clamping.',
  hook='WHAT KEEPS IT / SHUT?', title='What Keeps a Binder Clip Shut? 📎',
  principle='A strip of spring steel bent into a triangle with its sides pre-stressed toward each other clamps the jaws; wire handles held in the jaw loops bear on the back edges as fulcrums, so squeezing their ends spreads the jaws against the spring; the clamping force comes from the deformed body, not the handles.',
  tests='TEST D (send line in the caption): Reel 2 of 3',
  caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://en.wikipedia.org/wiki/Binder_clip', 'https://patents.google.com/patent/US1139627A/en', 'https://patents.google.com/patent/US7120969B2/en'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
