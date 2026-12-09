import json
caption = ("What Holds a Hook Up in the Ceiling? 🪝\nGuess: glue, or something hidden above? 👇\nSend this to someone who wants to hang a plant\n"
           "Follow @whyloop.hq for a new machine every day\n#howitworks #diy #engineering #mechanism #homeimprovement")
first = """Answer: spring-loaded wings above the ceiling 🦋

This is a toggle bolt. On the end of the bolt is a little nut with two metal wings hinged on it, and a spring that pushes the wings open.

1. Fold the wings back along the bolt, and it fits through a drilled hole.
2. Once the wings are through, the spring snaps them open above the drywall.
3. Pull down to hold the wings against the board and turn the hook. The bolt screws up through the nut until the hook is tight against the ceiling, so the board is clamped between the hook and the wings.

Now the open wings are much wider than the hole. For a 1/4 inch toggle bolt the hole is 5/8 inch (about 16 mm), but the open wings span about 1 1/2 inches (about 38 mm). So it can't pull back through the hole, and the wings spread the load over more of the board.

Bonus: unscrew the bolt and the wings drop off inside the ceiling.

(Simplified 3D model, cut in half; the turning is sped up. Always check the weight rating for your anchor and your ceiling.)

Sources:
DEWALT, Toggle Bolt tech page (fold the wings back and insert until they spring open; pull back while tightening; 1/4 inch: 5/8 inch hole, 1 1/2 inch wing clearance): https://anchors.dewalt.com/anchors/_documents/uploads/DWANF_ToggleBolt-TP-EN-rC_DDS1.pdf
The New York Times, Home Clinic, 1983 (wings hinged to a nut; built-in springs open them; tightened, they lock against the back of the wall): https://www.nytimes.com/1983/10/23/nyregion/home-clinic-an-anchoring-device-that-works-in-hollow-or-solid-walls.html
HGTV (once inserted you cannot pull the toggle back through the drywall; used for ceiling hooks): https://www.hgtv.com/how-to/home-improvement/how-to-use-drywall-anchors--molly-bolts-and-toggle-bolts
JLC, Hollow-Wall Fasteners (unscrew the bolt and the wings drop into the cavity): https://www.jlconline.com/wp-content/uploads/sites/4/1991/hollow-wall-fasteners-tcm96-1150542.pdf"""
alt = ("3D animation of a brass ceiling hook held by a toggle bolt, with a voiceover. Under the question What holds it up there? two metal wings on a threaded bolt snap open above a drywall ceiling, "
       "with a red circle around them. Then the room view: a white ceiling with a hole and the hook below it, and the front of the ceiling fades away to show it cut in half. "
       "1, folded, it fits the hole: labels show the Ceiling (drywall), the Hole, the Folded wings and the Hook, and a white arrow pushes the folded wings up through the hole. "
       "2, a spring snaps the wings open: above the board, the small springs on the hinge glow yellow and the wings swing out flat, labelled Spring and Wings open. "
       "3, pull down plus turn: it clamps. An arrow pulls the hook down so the wings sit on top of the board, a yellow arrow turns the hook, the bolt screws up until the hook's round base is tight under the ceiling, labelled Clamped. "
       "4, wings wider than the hole: a white arrow pulls on the hook, green rings mark where the wings press on the board, and two bars compare Wings: 38 mm with Hole: 16 mm. "
       "The payoff reads Wings spread wide, it can't pull through, a follow line appears and the video loops.")
on = ['INSIDE IT', 'WHAT HOLDS IT', 'UP THERE?', 'FOLDED, IT FITS THE HOLE', 'CEILING (DRYWALL)', 'HOLE', 'FOLDED WINGS', 'HOOK', 'A SPRING SNAPS THE WINGS OPEN', 'SPRING', 'WINGS OPEN',
      'PULL DOWN + TURN: IT CLAMPS', 'TURN THE HOOK', 'CLAMPED', 'WINGS WIDER THAN THE HOLE', 'PULL', 'WINGS: 38 MM', 'HOLE: 16 MM', 'WINGS SPREAD WIDE', "IT CAN'T PULL THROUGH", 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p110', track='A', group='E', slot='2026-12-11T17:00 Europe/London', topicKey='toggle bolt',
  topicKeyLine='topic key: toggle bolt (synonyms: spring toggle, wing toggle, butterfly anchor, hollow-wall anchor, swag hook toggle) - not in learnings/topics-used.md (checked 98 rows incl. not-published + in-progress lists; p056 toggle switch, p080 butterfly can opener and wing corkscrew are different objects/mechanisms)',
  outlier='scorecard 7 Dec rule 1 (everyday hidden part + why does it hold; moving first frame); our own model, script, words and sound',
  topic='Spring toggle bolt with a swag hook in a drywall ceiling: folded wings pass through the hole, a spring opens them above the board, pulling down and turning the bolt clamps the board between hook and wings; the open wings are wider than the hole so it cannot pull through.',
  hook='WHAT HOLDS IT / UP THERE?', title='What Holds a Hook Up in the Ceiling? 🪝',
  principle='A trunnion nut with spring-loaded hinged wings is pushed through the hole folded; the springs open the wings behind the board; tightening the bolt draws the bolt head and the wings together, clamping the board; the opened wing span exceeds the hole diameter, so axial load bears on the back of the board instead of pulling through.',
  tests='TEST D (send line in the caption): Reel 1 of 3; TEST C not used',
  caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://anchors.dewalt.com/anchors/_documents/uploads/DWANF_ToggleBolt-TP-EN-rC_DDS1.pdf', 'https://www.nytimes.com/1983/10/23/nyregion/home-clinic-an-anchoring-device-that-works-in-hollow-or-solid-walls.html',
           'https://www.hgtv.com/how-to/home-improvement/how-to-use-drywall-anchors--molly-bolts-and-toggle-bolts', 'https://food52.com/story/17913-how-to-hang-pendant-bulbs-and-more-from-your-ceiling',
           'https://www.jlconline.com/wp-content/uploads/sites/4/1991/hollow-wall-fasteners-tcm96-1150542.pdf', 'https://www.hunker.com/12119794/how-to-install-toggle-bolts'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
