import json
caption = ("Why Doesn't a Trailer Pop Off the Ball? 🚚\nGuess: a magnet, a clamp, or just its weight? 👇\nSend this to someone who tows a boat\n"
           "Follow @whyloop.hq for a new machine every day\n#trailer #towing #howitworks #engineering #mechanism")
first = """Answer: a clamp 🚚

The coupler on the trailer tongue is a socket that sits over the hitch ball. In a common lever-type coupler, the back side of the socket is open.

1. Pull the pin and lift the lever: a steel ball clamp slides back out of the way, so the socket can go onto the ball or lift right off it.
2. Close the lever: the clamp slides forward into that open side, under the ball's widest part. The way out is now smaller than the ball.
3. On a bump, the coupler can jump up a little, but the clamp hits the lower curve of the ball and stops it.
4. A safety pin (or a lock) through the lever keeps it from opening, so the clamp can't slide back.

That's also why the ball must be the size stamped on the coupler: on a smaller ball, the latch can close and the coupler can still jump off.

(Simplified 3D model, slowed down; the gap between the clamp and the ball is drawn bigger: a well-adjusted coupler sits snug. Designs differ: some use a pivoting jaw, a hand wheel or a self-latching pin instead of a sliding clamp.)

Sources:
US 4,763,917, Trailer coupler with improved ball clamp (the rear side of the socket is open and closed by a ball clamp that moves back and forth between a clamped position holding the ball in the socket and a released position): https://patents.justia.com/patent/4763917
NC Trailers, Trailer couplers explained (a jaw inside the socket closes under the ball; a safety pin through the latch keeps the handle from opening on the road): https://www.nctrailers.com/blog/trailer-couplers-explained-types-inspection-and-when-to-replace-one
RAM Trailer Products, coupler instruction sheet (the ball clamp must be on the bottom curve of the hitch ball): https://ramtrailerproducts.com/wp-content/uploads/2022/11/Coupler-Instruction-Sheet-100411.pdf
etrailer, How does a trailer hitch coupler work? (the latch must be on the bottom half of the ball to lock in place): https://www.etrailer.com/faq-how-does-trailer-hitch-coupler-work.aspx
TowEngine, Trailer coupler (use only the stamped ball size; a 2 inch ball can close in a 2-5/16 coupler and then jump off): https://towengine.com/trailer-coupler"""
alt = ("3D animation of a trailer coupler on a chrome hitch ball behind a truck, with a voiceover. Under the question Why doesn't it pop off? an arrow labelled Bump! pushes the trailer tongue up and the coupler jolts but stays on the ball. "
       "The near half fades away for a cut view: the socket and the tongue are cut in red, and a yellow steel clamp sits under the back of the ball. "
       "1, open: it lifts off. A safety pin is pulled out, the red lever lifts, and a link slides the clamp back, labelled Clamp slides back; the coupler lifts right off the ball, then comes back down, labelled The ball goes in. "
       "2, close: clamp under the ball. The lever goes down and the clamp slides forward under the ball; a dashed line marks the ball's widest part, labelled The clamp is below it; a white bar shows the ball's width and a shorter orange bar below it the way out, labelled Way out < ball. "
       "3, bump: the clamp stops it. Bump arrows push the coupler up a little, the clamp hits the lower curve of the ball and it stops, labelled Clamp hits the ball: stop; the gap is drawn bigger. "
       "4, a pin locks the lever: the safety pin slides back through the lever, labelled The lever can't lift, so the clamp can't slide back. "
       "The payoff reads A clamp under the ball, it can't fit back out; the view returns to the outside, a follow line appears and the video loops.")
on = ['INSIDE IT', "WHY DOESN'T IT", 'POP OFF?', 'BUMP!', 'OPEN: IT LIFTS OFF', 'CUT VIEW', 'PIN OUT', 'LEVER UP', 'CLAMP SLIDES BACK', 'BALL', 'IT LIFTS RIGHT OFF', 'THE BALL GOES IN',
      'CLOSE: CLAMP UNDER THE BALL', 'LEVER DOWN', 'CLAMP', 'WIDEST PART', 'THE CLAMP IS BELOW IT', 'WAY OUT', 'WAY OUT < BALL', 'BUMP: THE CLAMP STOPS IT', 'THE COUPLER JUMPS UP', 'CLAMP HITS THE BALL: STOP',
      'GAP DRAWN BIGGER', 'A PIN LOCKS THE LEVER', 'SAFETY PIN', 'PIN IN', "THE LEVER CAN'T LIFT", "SO THE CLAMP CAN'T SLIDE BACK", 'A CLAMP UNDER THE BALL', "IT CAN'T FIT BACK OUT", 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p120', track='A', group='V', slot='2026-12-22T17:00 Europe/London', topicKey='trailer coupler',
  topicKeyLine='topic key: trailer coupler (synonyms: hitch coupler, ball coupler, tow ball coupling, trailer hitch latch, ball clamp) - not in learnings/topics-used.md (checked the full table + not-published + in-progress lists; nearest: p041 hydraulic jack, p118 door check, p116 hood safety catch = different mechanisms)',
  outlier='scorecard rule 2 (V every 3rd Reel; "why doesn\'t it come off / lock" question); learning 18 Dec (V: exterior only as 2-3 s context, the story in the cut view); our own model, script, words and sound',
  topic='Trailer ball coupler: the socket is open at the rear; the lever slides a ball clamp forward under the ball\'s widest part so the opening is smaller than the ball; on a bump the coupler rises only until the clamp meets the ball\'s lower curve; a safety pin keeps the lever closed.',
  hook="WHY DOESN'T IT / POP OFF?", title="Why Doesn't a Trailer Pop Off the Ball? 🚚",
  principle='Geometric capture: a retaining part (ball clamp) is moved under the sphere\'s equator, so the opening the ball would have to pass through is smaller than its diameter; vertical separation forces only press the clamp against the lower hemisphere.',
  tests='none (V after p117 E, p118 V, p119 E)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://patents.justia.com/patent/4763917', 'https://www.nctrailers.com/blog/trailer-couplers-explained-types-inspection-and-when-to-replace-one', 'https://ramtrailerproducts.com/wp-content/uploads/2022/11/Coupler-Instruction-Sheet-100411.pdf', 'https://www.etrailer.com/faq-how-does-trailer-hitch-coupler-work.aspx', 'https://towengine.com/trailer-coupler'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
