import json, re
caption = ("Why Can't a Cam Strap Slip Back? 🔒\nGuess: a magnet, a ratchet, or the strap's own pull? 👇\n"
           "Follow @whyloop.hq for a new machine every day\n#camstrap #tiedown #howitworks #engineering #mechanism")
first = """Answer: the strap's own pull 🔒

Inside a cam buckle sits a cam: a small metal part with teeth that turns on a pin, pushed down onto the strap by a spring.

1. The spring keeps the teeth pressed on the strap, so they already pinch it.
2. When you pull the loose tail, the strap drags the teeth forward with it. That tips the cam up, so the strap slides through.
3. When the load pulls the strap back, it drags the teeth the other way. The cam swings down, toward the side where it sits closer to the strap, so the gap gets smaller and it squeezes harder. The harder the load pulls, the harder the cam bites.
4. To let go, press the tab with your thumb. It lifts the cam off the strap, and the strap slides free.

Tip: a cam strap only gets as tight as you can pull by hand, which is why it's good for light or fragile cargo. Heavy loads need a ratchet strap.

(Simplified 3D model, slowed down: the strap is drawn thicker and the gap and teeth are drawn bigger. Designs differ: some buckles have a roller under the strap.)

Sources:
Safe & Tie, Cam Buckle Straps: A Simple Guide (a spring-loaded part with teeth, the cam, grips the webbing so it cannot slip back; press the tab and the cam lets go; tightness is limited to hand strength): https://safeandtie.com/blogs/cargo-control/cam-buckle-straps-guide
Rollercam, Cam Straps and Ratchet Straps are Not the Same (a spring-loaded cam applies pressure to the webbing so it cannot slip; push a small plate to release the cam): https://rollercam.com/blogs/news/cam-straps-and-ratchet-straps-are-not-the-same
US 4,373,234, Device for gripping an elongated flexible element (a pivoting locking member progressively tightens its grip on the strap as the load increases): https://patents.google.com/patent/US4373234A/en
Wikipedia, Cleat (nautical) (in a cam cleat, spring-loaded cams pinch the rope; it adjusts easily and releases quickly under load): https://en.wikipedia.org/wiki/Cleat_(nautical)"""
alt = ("3D animation of a cam buckle on an orange strap over a wooden crate, with a voiceover. Under the question Why can't it slip back? the tail is pulled and the strap slides, then the load pulls back and the strap holds. "
       "The near side wall is removed: inside are a gold toothed cam on a pin, a small blue spring and the strap on the base plate. "
       "1, a spring pushes the cam: a green arrow turns the cam down until its teeth pinch the strap. "
       "2, pull the tail: an orange arrow pulls the strap, the teeth are dragged forward, the cam tips up and a GAP bar fills; the strap slides through. "
       "3, pull back: a red arrow pulls the strap toward the load, the teeth are dragged back, the cam swings down into a smaller gap and a SQUEEZE bar fills: harder pull, harder squeeze. "
       "4, press the tab: a thumb presses the cam's tab, the teeth lift off and the strap lets go. "
       "The payoff reads Pulling back only swings the cam tighter while the bite replays; the view returns to the outside, a follow line appears and the video loops.")
on = ['INSIDE IT', "WHY CAN'T IT", 'SLIP BACK?', 'PULL: IT SLIDES', 'NOW PULL IT BACK...', 'BACK? IT HOLDS!', 'SIDE WALL REMOVED', 'A SPRING PUSHES THE CAM', 'SPRING', 'CAM', 'TEETH', 'STRAP', 'TAB', 'TEETH PINCH THE STRAP',
      'PULL THE TAIL: IT TIPS UP', 'PULL THE TAIL', 'CAM TIPS UP', 'GAP', 'SQUEEZE', 'THE STRAP SLIDES THROUGH', 'PULL BACK: IT BITES', 'LOAD PULLS BACK', 'TEETH SWING DOWN: SMALLER GAP', 'HARDER PULL = HARDER SQUEEZE',
      'PRESS THE TAB TO RELEASE', 'PRESS THE TAB', 'TEETH LIFT', 'TEETH UP: THE STRAP LETS GO', 'PULLING BACK ONLY', 'SWINGS THE CAM TIGHTER', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p123', track='A', group='E', slot='2026-12-25T17:00 Europe/London', topicKey='cam buckle',
  topicKeyLine='topic key: cam buckle (synonyms: cam strap, cam buckle strap, cam tie-down, cinch strap, toothed cam buckle) - not in learnings/topics-used.md (checked the full table + not-published + in-progress lists; nearest: p119 pipe wrench = self-tightening hook jaw, p111 caulk gun = tilted grip plate, p048 ratchet wrench = pawl; a-042: the object counts)',
  outlier='scorecard rule 1 (hand-held object, "why can\'t it slip back" one-way question; learning 17-22 Dec: open mechanism on a bench, cut view); our own model, script, words and sound',
  topic='Cam buckle strap: a spring presses a toothed cam on a pin onto the webbing; pulling the tail drags the teeth and tips the cam up so the strap slides; a pull from the load drags the teeth the other way and swings the cam down into a smaller gap (its radius grows toward the tail side), so it squeezes harder; the thumb tab lifts the cam to release.',
  hook="WHY CAN'T IT / SLIP BACK?", title="Why Can't a Cam Strap Slip Back? 🔒",
  principle='Self-energizing cam: the cam contact radius grows as the cam turns toward the load side (log-spiral-like profile, pressure angle ~22 deg in the model), so friction from a backward strap pull turns the cam into a smaller gap and raises the clamp force with the load; a forward pull turns it out of the gap.',
  tests='none (E after p119 E, p120 V, p121 E, p122 V)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://safeandtie.com/blogs/cargo-control/cam-buckle-straps-guide', 'https://rollercam.com/blogs/news/cam-straps-and-ratchet-straps-are-not-the-same', 'https://patents.google.com/patent/US4373234A/en', 'https://en.wikipedia.org/wiki/Cleat_(nautical)'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
