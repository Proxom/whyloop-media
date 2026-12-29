import json, re
caption = ("How Does a Watch Wind Itself With No Battery? ⌚\nGuess: a magnet, a motor, or gravity? 👇\nSend this to someone who wears one every day\n"
           "Follow @whyloop.hq for a new machine every day\n#watch #automaticwatch #howitworks #engineering #mechanism")
first = """Answer: gravity ⌚

An automatic (self-winding) watch has no battery. It runs on a coiled spring, the mainspring, and you wind it just by wearing it:

1. Inside the back there is a heavy half-moon weight, the rotor, on a pivot in the middle. Gravity always pulls its heavy side down.
2. When you walk, your arm swings and the watch tilts. The weight keeps hanging down, so it swings around inside the watch.
3. Gears catch the swings. In many watches, two reversing wheels turn swings in both directions into one direction.
4. Through more gears, they slowly wind the mainspring tighter. (In a real watch the rotor turns many times for one turn of the spring.)
5. The mainspring then drives the gears and the hands. Fully wound, it typically lasts about two days, so the watch keeps running overnight.

When the spring is full, a slipping spring (the bridle) lets it slide, so it can't be overwound.

Gravity holds the weight. Your arm moves the watch around it.

(Simplified 3D view, drawn bigger and sped up. Designs differ between watches: some wind in only one direction.)

Sources:
Wikipedia, Automatic watch (an oscillating weight turns on a pivot; reverser and reducing gears wind the mainspring; some wind in one direction, others in both; a fully wound mainspring typically stores roughly two days; slipping bridle): https://en.wikipedia.org/wiki/Automatic_watch
Rolex, Perpetual rotor (the half-moon oscillating weight is held by Earth's gravity and sways with every gesture; the energy winds the mainspring through reversing wheels and a gear train): https://www.rolex.com/en-us/watchmaking/features/movements/perpetual-rotor
Rolex, Reversing wheels (they transmit energy to the mainspring whichever direction the weight turns): https://www.rolex.com/en-us/watchmaking/features/movements/reversing-wheels
Jomashop, Movements: Automatic (two reverser wheels; most automatic watches have a power reserve of at least 38 hours): https://www.jomashop.com/blog/guides/movements-automatic"""
alt = ("3D animation of a steel wristwatch on a brown leather strap, seen from the back through a glass caseback, with a voiceover. The watch tilts left and right while a gold half-moon weight inside keeps hanging down, under the question No battery, who winds it? "
       "Then the caseback comes off, simplified: 1, a heavy half-moon weight on a pivot, its heavy side labeled, with a yellow dashed line from the pivot straight down to a gravity arrow. "
       "2, the watch tilts, with an arrow marking the watch top and a curved arrow showing the tilt, while the weight stays down, so it swings inside the watch. "
       "3, drawn bigger: a small gear on the weight turns a gold reversing wheel back and forth, with an orange arrow that flips direction; the wheel turns see-through to show a one-way pinion inside, which, like the big wheel next to it, marked always one way, turns only one way with green arrows. "
       "4, close up, a coiled mainspring inside the big wheel winds tighter and tighter and a green meter marked wound rises. "
       "5, the watch turns over to its silver dial with the time near 10:10 and a red seconds hand sweeping: the spring turns the hands, a full spring lasts about 2 days, while the meter slowly drops. "
       "The watch turns back, swinging again, and the payoff card reads Your arm moves the watch, gravity holds the weight; a follow line appears and the video loops.")
on = ['INSIDE IT', 'NO BATTERY.', 'WHO WINDS IT?', 'CASEBACK OFF, SIMPLIFIED', 'GRAVITY', 'PIVOT', 'HEAVY SIDE', 'GRAVITY PULLS IT DOWN', 'WATCH TOP',
      'THE WEIGHT STAYS DOWN', 'SO IT SWINGS INSIDE THE WATCH', 'REVERSER WHEEL: BOTH WAYS', 'ONE-WAY PINION INSIDE', 'ALWAYS ONE WAY', 'DRAWN BIGGER, SPED UP', 'EVERY SWING WINDS ONE WAY', 'MAINSPRING', 'TIGHTER AND TIGHTER', 'WOUND',
      'THE SPRING TURNS THE HANDS', 'FULL SPRING: ABOUT 2 DAYS', 'YOUR ARM MOVES THE WATCH,', 'GRAVITY HOLDS THE WEIGHT',
      'A HEAVY HALF-MOON WEIGHT', 'WATCH TILTS, WEIGHT STAYS DOWN', 'BOTH WAYS IN, ONE WAY OUT', 'IT WINDS THE MAINSPRING', 'THE SPRING RUNS THE WATCH', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
src = ['https://en.wikipedia.org/wiki/Automatic_watch', 'https://www.rolex.com/en-us/watchmaking/features/movements/perpetual-rotor',
       'https://www.rolex.com/en-us/watchmaking/features/movements/reversing-wheels', 'https://www.jomashop.com/blog/guides/movements-automatic']
G = json.load(open('geom.json'))
P = dict(id='p129', track='A', group='E', slot='2026-12-31T17:00 Europe/London', topicKey='automatic watch',
  topicKeyLine='topic key: automatic watch (synonyms: self-winding watch, automatic wristwatch, watch rotor, oscillating weight, perpetual rotor) - not in learnings/topics-used.md (checked all 115 rows + not-published + in-progress lists: 0 rows for watch / wristwatch / rotor / mainspring; nearest: p024 clock escapement (pendulum clock, different object and mechanism), p049 tape measure (spiral return spring, different object; a-042: the object counts), p004/p051 bike freewheel (one-way pawls, not a weight))',
  outlier='scorecard rule 1 (E turn after p128 V; worn-every-day object + a hidden-part mystery); our own model, script, words and sound',
  topic='Automatic watch: a half-moon rotor on a central pivot hangs heavy side down by gravity; when the arm swings, the watch tilts around it, so the rotor turns relative to the case; a reverser turns both swing directions into one, and reduction gears wind the mainspring in the barrel; the mainspring runs the watch (about two days when full).',
  hook='NO BATTERY. / WHO WINDS IT?', title='How Does a Watch Wind Itself With No Battery? ⌚',
  principle='Rotor = physical pendulum: th\'\' = -wn^2 sin(th + 90 deg) - c (th\' - psi\'), wn = 2 pi 1.25 rad/s, zeta 0.28, case tilt psi up to 40 deg -> rotor stays within 12.9 deg of straight down; phi = th - psi turns the rotor gear z20 -> reverser input z16 (both ways); reverser output pinion z8 = -(20/16) x cumulative |d phi| (one way) -> barrel ratchet wheel z30 (CCW only); arbor turns wind the spiral (n = winding turns - running turns). Module 0.35, involute 20 deg.',
  tests='none (E after p128 V; rotation max 3 in a row kept)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo, sources=src)
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
