import json
caption = ("What Locks a Utility Knife Blade? 🔪\nGuess: a magnet, a spring or a screw? 👇\nSend this to someone who opens a lot of boxes\n"
           "Follow @whyloop.hq for a new machine every day\n#howitworks #tools #engineering #mechanism #diy")
first = """Answer: a spring and a little tooth 🦷

Inside the handle there is a row of notches. The blade sits in a holder, and riding on the holder is a small lock part with the slider button on top and a tooth on its side. A spring pushes the lock part up, so the tooth sits in one of the notches.

1. Press the button: the tooth moves down, out of its notch, and the blade holder is free to slide.
2. Slide it to where you want the blade.
3. Let go: the spring pushes the tooth up into the nearest notch. Click, locked.

When you cut, the blade gets pushed back into the handle. The blade, the holder and the tooth move as one, so the tooth hits the wall of its notch and everything stops: the blade can't slide. That is also why the blade comes out in steps: one notch per click.

(Simplified 3D model of one common design, cut open and not to scale; the gap around the tooth is drawn bigger so you can see it close. Brands differ: some put the notches on the blade or use a lever instead of a straight button. Always retract the blade when you are done.)

Sources:
US Patent 10,252,428, Utility knife with skewed pivotal blade lock (a spring biases the detent into one of a plurality of notches in the handle; the user presses the button down to disengage the detent, slides the blade holder, then releases the button and the spring biases the detent back into the adjacent notch, locking the blade holder): https://patents.google.com/patent/US10252428B2/en
US Patent 7,107,687, Auto-locking and step-sliding type cutter knife, Olfa (the slider has a spring member with an engagement head that engages one of the indentations along the slit; when a force is applied to the blade, the head contacts the end wall of the indentation and the blade is inhibited from sliding): https://patents.google.com/patent/US7107687B2/en"""
alt = ("3D animation of a yellow utility knife with a black grip lying on cardboard, with a voiceover. Under the question What locks the blade? the knife is shown cut open from above: "
       "the black slider button is pressed, the orange blade holder with its lock part slides forward with the blade, and a red circle marks a small orange tooth. Then the whole closed knife, and the top half is cut away. "
       "1, a spring pushes a tooth up: labels show the Blade, the Button, the Tooth, a dark row of Notches and the Spring under the lock part, with an arrow pushing up. "
       "2, press: the tooth drops out. An arrow labelled Press pushes the button, the tooth moves down out of the notch, labelled Tooth out: it can slide; the holder and the blade slide forward together, labelled Blade + tooth: one part. "
       "3, let go: it snaps into a notch. The spring glows and pushes the tooth up into the next notch, labelled Click: locked. "
       "4, the notch wall holds it: a close view with the gap around the tooth labelled Gap (drawn bigger); an arrow labelled Cutting pushes back pushes the holder, it moves back a little until the tooth hits the notch wall with a jolt, labelled Tooth hits the wall; two more pushes only shake the knife, labelled It can't slide back. "
       "The payoff reads A tooth in a notch, the blade can't move, a follow line appears and the video loops.")
on = ['INSIDE IT', 'WHAT LOCKS', 'THE BLADE?', 'A SPRING PUSHES A TOOTH UP', 'BLADE', 'BUTTON', 'NOTCHES', 'TOOTH', 'SPRING', 'PRESS: THE TOOTH DROPS OUT', 'PRESS', 'TOOTH OUT: IT CAN SLIDE', 'BLADE + TOOTH: ONE PART',
      'LET GO: IT SNAPS INTO A NOTCH', 'CLICK: LOCKED', 'THE NOTCH WALL HOLDS IT', 'GAP (DRAWN BIGGER)', 'CUTTING PUSHES BACK', 'TOOTH HITS THE WALL', "IT CAN'T SLIDE BACK", 'A TOOTH IN A NOTCH', "THE BLADE CAN'T MOVE", 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p112', track='A', group='E', slot='2026-12-17T17:00 Europe/London', version='v2 (15 Dec 2026 rebuild from the 10 Dec reviewer list)', topicKey='utility knife',
  topicKeyLine='topic key: utility knife (synonyms: box cutter, snap-off cutter, retractable blade knife, slider lock / detent in notches) - not in learnings/topics-used.md (checked 98 rows incl. not-published + in-progress lists; nearest: p049 tape measure lock not covered, p083 child cap / p048 ratchet = one-way teeth, different object and mechanism)',
  outlier='scorecard 7 Dec rule 1 (hand tool + why does it lock / click; moving first frame); our own model, script, words and sound',
  topic='Retractable utility knife: a spring pushes a tooth on the slider lock into one of a row of notches in the handle; pressing the button pulls the tooth out so the blade holder can slide; releasing lets it snap into the next notch; the notch wall stops the blade being pushed back while cutting.',
  hook='WHAT LOCKS / THE BLADE?', title='What Locks a Utility Knife Blade? 🔪',
  principle='A spring-biased detent on the blade holder engages one of a series of notches in the handle; it must be pressed out of engagement before the holder can translate, and an axial load on the blade is reacted by the notch end wall against the detent.',
  tests='none (TEST D closed 14 Dec; send line kept, harmless)',
  caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://patents.google.com/patent/US10252428B2/en', 'https://patents.google.com/patent/US7107687B2/en'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
