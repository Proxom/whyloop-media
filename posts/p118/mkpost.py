import json
caption = ("Why Does a Car Door Stop Halfway? 🚗\nGuess: a magnet, a brake, or a bump? 👇\nSend this to someone who always dings the car next to them\n"
           "Follow @whyloop.hq for a new machine every day\n#cars #howitworks #engineering #mechanism #carsofinstagram")
first = """Answer: a bump (and a dip) 🚗

It's called a door check (or door checker): a strong metal arm between the door and the car.

1. One end of the arm is pinned to the car body. The other end goes through a small box inside the door. When you open the door, the box slides along the arm.
2. Inside the box, springs press two rollers onto the top and bottom of the arm (some designs use spring-loaded plastic shoes instead).
3. The arm is not flat: it has bumps and dips. A dip is a stop position, for example half open and fully open.
4. When the rollers sit in a dip, the door holds there. To move on, the rollers have to climb the next bump and squeeze the springs harder. A light push isn't enough, so the door rolls back into the dip. Push harder, and the rollers go over the bump into the next dip.
5. A stop on the end of the arm hits the box at full open, so the door can't swing too far.

(Simplified 3D model, slowed down; the bumps and dips are drawn bigger than on a real arm. Real door checks differ: some use shoes or rubber springs, and the box usually sits fixed in the door with a little play.)

Sources:
US 9,850,695 B2, Door restraint mechanism (check arm with detents and recesses; springs push rollers onto the arm; each recess is a preset stop, e.g. intermediate and fully open): https://patents.google.com/patent/US9850695B2/en
US 9,316,032 B2, Vehicle door checker (arm pinned to the body, slides through a housing on the door; notches hold the door partly or fully open; the holding force must be exceeded to move on): https://patents.google.com/patent/US9316032B2/en
US 7,383,614 B2, Door checker for automobile (spring-loaded shoes climb the detent surfaces as the door opens, drop into half-open and full-open notches; a stopper on the arm end meets the case at full open): https://patents.google.com/patent/US7383614B2/en
US 11,643,858 B2, Plastic door check (spring-biased rolling elements in detents hold the door until enough force is applied; the stop on the link defines the maximum open position): https://patents.google.com/patent/US11643858B2/en"""
alt = ("3D animation of the front edge of a blue car door and the car body, seen from above, with a voiceover. Under the question Why does it stop halfway? the door swings open and stops with a jolt, and a red circle marks a short dark arm crossing the gap between the car and the door. "
       "1, an arm and a box: the arm is pinned to a bracket on the car, labelled Pinned to the car; as the door closes and opens again, the arm slides into the door, labelled Box inside the door and It slides into the door. "
       "2, springs press rollers on it: a cut view of the box inside the door. A spring above and a spring below press two steel rollers onto the arm, labelled Roller, Spring and Arm (on the car); the box moves with the door along the arm, which has bumps and dips; the rollers climb a bump, squeezing the springs, which glow, and drop into a dip, labelled Rollers drop into a dip, while a small door diagram shows the door half open. "
       "3, to move, they must climb: a light push moves the box so the rollers climb partway up the next bump and squeeze the springs, labelled Climb = squeeze the springs and Light push: not enough; the springs push it back into the dip. A harder push carries the rollers over the bump into the next dip, labelled Next dip: fully open, and the end stop on the arm meets the box. "
       "The payoff reads Spring rollers sit in dips, push harder to move on; the door closes, a follow line appears and the video loops.")
on = ['INSIDE IT', 'WHY DOES IT', 'STOP HALFWAY?', 'AN ARM + A BOX', 'ARM', 'PINNED TO THE CAR', 'BOX INSIDE THE DOOR', 'IT SLIDES INTO THE DOOR', 'SPRINGS PRESS ROLLERS ON IT', 'CUT VIEW', 'ROLLER', 'SPRING',
      'ARM (ON THE CAR)', 'BOX MOVES WITH THE DOOR', 'BUMP', 'DIP', 'ROLLERS DROP INTO A DIP', 'DOOR', 'TO MOVE, THEY MUST CLIMB', 'CLIMB = SQUEEZE THE SPRINGS', 'LIGHT PUSH: NOT ENOUGH',
      'SPRINGS PUSH IT BACK', 'PUSH HARDER', 'NEXT DIP: FULLY OPEN', 'END STOP', 'SPRING ROLLERS SIT IN DIPS', 'PUSH HARDER TO MOVE ON', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p118', track='A', group='V', slot='2026-12-20T17:00 Europe/London', topicKey='door check',
  topicKeyLine='topic key: door check (synonyms: door checker, door check strap, door check arm, door stop/detent, check link) - not in learnings/topics-used.md (checked 106 lines incl. not-published + in-progress lists; nearest: p087 door closer (hydraulic damper), p046 door handle torque, p055 door latch (never published), p010 pin tumbler lock = different mechanisms)',
  outlier='scorecard rule 2 (V every 3rd Reel; touched every day + "why does it stop"); our own model, script, words and sound',
  topic='Car door check: an arm pinned to the body slides through a box in the door; springs press two rollers onto the arm, which has bumps and dips; the rollers sit in a dip (half open / full open), and to move on they must climb a bump and squeeze the springs, so a light push rolls back and a hard push goes to the next dip; an end stop on the arm limits full open.',
  hook='WHY DOES IT / STOP HALFWAY?', title='Why Does a Car Door Stop Halfway? 🚗',
  principle='Spring-loaded detent: rollers pressed by springs onto a cam profile on the check arm; a dip is a local minimum of spring energy, so moving the door out of it needs enough force to push the rollers up the slope against the springs.',
  tests='none (V after p115 E, p116 V, p117 E)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://patents.google.com/patent/US9850695B2/en', 'https://patents.google.com/patent/US9316032B2/en', 'https://patents.google.com/patent/US7383614B2/en', 'https://patents.google.com/patent/US11643858B2/en'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
