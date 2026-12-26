import json, re
caption = ("Why Does One Push Lock the Fuel Door and the Next One Open It? ⛽\nGuess: a magnet, a motor, or a heart? 👇\nSend this to someone who always pushes it twice\n"
           "Follow @whyloop.hq for a new machine every day\n#fueldoor #cars #howitworks #engineering #mechanism")
first = """Answer: a heart ⛽

Many cars have a push-to-open fuel door with no handle. Behind it is a small push-push latch:

1. The door rests on a plunger. A spring pushes the plunger out.
2. The side of the plunger has a groove shaped like a heart, and a pin that can't move up or down rides in it.
3. Push the door in: the pin runs up one side of the heart, past the top.
4. Let go: the spring pushes the plunger back, and the pin drops into the notch at the top of the heart. The notch holds the plunger in, so the door stays shut.
5. Push again: the pin comes out of the notch, and a slanted wall steers it to the other side.
6. Let go: now nothing holds it. The spring pushes the plunger all the way out, and the door pops open a little so you can grab it.

Two pushes take the pin once around the heart, always the same way. The same idea is used in push-to-open cabinet doors and some click buttons.

(Simplified 3D cut view, slowed down and drawn bigger. Designs differ between cars; some fuel doors use a motor lock or a cable release instead.)

Sources:
US 5836638 A, Fuel door assembly (Illinois Tool Works): a push-push lock holds the door completely closed in one position and partly open in the other, with no cable or solenoid: https://patents.google.com/patent/US5836638A/en
Justia Patents, US class 296/97.22, access cover for gas tank filler pipe (a fuel lid opener with a heart cam mechanism: each push of the lifter by the fuel lid switches it between positions): https://patents.justia.com/patents-by-us-classification/296/97.22
KapyCAD Academy, Push-push latch with a heart cam (a return spring drives a pin around a channel about a heart-shaped island, always the same way; two presses make one loop; the cleft of the heart is the latching notch): https://kapycad.com/en/academy/joints/push-push-latch"""
alt = ("3D animation of a dark blue car body panel with a voiceover. A flush fuel door with a pump icon is pushed and pops up a little, under the question Push it shut, push it open? It is pushed shut and stays shut, then pushed again and pops open. "
       "Then a cut view, drawn bigger: 1, the door rests on a light gray plunger, and a spring under it pushes it out. 2, on the plunger's face is a dark groove around a red heart-shaped island, and a steel pin on a sliding wire rides in the groove. "
       "3, a PUSH arrow pushes the door and the plunger down; a blue trail shows the pin going up the left side of the heart. 4, the spring pushes back and the pin drops into the notch at the top of the heart: the door stays shut. "
       "5, push again: the pin leaves the notch and a slanted wall steers it to the right. 6, nothing holds it, the spring pushes the plunger all the way out and the door pops open. "
       "The payoff card reads Two pushes, one way round while a yellow trail shows the whole loop; the outside panel returns, the door is pushed shut with a follow line and the video loops.")
on = ['INSIDE IT', 'PUSH IT SHUT.', 'PUSH IT OPEN?', 'PUSH', 'STAYS SHUT', 'POPS OPEN', 'FUEL DOOR', 'CUT VIEW, DRAWN BIGGER', 'PLUNGER', 'DOOR', 'SPRING', 'THE SPRING PUSHES IT OUT',
      'HEART', 'PIN (FIXED)', 'THE PIN RIDES IN THE TRACK', 'UP THE LEFT SIDE', 'NOTCH', 'DOOR STAYS SHUT', 'SLANTED WALL', 'STEERED TO THE RIGHT', 'NOTHING HOLDS IT', 'DOOR POPS OPEN',
      'TWO PUSHES,', 'ONE WAY ROUND', 'A PLUNGER + A SPRING', 'A HEART-SHAPED TRACK', 'PUSH: THE PIN GOES UP', 'LET GO: INTO THE NOTCH', 'PUSH AGAIN: OUT OF IT', 'LET GO: ALL THE WAY OUT',
      'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
src = ['https://patents.google.com/patent/US5836638A/en', 'https://patents.justia.com/patents-by-us-classification/296/97.22', 'https://kapycad.com/en/academy/joints/push-push-latch']
P = dict(id='p126', track='A', group='V', slot='2026-12-28T17:00 Europe/London', topicKey='fuel door push latch',
  topicKeyLine='topic key: fuel door push latch (synonyms: push-to-open fuel door, push-push latch, heart cam, touch latch, fuel lid opener) - not in learnings/topics-used.md (checked all rows incl. not-published + in-progress lists: 0 rows for fuel door / push latch / heart cam; nearest: p057 gas cap (not published, different object: threaded cap ratchet), p070 click pen (rotating cam, not a heart track), p055 door latch (not published, spring bolt))',
  outlier='scorecard rule 1+2 (V turn; everyday car part, why does it lock / open question); our own model, script, words and sound',
  topic='Push-to-open fuel door: a spring-loaded plunger with a heart-shaped cam track; a fixed pin rides in the track. Push 1 takes the pin up one side, release drops it into the notch (door held shut); push 2 takes it out of the notch to the other side, release lets the spring push the plunger out (door pops open).',
  hook='PUSH IT SHUT. / PUSH IT OPEN?', title='Why Does One Push Lock the Fuel Door and the Next One Open It? ⛽',
  principle='Pin path in plunger coordinates = track centerline (shapely buffer); push depth 12.8 overtravel, 8.6 latched, 0 rest (drawn bigger); each decision point has a wall slope that sends the pin one way.',
  tests='none (V after p124 V, p125 E; rotation max 3 in a row kept)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo, sources=src)
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
