import json, re
caption = ("Why Do You Have to Pedal to Change Gear? 🚲\nGuess: the cable, a spring, or the teeth? 👇\nSend this to someone who rides a bike every day\n"
           "Follow @whyloop.hq for a new machine every day\n#bike #cycling #howitworks #engineering #mechanism")
first = """Answer: the teeth 🚲

A bike's rear derailleur never lifts the chain onto a cog by itself. It only steers:

1. The chain runs on one cog of the cassette (the stack of cogs on the back wheel).
2. Below it, the derailleur feeds the chain in through a small guide wheel (the guide pulley). A second wheel below it, the tension pulley, keeps the chain tight.
3. Click the shifter: the cable pulls the derailleur's parallelogram sideways, so the guide wheel moves under the next, bigger cog.
4. If the pedals are still, the chain doesn't move, so nothing changes: it just runs at an angle from the guide wheel to the old cog.
5. Pedal: the chain now runs onto the cassette at an angle, and the teeth of the bigger cog catch it, a few links at a time, until it runs on the new cog.
6. Shifting back the other way, the cable lets go and a spring in the derailleur pulls it back. Again, the chain only drops down while you pedal.

The derailleur only steers. Pedaling moves the chain over.

(Simplified 3D view: 5 cogs instead of 9 to 12, drawn farther apart and slowed down. Real cogs also have shaped teeth and ramps that help the chain climb.)

Sources:
Wikipedia, Derailleur (derailleurs require the chain to be moving to shift; guide pulley and tension pulley; high normal: the spring returns the chain to the smallest sprocket): https://en.wikipedia.org/wiki/Derailleur
Park Tool, How a Rear Derailleur Works (parallelogram linkage; the cable is pulled to move the cage inward; a return spring moves it back; the guide pulley guides the chain to the sprockets): https://www.parktool.com/en-us/blog/repair-help/how-a-rear-derailleur-works
Sheldon Brown, Derailer Adjustment (the derailleur pushes the chain sideways so it runs at an angle onto the sprocket, then it lands on the next one): https://sheldonbrown.com/derailer-adjustment.html"""
alt = ("3D animation with a voiceover. The back wheel of a red bike: a stack of silver cogs, a chain, and below it the derailleur with two small black wheels in a see-through cage, under the question Click the shifter, why must you pedal? A red circle marks the upper guide wheel; the chain starts moving and climbs onto a bigger cog: pedal, it shifts. "
       "Then: 1, the chain runs on one cog; labels show the cog, the chain, the guide wheel and the derailleur. "
       "2, an arrow shows the cable pulling; the derailleur and its guide wheel slide sideways under the bigger cog, which glows blue; a dashed ring marks where the guide wheel was, with a note that the cogs are drawn wider apart. The pedals are still, so the chain only runs at an angle from the guide wheel up to the old cog: pedals still, no shift. "
       "3, close up: the chain starts moving; a ring marks where it meets the bigger cog, and the teeth catch it link by link, the links that have moved over glowing orange. "
       "The payoff card reads It only steers. Pedaling shifts it, while the derailleur slides back and the chain drops to the smaller cog as it moves. The chain stops, the shifter clicks again, a follow line appears and the video loops.")
on = ['INSIDE IT', 'CLICK THE SHIFTER.', 'WHY MUST YOU PEDAL?', 'PEDAL → IT SHIFTS', 'COG', 'CHAIN', 'GUIDE WHEEL', 'DERAILLEUR', 'CABLE PULLS', 'BIGGER COG', 'AT AN ANGLE',
      'PEDALS STILL: NO SHIFT', 'WAS HERE', 'COGS DRAWN WIDER APART', 'CAUGHT, LINK BY LINK', 'PEDALING', 'CHAIN ON ONE COG', 'CABLE PULLS IT OVER', 'PEDAL: TEETH CATCH IT', 'IT ONLY STEERS.', 'PEDALING SHIFTS IT.',
      'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
src = ['https://en.wikipedia.org/wiki/Derailleur', 'https://www.parktool.com/en-us/blog/repair-help/how-a-rear-derailleur-works', 'https://sheldonbrown.com/derailer-adjustment.html']
P = dict(id='p132', track='A', group='V', slot='2027-01-03T17:00 Europe/London', topicKey='rear derailleur',
  topicKeyLine='topic key: rear derailleur (synonyms: derailer, bike gears, gear shifter, cassette shifting, jockey/guide pulley) - not in learnings/topics-used.md (checked 120 rows incl. not-published + in-progress lists: 0 rows for derailleur / cassette / sprocket / bike gear shift; nearest: p059 car gearbox synchro (different object and mechanism), p124 chain quick link (chain joining, not shifting), p073 bike v-brake, p004/p051 freewheel)',
  outlier='scorecard rules 1+2 (V turn; bike, touched every ride + why must you pedal question); our own model, script, words and sound',
  topic='Bike rear derailleur: the cable pulls a parallelogram that moves the guide pulley under the next cog; the chain only moves onto the new cog while it moves, because the teeth of the new cog catch the chain as it runs in at an angle. No pedaling, no shift.',
  hook='CLICK THE SHIFTER. / WHY MUST YOU PEDAL?', title='Why Do You Have to Pedal to Change Gear? 🚲',
  principle='Cassette 12-15-18-21-24T, 12.7 mm pitch, cogs drawn 9.6 mm apart (real ~4.8 mm, shown on screen); guide/tension pulleys 11T. Links on the cassette turn rigidly with it (the cassette turns at chain speed / radius of the cog at the exit); the entry side is fed at the entry cog speed, the cage takes up the difference. A shift is recorded only while the chain moves and the guide wheel sits under another cog; the next 7 links cross over (lift over the tips, turn, slide, drop).',
  tests='none (V after p129 E / p130 V / p131 E; max 3 in a row kept)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo, sources=src)
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
