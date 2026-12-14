import json
caption = ("Why Doesn't a Kickstand Fall Down While You Ride? 🚲\nGuess: a magnet, a lock, or a spring? 👇\nSend this to someone who rides a bike\n"
           "Follow @whyloop.hq for a new machine every day\n#bike #cycling #howitworks #engineering #mechanism")
first = """Answer: one spring, and where its pull passes the pivot 🔧

A kickstand leg turns on a pivot bolt. A spring is hooked between the frame bracket and a small tab on the leg, and it is always stretched, always pulling.

1. Leg up: the spring's line of pull runs just above the pivot, so it turns the leg up and holds it against its stop. Bumps can't shake it down.
2. Kick it down: the leg turns, the spring stretches a little more, and its line of pull moves toward the pivot.
3. Dead center: the line passes right through the pivot. The spring is stretched the most and pulls neither way.
4. Push it a little past: now the line runs below the pivot, so the same spring snaps the leg down and holds it there, on the ground.
Kick it back up and the same thing happens the other way. It's called an over-center (or toggle) spring.

(Simplified 3D model, the snap shown in slow motion. Real kickstands differ: many use a spring like this one, some add a separate detent, and some hide the spring inside the mount.)

Sources:
Wikipedia, Kickstand (a spring that is stretched when the kickstand is partway deployed and less stretched when it is stowed or all the way deployed, or a separate detent): https://en.wikipedia.org/wiki/Kickstand
US Patent 1,584,096, Leaning support for motor cycles (once the spring is placed over dead center, it pulls the supporting leg into position): https://patents.google.com/patent/US1584096A
US Patent 4,241,933, Side support for motorcycle (the spring's connection point lies beyond dead center in the parked position and ahead of it in the riding position): https://patents.google.com/patent/US4241933A/en"""
alt = ("3D animation of the rear half of a teal bicycle on a concrete floor, seen from the side, with a voiceover. Under the question Why doesn't it fall down? a white arrow kicks the silver kickstand leg down "
       "and it snaps onto the ground, with a red circle on the spring near the pedal. "
       "1, the spring pulls it up: a close-up of the folded kickstand under the frame, labelled Spring, Pivot and Leg. A yellow dashed line along the spring passes above the pivot dot and a yellow curved arrow turns the leg up, labelled Pull above the pivot. The bike jolts over bumps and the leg stays up, labelled Bumps: stays up. "
       "2, kick it: the spring stretches. An arrow labelled Kick slowly pushes the leg down, the spring glows and stretches, and the dashed line moves toward the pivot until it runs straight through it, labelled Dead center. "
       "3, past center: it snaps down. The leg is pushed a little further, the line drops below the pivot and turns orange, and in slow motion the leg snaps down onto the floor, labelled Pull below the pivot and Held down. "
       "The payoff reads One spring holds it up and down, the leg is kicked back up and snaps under the frame, a follow line appears and the video loops.")
on = ['INSIDE IT', "WHY DOESN'T IT", 'FALL DOWN?', 'THE SPRING PULLS IT UP', 'SPRING', 'PIVOT', 'LEG', 'PULL ABOVE THE PIVOT', 'BUMPS: STAYS UP', 'KICK IT: THE SPRING STRETCHES', 'KICK',
      'SPRING STRETCHES', 'DEAD CENTER', 'PAST CENTER: IT SNAPS DOWN', 'SLOW MOTION', 'PULL BELOW THE PIVOT', 'HELD DOWN', 'ONE SPRING HOLDS IT', 'UP AND DOWN', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p114', track='A', group='V', slot='2026-12-16T17:00 Europe/London', version='v1 (14 Dec 2026)', topicKey='kickstand',
  topicKeyLine='topic key: kickstand (synonyms: bike kickstand, side stand, prop stand, over-center / toggle spring) - not in learnings/topics-used.md (checked 91 table lines + not-published and in-progress lists; no stand / kickstand / over-center row)',
  outlier='scorecard 14 Dec: V topics lead likes per 1,000 views; rotation (6 E in a row since 9 Dec); our own model, script, words and sound',
  topic='Bike kickstand: an always-stretched spring between the frame bracket and a tab on the leg; its line of pull passes above the pivot when the leg is up and below it when the leg is down, so the same spring holds both positions (over-center).',
  hook="WHY DOESN'T IT / FALL DOWN?", title="Why Doesn't a Kickstand Fall Down While You Ride? 🚲",
  principle='Over-center spring: the spring torque on the leg is (B-P) x F; its sign flips when the spring line A-B crosses the pivot P (dead center, spring longest), so the leg is pulled to whichever stop it is nearer to.',
  tests='TEST E (V every 3rd Reel) Reel 1; TEST D send line kept in the caption (concluded: no shares effect)',
  caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://en.wikipedia.org/wiki/Kickstand', 'https://patents.google.com/patent/US1584096A', 'https://patents.google.com/patent/US4241933A/en'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
