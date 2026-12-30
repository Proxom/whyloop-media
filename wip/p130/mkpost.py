import json, re
caption = ("Why Do Truck Brakes Go ON When the Air Runs Out? 🚛\nGuess: a magnet, a motor, or a spring? 👇\nSend this to someone who drives behind trucks every day\n"
           "Follow @whyloop.hq for a new machine every day\n#truck #airbrakes #howitworks #engineering #mechanism")
first = """Answer: a spring 🚛

Big trucks and buses brake with air. Next to each rear brake sits a spring brake chamber:

1. Inside is a big, strong spring. It always wants to push the rod out, which puts the brake on.
2. While driving, compressed air pushes back on the spring's plate, holds the spring squeezed and keeps the rod in. Brakes off.
3. If the air leaks out (or the driver sets the parking brake, which lets it out on purpose), below about 60 psi the spring wins. Normal pressure is about 100 to 120 psi.
4. The rod swings a lever (the slack adjuster), which turns the camshaft. The S-shaped cam pushes the shoes apart, against the drum, and the wheel stops.
5. Air back in: the spring is squeezed again and return springs pull the shoes off the drum.

Air holds the brakes off. Losing the air puts them on.

(Simplified 3D cut view, drawn bigger, slowed down. The service brake section, which the pedal fills with air for normal stops, is not shown. Many newer trucks use disc brakes.)

Sources:
NY DMV, CDL Manual, Air Brakes (springs held back by air pressure; remove the air and the springs put on the brakes; rod, slack adjuster, camshaft, s-cam, shoes): https://dmv.ny.gov/brochure/cdl10sec05.pdf
Ontario, Official Air Brake Handbook (about 60 psi releases spring brakes; below it they start applying): https://www.ontario.ca/document/official-air-brake-handbook/spring-parking-and-emergency-brake-subsystem
Wikipedia, Air brake (road vehicle) (about 100 to 120 psi; sudden air loss gives full spring brake pressure): https://en.wikipedia.org/wiki/Air_brake_(road_vehicle)
SGI, Air Brake Manual (applied by spring pressure, released by air pressure): https://sgi.sk.ca/documents/37148/138037/airbrake_manual.pdf"""
alt = ("3D animation with a voiceover. Seen from under a truck: a big tire, a brake drum, a black round brake chamber with an air line and a rod to a lever, under the question The air runs out, why do brakes go on? The wheel turns, an arrow shows air out of the line, the rod shoots out and the wheel stops with a thud: brakes on. "
       "Then a cut view, simplified: 1, the chamber is cut open in red, showing a big spring glowing yellow behind a plate, and a rod. 2, an air meter reads 120 psi; the air, glowing blue in front of the plate, pushes back against the spring and holds it squeezed. "
       "3, the camera pulls back: a lever on a cam sits above a drum brake with two shoes and a gap to the drum; with air in, the wheel turns. 4, the air leaks out of the line and the meter falls toward half: the spring wins. "
       "5, slowed down, the spring pushes the rod out, the rod swings the lever, the lever turns the cam, the cam spreads the shoes, and with a thud they press on the drum and the wheel stops. "
       "The payoff card reads Air holds the brakes off. No air: the spring puts them on, while air fills back in, the wheel turns, and the air dumps again with a thud. The outside view returns, air goes back in, brakes off, a follow line appears and the video loops.")
on = ['INSIDE IT', 'THE AIR RUNS OUT.', 'WHY DO BRAKES GO ON?', 'AIR OUT', 'THUD!', 'BRAKES ON', 'BRAKE CHAMBER', 'AIR BACK IN', 'BRAKES OFF', 'CUT VIEW, SIMPLIFIED', 'BIG SPRING', 'ROD',
      'AIR: 120 PSI', 'HALF', 'SPRING PUSHES', 'AIR', 'AIR HOLDS THE SPRING BACK', 'SHOE', 'GAP', 'AIR IN: BRAKES OFF', 'THE SPRING WINS', 'LEVER', 'CAM', 'SHOES', 'THUD! WHEEL STOPS', 'PRESSED',
      'AIR HOLDS THE BRAKES OFF.', 'NO AIR: THE SPRING PUTS THEM ON.', 'A BIG SPRING INSIDE', 'AIR PUSHES BACK', 'AIR IN: THE WHEEL TURNS', 'AIR LEAKS OUT', 'SPRING > ROD > LEVER > CAM', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
src = ['https://dmv.ny.gov/brochure/cdl10sec05.pdf', 'https://www.ontario.ca/document/official-air-brake-handbook/spring-parking-and-emergency-brake-subsystem',
       'https://en.wikipedia.org/wiki/Air_brake_(road_vehicle)', 'https://sgi.sk.ca/documents/37148/138037/airbrake_manual.pdf']
P = dict(id='p130', track='A', group='V', slot='2027-01-01T17:00 Europe/London', topicKey='truck spring brake',
  topicKeyLine='topic key: truck spring brake (synonyms: spring brake chamber, air brake, parking/emergency brake on air, maxi-brake, S-cam drum brake) - not in learnings/topics-used.md (checked 118 rows incl. not-published + in-progress lists: 0 rows for air brake / spring brake / drum brake; nearest: p058 handbrake (car ratchet lever, different mechanism), p069 car clutch, p039 elevator safety brake (governor + wedges), p073 bike v-brake (cable caliper))',
  outlier='scorecard rules 1+2 (V turn; vehicle part + why does it lock/stop question); our own model, script, words and sound',
  topic='Truck spring brake: in the spring brake chamber a big spring pushes the rod out (brake on); air pressure on the plate holds it back while driving; below about 60 psi the spring wins, the rod swings the slack adjuster, the S-cam spreads the shoes onto the drum and the wheel stops.',
  hook='THE AIR RUNS OUT. / WHY DO BRAKES GO ON?', title='Why Do Truck Brakes Go ON When the Air Runs Out? 🚛',
  principle='Drum R200 (lining gap 6 mm drawn bigger), shoes pivot on anchor pins (32,-160) mirrored, rollers R11 ride a double-lobe S-cam at (0,150) rising 0.42 mm/deg, lever 155 mm, rod 175 mm to the plate. Every frame (120 Hz): psi -> cam angle target (spring wins below 60 psi, full stroke by 20 psi), limited where the first lining touches the drum (bisection, 25.1 deg, 65.9 mm stroke); shoe angles = smallest angle with the roller clear of the cam (return spring), shapely.',
  tests='none (V after p128 V / p129 E; max 3 in a row kept)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo, sources=src)
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
