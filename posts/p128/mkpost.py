import json, re
caption = ("Why Does the Steering Wheel Lock When You Take the Key Out? 🔑\nGuess: a magnet, a motor, or a pin? 👇\nSend this to someone who fights their key every morning\n"
           "Follow @whyloop.hq for a new machine every day\n#steeringlock #cars #howitworks #engineering #mechanism")
first = """Answer: a pin 🔑

In many cars with a metal key, a steering lock sits in the steering column, next to the ignition:

1. The steering shaft has a notch. (In the video: a steel collar with one notch.)
2. Above it sits a steel lock bolt, a strong pin. A spring pushes it toward the shaft.
3. While the key is turned on, a cam on the key cylinder holds the bolt back, so the wheel turns freely.
4. Turn the key off and take it out: the cam lets go, and the spring pushes the bolt onto the shaft. If the notch isn't lined up, the bolt just rests on it.
5. Turn the wheel a little: the notch comes around, the bolt snaps in (clunk), and the wheel can't turn either way.
6. Put the key in and turn it: the cam pulls the bolt back out, and the wheel is free.

Tip: if the key won't turn, the wheels are often pushing on the steering, which presses the bolt hard against the side of the notch. Wiggle the wheel gently while you turn the key.

(Simplified 3D cut view, drawn bigger. Designs differ between cars: some use a groove, teeth or a hole instead of one notch, and some release the bolt with an electric actuator instead of the key cam.)

Sources:
US 4425770 A, Steering lock assembly (a locking bolt is biased by a compression spring into the U-shaped recess to lock the steering shaft; a cam turned by the key plug pulls it back; turning the key back to LOCK lets the spring return it): https://patents.google.com/patent/US4425770A/en
US 6516640 B2, Steering column lock apparatus and method (a popular steering column lock is a lock bolt spring-loaded into a groove or aperture in the steering column, retracted when the user inserts and turns the key; an actuator can also release it): https://patents.google.com/patent/US6516640B2/en
Engineer Fix, How a Steering Wheel Lock Works (if the notch is not lined up, the bolt rests against the shaft until the wheel moves and the bolt snaps in; turning the key moves a cam that retracts the bolt; wheel torque presses the bolt against the edge of the notch, so wiggle the wheel while turning the key): https://engineerfix.com/how-a-steering-wheel-lock-works/"""
alt = ("3D animation with a voiceover. A driver's view of a black steering wheel, a steering column and an ignition key, with gauges behind, under the question Pull the key, why won't it turn? The key turns and is pulled out, the wheel is turned and stops with a clunk: locked; it is wiggled both ways but won't turn, and a label points at the steering column. "
       "Then a cut view along the steering shaft, simplified and drawn bigger: 1, the shaft has a steel collar with one notch, turning while the wheel turns. 2, above it a steel bolt, glowing blue, sits in a lock body cut open in red; a spring pushes it down, but a brass key cam with a finger holds it up, leaving a gap. "
       "3, the key is turned off and the cam lets go: the bolt drops and rests on the collar. 4, the wheel turns, the notch comes around and the bolt drops in with a clunk; arrows both ways with a red X: locked both ways. "
       "5, the key is turned on, the cam lifts the bolt out and the collar turns freely. The payoff card reads The key holds the bolt up. No key: it drops in, while the key turns off again and the bolt drops into the notch. The driver's view returns with the key in, the wheel turns, a follow line appears and the video loops.")
on = ['INSIDE IT', 'PULL THE KEY.', 'STEERING COLUMN', "WHY WON'T IT TURN?", 'KEY OUT', 'TURN', 'CLUNK!', 'LOCKED', 'KEY IN: IT TURNS', 'CUT VIEW, SIMPLIFIED, DRAWN BIGGER', 'STEERING SHAFT', 'STEEL COLLAR', 'NOTCH', 'WHEEL TURNS',
      'BOLT', 'SPRING', 'KEY CAM', 'THE KEY HOLDS IT UP', 'GAP', 'KEY OFF', 'KEY OFF + OUT', 'IT RESTS ON THE COLLAR', 'TURN THE WHEEL', 'CLUNK! IT DROPS IN', 'LOCKED BOTH WAYS', 'KEY ON',
      'THE CAM LIFTS THE BOLT OUT', 'FREE', 'THE KEY HOLDS THE BOLT UP.', 'NO KEY: IT DROPS IN.', 'A NOTCHED COLLAR ON THE SHAFT', 'A SPRING PUSHES THE BOLT DOWN', 'KEY OFF: THE CAM LETS GO',
      'THE NOTCH LINES UP: CLUNK', 'KEY ON: THE CAM LIFTS IT', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
src = ['https://patents.google.com/patent/US4425770A/en', 'https://patents.google.com/patent/US6516640B2/en', 'https://engineerfix.com/how-a-steering-wheel-lock-works/']
P = dict(id='p128', track='A', group='V', slot='2026-12-30T17:00 Europe/London', topicKey='steering lock',
  topicKeyLine='topic key: steering lock (synonyms: steering column lock, steering wheel lock, ignition lock bolt, anti-theft steering lock) - not in learnings/topics-used.md (checked all rows incl. not-published + in-progress lists: 0 rows for steering lock / column lock; nearest: p020 rack and pinion (steering gear, different mechanism), p082 turn signal cancel (on the column, different mechanism), p010 pin tumbler lock (the key cylinder, not the shaft bolt))',
  outlier='scorecard rules 1+2 (V turn; everyday car moment + why does it lock question); our own model, script, words and sound',
  topic='Steering lock: a spring pushes a steel bolt toward a notch in a collar on the steering shaft; while the key is on, a cam on the key plug holds the bolt up; key off and out, the bolt rests on the collar until the wheel turns the notch under it, then drops in and locks the wheel both ways; turning the key on lifts it out.',
  hook="PULL THE KEY. / WHY WON'T IT TURN?", title='Why Does the Steering Wheel Lock When You Take the Key Out? 🔑',
  principle='Collar R30 with one 10 mm notch (7.5 deep), bolt 9 mm wide (0.5 mm clearance a side, play +-0.97 deg), bolt stop 23.5 (1 mm above the notch bottom), cam finger 12.5 mm + 3 mm tip on a plug at (24, 40.5): ON 135 deg holds the bolt 4.3 mm above the rim, OFF 245 deg clears it. Every frame (120 Hz): collar angle limited by bisection so the bolt never overlaps the collar; bolt drops to the lowest free position (shapely) at most 260 mm/s.',
  tests='none (V after p126 V / p127 E; max 3 in a row kept)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo, sources=src)
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
