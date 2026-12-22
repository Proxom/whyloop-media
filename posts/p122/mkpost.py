import json
caption = ("How Do Train Cars Lock Together by Themselves? 🚂\nGuess: a magnet, a spring, or gravity? 👇\nSend this to someone who loves trains\n"
           "Follow @whyloop.hq for a new machine every day\n#trains #railroad #howitworks #engineering #mechanism")
first = """Answer: gravity 🚂

The standard freight car coupler in North America is a knuckle coupler (the Janney, or AAR "Type E", coupler). Each one has a hinged steel jaw, the knuckle, that turns on a pin.

1. With one knuckle open, the cars are pushed together. The other coupler shoves the open knuckle, and it swings shut around its pin. The two knuckles hook into each other like two curled hands.
2. Inside the coupler head sits a heavy steel lock. As the knuckle closes, its tail swings out from under the lock, and the lock drops by gravity right behind the tail.
3. When the train pulls, the knuckle tries to swing open, but its tail hits the lock, so it stays shut.
4. To uncouple, a worker lifts the cut lever at the corner of the car. It lifts the lock, so the knuckle can swing open and the cars can be pulled apart. Nobody has to step between the cars.

Fun fact: railroaders say a gentle coupling is so quiet "you can hear a pin drop": the lock dropping into place.

(Simplified 3D model, slowed down; the gaps are drawn bigger. In a real coupler the lock is held up on a ledge, the "lockset", until the closing knuckle's tail picks it up; a lock lifter inside the head raises it, and a knuckle thrower pushes the knuckle open.)

Sources:
Trains Magazine, Couplers (the Type E Janney coupler couples automatically when cars are pushed together; the knuckle swings closed and a lock drops in place; lifting the lever unlocks the knuckle): https://www.trains.com/trn/train-basics/abcs-of-railroading/couplers
Wikipedia, Janney coupler (locks automatically without a worker between the cars; released with the cut lever from the side of the car): https://en.wikipedia.org/wiki/Janney_coupler
ASME, The Janney Coupler landmark brochure (like two curled hands that grasp automatically): https://www.asme.org/wwwasmeorg/media/resourcefiles/aboutasme/history/landmarks/267.pdf
US 4,363,414, Type-E railroad car coupler head (the knuckle pivots on a pin; the lock in a vertical chamber blocks the knuckle when closed; the knuckle tail supports the lock before it drops): https://patents.google.com/patent/US4363414A/en
BOMwiki, Knuckle coupler parts (the lock drops by gravity behind the knuckle tail; the cut lever turns the lock lift, the knuckle thrower opens the knuckle): https://bomwiki.com/item/knuckle-coupler
San Diego Railroad Museum, How couplers work ("you could hear a pin drop"): http://sdrm.info/faqs/couplers/index.html"""
alt = ("3D animation of two railroad car couplers between a red car and a blue car above the rails, with a voiceover. Under the question How do trains lock together? the camera pushes in from the wheels and rails as the blue car rolls in; the open knuckle of the gray coupler slams shut around the blue knuckle and a tag reads Coupled! "
       "Seen from above with the top cover off: 1, push: the knuckle swings shut. The blue knuckle shoves the open steel knuckle and it turns on its brass pin, labelled It shoves the knuckle shut. "
       "2, the tail lets the lock drop. A yellow steel lock rests on the knuckle's tail; the knuckle closes the last bit, the tail swings away and the lock drops down behind it, labelled Gravity drops the lock. "
       "3, pull: the lock holds it. The blue car pulls away, the knuckle tries to open, and its tail hits the lock and stops, labelled The tail hits the lock: stop. "
       "4, lift the lock: they let go. A lever with a chain lifts the lock, the cars pull apart and the knuckle swings open. "
       "The cars couple again from above while the payoff reads The knuckle swings shut, gravity drops the lock; the view returns to the outside, a follow line appears and the video loops.")
on = ['INSIDE IT', 'HOW DO TRAINS', 'LOCK TOGETHER?', 'COUPLED!', 'PUSH: THE KNUCKLE SWINGS SHUT', 'CUT VIEW', "KNUCKLE'S TAIL", 'THE TAIL LETS THE LOCK DROP', 'KNUCKLE', 'PIN', 'OTHER CAR', 'IT SHOVES THE KNUCKLE SHUT',
      'LOCK', 'TAIL', 'THE LOCK SITS ON THE TAIL', 'THE TAIL SWINGS AWAY...', 'GRAVITY DROPS THE LOCK', 'PULL: THE LOCK HOLDS IT', 'PULL', 'THE KNUCKLE TRIES TO OPEN',
      'THE TAIL HITS THE LOCK: STOP', 'LIFT THE LOCK: THEY LET GO', 'LEVER', 'LOCK UP', 'THE KNUCKLE SWINGS OPEN', 'THE KNUCKLE SWINGS SHUT', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p122', track='A', group='V', slot='2026-12-24T17:00 Europe/London', topicKey='knuckle coupler',
  topicKeyLine='topic key: knuckle coupler (synonyms: janney coupler, railroad coupler, train coupler, aar type e coupler, automatic coupler) - not in learnings/topics-used.md (checked the full table + not-published + in-progress lists; nearest: p120 trailer coupler = ball clamp, p067 gate latch = gravity latch on a gate, p040 coned train wheels = different train part)',
  outlier='scorecard rule 2 (V every 3rd Reel; "why does it lock" question); learning 18 Dec (V: exterior only as 2-3 s context, the story in the cut view); our own model, script, words and sound',
  topic='Railroad knuckle coupler: pushed together, the mating coupler swings the open knuckle shut on its pin; the lock, held up on the knuckle tail, drops by gravity behind the tail; under pull the tail hits the lock; the cut lever lifts the lock to uncouple.',
  hook='HOW DO TRAINS / LOCK TOGETHER?', title='How Do Train Cars Lock Together by Themselves? 🚂',
  principle='Gravity latch: a closing hinged jaw moves its tail out from under a guided weight, which falls into the space behind the tail and blocks the jaw from turning back; only lifting the weight frees it.',
  tests='none new (V after p119 E, p120 V, p121 E)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://www.trains.com/trn/train-basics/abcs-of-railroading/couplers', 'https://en.wikipedia.org/wiki/Janney_coupler', 'https://www.asme.org/wwwasmeorg/media/resourcefiles/aboutasme/history/landmarks/267.pdf', 'https://patents.google.com/patent/US4363414A/en', 'https://bomwiki.com/item/knuckle-coupler', 'http://sdrm.info/faqs/couplers/index.html'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
