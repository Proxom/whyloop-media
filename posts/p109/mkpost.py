import json
caption = ("How Does a Hole Punch Cut a Perfect Circle? 📎\nGuess: a tiny knife, or something else? 👇\nSend this to someone who still has a hole punch\n"
           "Follow @whyloop.hq for a new machine every day\n#howitworks #office #engineering #mechanism #satisfying")
first = """Answer: not a knife. Two round edges slide past each other, like round scissors ✂️

Inside a hole punch is a hard steel pin (the punch) with a flat end. Under the paper is a steel plate (the die) with a hole that matches the pin, just a tiny bit wider. Press the handle (a lever) and it pushes the pin straight down through the paper.

The sharp edge of the pin goes down past the sharp edge of the hole, with only a tiny gap between them. The paper caught between the two edges is sheared off all the way round, just like paper between the two blades of scissors. That's why the hole comes out so clean and round. The little circle (it's called a chad) is pushed out of the bottom of the die and drops into the tray.

Let go, and a return spring pushes the pin back up, ready for the next hole.

(Simplified 3D model, cut in half and slowed down; the gap between the pin and the hole is drawn bigger than it really is, and real punches link the handle and the springs in different ways.)

Sources:
Wikipedia, Hole punch (the punch head is a cylinder with a flat face; the die is a flat plate with a hole matching the head; moving the handle pushes the head straight through the sheets; the hard edge of the punch vs the die cuts a hole, pushing the cut piece, the chad, out the bottom of the die; the handle is a lever): https://en.wikipedia.org/wiki/Hole_punch
Wikipedia, Punching (a punch is forced through the sheet to create a hole via shearing; a small clearance between the punch and the die; the punch and die are close to the same size, creating a sheared edge; the hole has the diameter of the punch): https://en.wikipedia.org/wiki/Punching
US 2007/0044618 A1, Hole punch element (a return spring is commonly used to return the handle to the start position and to withdraw the punch pin from the punched hole): https://patents.google.com/patent/US20070044618A1/en
University of Manchester, Structural Concepts of a Hole Punch (the shearing effect of the punch rods creates the hole; a spring forces the rod upward and returns the arm): https://www.mub.eps.manchester.ac.uk/structural-concepts/wp-content/uploads/sites/86/2021/10/Structural-Concepts-of-a-Hole-Punch.pdf"""
alt = ("3D animation of a desk hole punch, with a voiceover. Under the question How does it cut a perfect circle? the punch is shown cut in half: a steel pin with a spring around it comes down "
       "through a sheet of paper, a small paper circle is snipped out with a yellow burst and drops into the black tray full of old paper circles. "
       "Then the whole blue hole punch is shown on a wooden desk with the paper in its slot, a white arrow presses the handle, and its cover fades away. "
       "1, press: a steel pin goes down. A white arrow presses the handle; labels show the Handle, Steel pin, Spring, Paper and the brass Hole plate, and the pin comes down onto the paper. "
       "2, two edges slide past: snip. A close-up in slow motion: blue dots mark the pin edge and yellow dots the edge of the hole in the brass plate, with a label Tiny gap (drawn bigger); the pin edge slides down past the hole edge, "
       "the paper is cut with a burst and the word Snip!, and the circle falls out into the tray. "
       "3, let go: a spring lifts it. A yellow arrow labelled Let go lifts the handle, and another shows the spring pushing the pin back up. Then a white arrow pulls the sheet out of the punch and the camera looks down on a clean round hole in the paper, labelled Clean round hole. "
       "The payoff reads Two edges slide past, like round scissors, a follow line appears and the video loops.")
on = ['INSIDE IT', 'HOW DOES IT CUT', 'A PERFECT CIRCLE?', 'PRESS: A STEEL PIN GOES DOWN', 'HANDLE', 'STEEL PIN', 'SPRING', 'PAPER', 'HOLE PLATE', 'TWO EDGES SLIDE PAST: SNIP', 'PIN EDGE', 'HOLE EDGE',
      'TINY GAP (DRAWN BIGGER)', 'LET GO', 'SNIP!', 'THE CIRCLE FALLS OUT', 'LET GO: A SPRING LIFTS IT', 'SPRING PUSHES IT UP', 'CLEAN ROUND HOLE', 'TWO EDGES SLIDE PAST', 'LIKE ROUND SCISSORS', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p109', track='A', group='E', slot='2026-12-14T17:00 Europe/London', topicKey='hole punch',
  topicKeyLine='topic key: hole punch (synonyms: paper punch, hole puncher, punch and die, chad) - not in learnings/topics-used.md (checked 100 rows incl. not-published + in-progress lists; p081 pencil sharpener = blade shaving, p080 can opener = rolling cutter, both different mechanisms)',
  outlier='scorecard 7 Dec rule 1 (handheld / everyday object, moving first frame) + pencil sharpener (top 20 %) = desk tool that cuts; our own model, script, words and sound',
  topic='Desk hole punch: the lever pushes a steel pin through the paper into a die hole only slightly wider; the two edges shear the paper like round scissors; the chad drops into the tray and a return spring lifts the pin.',
  hook='HOW DOES IT CUT / A PERFECT CIRCLE?', title='How Does a Hole Punch Cut a Perfect Circle? 📎',
  principle='A cylindrical punch is forced through the sheets into a die with a matching hole and a small clearance; the opposed edges of punch and die shear the paper around the whole perimeter, the slug (chad) is pushed out through the die, and a return spring withdraws the punch.',
  tests='TEST D (send line in the caption): Reel 1 of 3; TEST C not used',
  caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://en.wikipedia.org/wiki/Hole_punch', 'https://en.wikipedia.org/wiki/Punching', 'https://patents.google.com/patent/US20070044618A1/en',
           'https://www.mub.eps.manchester.ac.uk/structural-concepts/wp-content/uploads/sites/86/2021/10/Structural-Concepts-of-a-Hole-Punch.pdf'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
