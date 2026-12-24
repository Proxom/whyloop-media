import json, re
caption = ("Why Doesn't a Bike Chain Come Apart? 🚲\nGuess: a spring, a screw, or the chain's own pull? 👇\nSend this to someone who rides\n"
           "Follow @whyloop.hq for a new machine every day\n#bikechain #cycling #howitworks #engineering #mechanism")
first = """Answer: the chain's own pull 🚲

Many bike chains are joined with a quick link (also called a master link, missing link or power link) instead of a riveted pin.

1. A quick link is two plates. Each plate has one pin fixed to it, and a keyhole-shaped slot for the other plate's pin. Each pin has a groove just below its head.
2. You put the two halves in from opposite sides, with each pin through the wide end of the other plate's slot.
3. When you pedal, the chain pulls the two ends apart. That slides each pin into the narrow end of the slot, where the plate sits in the pin's groove.
4. The pin's head is wider than the narrow end, so the plate can't lift off. As long as the chain is pulled tight, the link stays locked.
5. To open it, squeeze the two ends toward each other (quick link pliers make it easy). The pins slide back to the wide end, and the plates come off.

Tip: many newer quick links (10, 11 and 12 speed) are meant to be used only once. Check the maker's instructions before you reuse one.

(Simplified 3D model, slowed down: the pin travel, the groove and the difference between the pin head and the slot are drawn bigger. Designs differ between brands.)

Sources:
Wikipedia, Master link (each plate has one pin with a grooved end and a tapered slot; pulling the chain forces the pin ends into the narrow ends of the slots, where they lock; it depends on the chain being under tension): https://en.wikipedia.org/wiki/Master_link
KMC, Connecting your chain (press both plates together and pull the chain from opposite ends to lock; press the plates together while sliding the chain ends toward each other to unlock; some links are single use): https://www.kmcchain.com/en/teach/missinglink
Cyclingnews, How to fit a bike chain (the tension of the chain pulls the rivets into the narrower end of the figure-of-eight hole and locks them; push the rivets toward each other to release): https://www.cyclingnews.com/features/how-to-fit-a-bike-chain
Park Tool, MLP-1.2 Master Link Pliers (squeeze the handles to open, pull them apart to close the link): https://www.parktool.com/en-us/product/master-link-pliers-mlp-1-2"""
alt = ("3D animation of a bike chain lying on a wooden bench, with a voiceover. The chain is joined by a gold quick link. Under the question Why doesn't it come apart? the chain is pulled from both ends and the link snaps shut; an arrow tries to lift the top plate and it holds. "
       "1, two plates, two pins: the link comes apart into a top and a bottom gold plate; each has one pin and a keyhole slot, then they fit back together through the chain's rollers. "
       "2, pull: the chain pulls both ends apart and the blue pin slides from the wide end of the dashed keyhole slot into the narrow end. "
       "3, the pin head can't pass: two bars show the pin head is wider than the narrow end; seen from the side, an arrow lifts the plate and it stops against the pin head. "
       "4, squeeze to open it: green arrows push the chain ends together, the pin slides back to the wide end and the top plate lifts off. "
       "The payoff reads The chain's own pull locks the link while the plate drops back and the chain is pulled shut; a follow line appears and the video loops.")
on = ['INSIDE IT', "WHY DOESN'T IT", 'COME APART?', 'BIKE CHAIN QUICK LINK', 'PULL: IT LOCKS', 'NOW TRY TO LIFT IT...', 'LIFT IT? IT HOLDS!', 'TWO PLATES, TWO PINS', 'PLATE', 'PIN', 'KEYHOLE SLOT', 'EACH PLATE: A PIN + A SLOT',
      'PULL: THE PINS SLIDE', 'WIDE END', 'NARROW END', 'CHAIN PULLS', 'PINS IN THE NARROW ENDS', "THE PIN HEAD CAN'T PASS", 'PIN HEAD', 'PIN HEAD: TOO WIDE TO PASS', 'STOPPED BY THE PIN HEAD', 'PULLED = LOCKED',
      'SQUEEZE TO OPEN IT', 'SQUEEZE', 'BACK TO THE WIDE END', 'WIDE END: IT LIFTS OFF', "THE CHAIN'S OWN PULL", 'LOCKS THE LINK', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p124', track='A', group='V', slot='2026-12-26T17:00 Europe/London', topicKey='chain quick link',
  topicKeyLine='topic key: chain quick link (synonyms: master link, missing link, power link, connecting link, bike chain joining link) - not in learnings/topics-used.md (checked the full table + not-published + in-progress lists for chain/link/quick/master: 0 rows; nearest: p107 hose quick connector, p061 bike quick release (never published), p123 cam buckle; a-042: the object counts)',
  outlier='scorecard rule 2 (V every 3rd Reel, likes lead; hand-held object with an open mechanism on a bench, top view, learning 17 Dec); our own model, script, words and sound',
  topic="Bike chain quick link: two plates, each with one grooved pin and a keyhole slot; chain tension slides each pin into the narrow end of the other plate's slot, where the pin head is too wide to pass, so the link can't come apart while the chain is pulled; squeezing the ends together moves the pins back to the wide ends to open it.",
  hook="WHY DOESN'T IT / COME APART?", title="Why Doesn't a Bike Chain Come Apart? 🚲",
  principle='Tension-locked keyhole joint: the pin neck fits the narrow end of the slot, the pin head does not; tension holds the pins at the narrow ends (model: pin head 3.6, narrow end 2.6, wide end 4.0 mm, travel 2.2 mm).',
  tests='none (V after p122 V, p123 E)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://en.wikipedia.org/wiki/Master_link', 'https://www.kmcchain.com/en/teach/missinglink', 'https://www.cyclingnews.com/features/how-to-fit-a-bike-chain', 'https://www.parktool.com/en-us/product/master-link-pliers-mlp-1-2'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
