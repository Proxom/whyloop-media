import json
caption = ("Why Does the Hood Only Pop Up This Far? 🚗\nGuess: a stuck latch, or on purpose? 👇\nSend this to someone who always fumbles for the hood release\n"
           "Follow @whyloop.hq for a new machine every day\n#cars #howitworks #engineering #mechanism #carsofinstagram")
first = """Answer: on purpose. It's a second latch 🚗

Most front-opening car hoods have two latches.

1. The main latch: a U-shaped striker under the hood is gripped by a latch on the front of the car. The handle inside the car pulls a cable, the main latch lets go, and a spring pops the hood up a little.
2. The safety catch: a second, spring-loaded hook catches the hood right there, partly open.
3. Why? If the main latch ever let go while you were driving (pulled by mistake, or a fault), the wind could lift a front-opening hood and throw it up over the windshield, blocking your view. The safety catch stops it after a short gap.
4. It doesn't respond to the handle inside. You open it by hand at the front: feel under the front edge for the catch lever, push it (sideways, up or in, depending on the car), and lift.

In the US, this is required by federal safety standard FMVSS 113 for front-opening hoods that would block the driver's view when open.

(Simplified 3D model, slowed down; the front of the car is shown cut open from the side. Real latches differ: on many cars the safety hook is part of the latch and catches the striker itself, and some cars release both latches from inside with a second pull.)

Sources:
eCFR, 49 CFR 571.113, Standard No. 113, Hood latch system (S4.2: a front opening hood which, in any open position, partially or completely obstructs a driver's forward view through the windshield must be provided with a second latch position on the hood latch system or with a second hood latch system): https://www.ecfr.gov/current/title-49/section-571.113
NHTSA interpretation nht92-9.53 (a front opening hood that unlatched while driving could fly open and block the driver's view through the windshield): https://www.nhtsa.gov/interpretations/nht92-953
US 2013/0049403 A1, Dual action hood latch assembly (cable-released primary latch, pop-up spring, secondary latch holds the hood partly open so it cannot fly open while driving; usually released by hand at the front): https://patents.justia.com/patent/20130049403"""
alt = ("3D animation of the front of a blue car, with a voiceover. Under the question Why only this far? the hood pops up a little and stops with a jolt, with a red circle on the gap at its front edge. "
       "Cut view from the side: 1, pull the handle: it lets go. The main latch, a round steel fork, holds the striker bar under the hood; an arrow pulls the cable from the handle, the fork turns and pushes the bar up and out, and a glowing spring pushes the hood up. "
       "2, a second hook catches it: a yellow safety hook hanging from the hood rises under a fixed ledge and is caught there, labelled Safety hook, Ledge and Caught. "
       "3, why? So it can't fly up: a wide shot of the car side with wind streaks; a dashed red outline shows the hood flipping up toward the windshield, labelled Without the hook; then close up, the wind jolts the hood and the hook holds. "
       "4, to open: push the lever: an arrow pushes the hook's lever at the front, the hook swings free of the ledge and the hood lifts. "
       "The payoff reads Two latches: it can't fly open; the hood shuts, the hook slides past the ledge and snaps under it, a follow line appears and the video loops.")
on = ['INSIDE IT', 'WHY ONLY', 'THIS FAR?', 'CUT VIEW', 'PULL THE HANDLE: IT LETS GO', 'MAIN LATCH', 'STRIKER', 'CABLE FROM THE HANDLE', 'SPRING', 'A SECOND HOOK CATCHES IT', 'SAFETY HOOK', 'LEDGE', 'CAUGHT',
      "WHY? SO IT CAN'T FLY UP", 'WIND AT SPEED', 'WITHOUT THE HOOK', 'THE HOOK HOLDS', 'TO OPEN: PUSH THE LEVER', 'LEVER', 'PUSH', 'SWINGS FREE', 'TWO LATCHES:', "IT CAN'T FLY OPEN", 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p116', track='A', group='V', slot='2026-12-18T17:00 Europe/London', topicKey='hood safety catch',
  topicKeyLine='topic key: hood safety catch (synonyms: hood latch, bonnet catch, secondary hood latch, hood release) - not in learnings/topics-used.md (checked 104 lines incl. not-published + in-progress lists; nearest: p088 gas strut (unpublished, holds an open hood/tailgate up) and p067 gate latch = different object and mechanism)',
  outlier='scorecard rule 2 (every 3 Reels at least 1 V; everyday car moment + why does it stop/lock); our own model, script, words and sound',
  topic='Car hood safety catch: the cabin lever releases the main latch and a spring pops the hood up, but a second spring-loaded hook catches it under a ledge after a short gap, so the hood cannot fly up over the windshield if the main latch lets go while driving; it is released by hand at the front.',
  hook='WHY ONLY / THIS FAR?', title='Why Does the Hood Only Pop Up This Far? 🚗',
  principle='Two independent latches in series: releasing the primary (cable) lets the pop-up spring lift the hood only until the secondary hook meets its ledge; the secondary can only be released by a separate manual action at the front (FMVSS 113 S4.2).',
  tests='none (V turn: every 3 Reels at least 1 V; after E carabiner, V kickstand, E safety pin)',
  caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://www.ecfr.gov/current/title-49/section-571.113', 'https://www.nhtsa.gov/interpretations/nht92-953', 'https://patents.justia.com/patent/20130049403'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
