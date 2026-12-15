import json
caption = ("Why Doesn't a Safety Pin Pop Open? 🧷\nGuess: friction, a hook, or the spring itself? 👇\nSend this to someone who always carries a safety pin\n"
           "Follow @whyloop.hq for a new machine every day\n#howitworks #engineering #mechanism #sewing #physics")
first = """Answer: the spring itself 🧷

A safety pin is one piece of wire. The loop at the bottom is a coil spring, and it always pushes the pin away from the other arm, as if it wants to spring open.

1. To close it, you push the point down toward the other arm and tuck it into the clasp (the little metal hood), under its lip.
2. Let go, and the spring pushes the point up into the hood, against its roof.
3. Now the spring pushes in exactly the direction the roof blocks. Pull the pin up and the roof stops it; try to lift it straight out and the lip is in the way.

So the force that would open the pin is the same force that keeps it shut. To open it, you push the point DOWN first (against the spring), slide it out from under the lip, and then the spring throws it open.

Walter Hunt patented this one-wire design in 1849.

(Simplified 3D model, slowed down; the clasp is shown cut open from above with its lip drawn as a dashed outline, and the gaps are drawn bigger. Real clasps vary in shape.)

Sources:
US Patent 6,281, Walter Hunt, Dress-Pin, 10 Apr 1849 (one piece of wire combining a spring and a clasp or catch, in which catch the point is forced and by its own spring securely retained; detached from the catch, the pin is thrown open by the spring): https://patents.google.com/patent/US6281A/en
Wikipedia, Safety pin (a simple spring mechanism and a clasp that covers the end of the pin; Hunt's clasp covered the point and kept it from opening, and a circular twist at the bend acts as a spring and holds it in place): https://en.wikipedia.org/wiki/Safety_pin
National Inventors Hall of Fame, Walter Hunt (a clasp that covered the point and kept it from opening, and a circular twist at the bend to act as a spring): https://www.invent.org/inductees/walter-hunt
Fermi News, How a safety pin works (the coil keeps pushing the point outward into the hood, so it cannot slide out; to open, press the point down and out): https://news.fermi.ai/academic-success/safety-pin-spring-and-simple-machines"""
alt = ("3D animation of a silver safety pin lying on blue denim, with a voiceover. Under the question Why doesn't it pop open? an arrow pushes the open pin down, its point is tucked into the clasp and clicks in, with a red circle on the clasp. "
       "1, the coil is a spring: labels show Coil = spring and Clasp; an arrow pushes the pin arm down and when it lets go a yellow arrow shows it springing back up. "
       "2, push down, tuck it in: the arrow pushes the point down; a close-up shows the clasp cut open from above, with its lip drawn as a dashed yellow outline labelled Lip (cut away); the point sits below the lip and an arrow tucks it in. "
       "3, let go: it springs up. A yellow arrow pushes the point up into the clasp until it stops against the roof, labelled Roof and Lip above it, Click: in the hood. "
       "4, pull up? the roof stops it: an arrow pulls the pin arm up three times, the point jolts against the roof, labelled Roof stops it and It can't go up. "
       "The payoff reads The spring holds it shut, to open: push down first; the point is pushed down, lifted out and the pin springs open, a follow line appears and the video loops.")
on = ['INSIDE IT', "WHY DOESN'T IT", 'POP OPEN?', 'THE COIL IS A SPRING', 'COIL = SPRING', 'CLASP', 'POINT', 'PUSH', 'IT SPRINGS BACK UP', 'PUSH DOWN, TUCK IT IN', 'PUSH DOWN', 'LIP (CUT AWAY)', 'BELOW THE LIP', 'TUCK IN',
      'LET GO: IT SPRINGS UP', 'ROOF', 'LIP ABOVE IT', 'CLICK: IN THE HOOD', 'PULL UP? THE ROOF STOPS IT', 'PULL UP', 'ROOF STOPS IT', "IT CAN'T GO UP", 'THE SPRING HOLDS IT SHUT', 'TO OPEN: PUSH DOWN FIRST', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p115', track='A', group='E', slot='2026-12-17T17:00 Europe/London', topicKey='safety pin',
  topicKeyLine='topic key: safety pin (synonyms: nappy pin, diaper pin, kilt/blanket pin, dress-pin, coil spring + clasp/hood) - not in learnings/topics-used.md (checked 92 rows incl. not-published + in-progress lists; nearest: p113 binder clip / p108 carabiner gate = different objects and mechanisms)',
  outlier='scorecard 14 Dec rule 1 (held everyday object + why does it lock / stay shut); our own model, script, words and sound',
  topic='Safety pin: the coil is a torsion spring that always pushes the pin arm open; the point is tucked under the clasp lip and the spring pushes it up against the roof of the clasp hood, so the opening force is exactly the direction the clasp blocks; to open, push the point down first.',
  hook="WHY DOESN'T IT / POP OPEN?", title="Why Doesn't a Safety Pin Pop Open? 🧷",
  principle='The coil spring biases the pin arm toward the open direction; in the clasp the point is held against the hood roof by that same bias, and the lip blocks lifting it out, so it can only be released by first displacing it against the spring.',
  tests='none (TEST E: V every 3 Reels; this one is E after the 16 Dec V)',
  caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://patents.google.com/patent/US6281A/en', 'https://en.wikipedia.org/wiki/Safety_pin', 'https://www.invent.org/inductees/walter-hunt', 'https://news.fermi.ai/academic-success/safety-pin-spring-and-simple-machines'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
