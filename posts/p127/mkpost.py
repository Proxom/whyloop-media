import json, re
caption = ("Why Won't a Backpack Buckle Pull Apart? 🎒\nGuess: a magnet, a spring, or the shape? 👇\nSend this to someone who clips one every day\n"
           "Follow @whyloop.hq for a new machine every day\n#buckle #backpack #howitworks #engineering #mechanism")
first = """Answer: the shape 🎒

A side-release buckle (the plastic clip on backpacks, bags and pet collars) has two halves:

1. The plug has two springy arms, with a guide bar between them. Each arm ends in a hook.
2. Going in: the front of each hook is a slope. The edge of the socket slides along the slope and bends the arm in, so the hook can get past.
3. Past the edge, the arm springs back out into a window in the side of the socket. That's the click.
4. Pulling: the back of each hook is flat, straight across the pull. So pulling only presses that flat back harder against the edge of the window. There is no slope to turn the pull into a sideways push, so nothing bends the arms in, and the buckle holds.
5. To open it, you squeeze both hooks in with your fingers. Now they clear the edge, and the plug slides out.

A slope to get in, a flat back to stay in.

(Simplified 3D view with the top removed, slowed down and drawn bigger: in a real buckle the arms bend only about a millimeter. Designs differ between buckles.)

Sources:
US 6226844 B1, Quick release buckles (a typical side release buckle: the spring arms expand into release openings, a shoulder on each arm engages the edge of the opening; pressing the spring arms together lets the halves separate): https://patents.justia.com/patent/6226844
KapyCAD Academy, 3D printed buckles and strap adjusters (the hook's retaining face sits at 90 degrees to the pull, so the strap tension never pushes it toward release; going in, sloped ramps bend the arms and each hook springs into its window; squeezing opens it): https://kapycad.com/en/academy/joints/buckles-and-straps
Crafti, Side-release webbing buckle (male prongs flex inward as they enter the receiver, then spring out behind shoulders in the side windows; released by pinching both prongs): https://crafti.com/connection-types/side-release-webbing-buckle"""
alt = ("3D animation of a black plastic side-release buckle with a gray plug on a black strap, lying on blue backpack fabric, with a voiceover. The plug clicks into the socket and a PULL arrow tugs the strap, but it won't come out, under the question It clicks in, why not out? "
       "Then the top of the socket is removed, drawn bigger: 1, the plug has two springy arms, glowing blue, each ending in a hook. 2, as it goes in, the orange slope on the front of each hook slides along the red-labeled edge of the socket and an orange arrow shows the edge pushing the arm in; the arms bend. "
       "3, past the edge the arms spring back out into the side windows: click. 4, a PULL arrow pulls the plug; the flat back of each hook, marked green, presses against the edge, a green arrow marked edge pushes back points straight back, and a dashed line shows the arm stays put: no sideways push, no bend. "
       "5, arrows squeeze both hooks in, a PULL arrow draws the plug out, and the arms spring straight again. The payoff card reads A slope to get in, a flat back to stay in while it clicks in again; the outside view returns, the buckle is squeezed open with a follow line and the video loops.")
on = ['INSIDE IT', 'IT CLICKS IN.', 'WHY NOT OUT?', 'CLICK!', 'PULL', "WON'T COME OUT", 'SIDE-RELEASE BUCKLE', 'TOP REMOVED, SIMPLIFIED', 'EDGE', 'EDGE PUSHES BACK', 'SPRINGY ARM', 'HOOK', 'SLOPE', 'THE SLOPE BENDS THE ARM IN',
      'WINDOW', 'CLICK: IT SPRINGS OUT', 'FLAT BACK', 'ARM STAYS PUT', 'NO SIDEWAYS PUSH = NO BEND', 'SQUEEZE', 'HOOKS SLIP PAST THE EDGE', 'A SLOPE TO GET IN,', 'A FLAT BACK TO STAY IN',
      'TWO SPRINGY ARMS', 'IN: THE SLOPE BENDS IT', 'PAST THE EDGE: CLICK', 'PULL: THE FLAT BACK CATCHES', 'SQUEEZE TO LET GO', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
src = ['https://patents.justia.com/patent/6226844', 'https://kapycad.com/en/academy/joints/buckles-and-straps', 'https://crafti.com/connection-types/side-release-webbing-buckle']
P = dict(id='p127', track='A', group='E', slot='2026-12-29T17:00 Europe/London', topicKey='side-release buckle',
  topicKeyLine='topic key: side-release buckle (synonyms: backpack buckle, quick-release buckle, plastic buckle, parachute/clip buckle, snap buckle) - not in learnings/topics-used.md (checked all 113 rows incl. not-published + in-progress lists: 0 rows for buckle clip / side release; nearest: p123 cam buckle (different object: toothed cam strap), p107 hose quick connector (springy claws, different object; a-042: the object counts), p052/p053 seatbelt (retractor lock, not the buckle))',
  outlier='scorecard rule 1+2 (E turn; held-every-day object + why does it click / hold question); our own model, script, words and sound',
  topic='Side-release buckle: two springy arms on the plug end in hooks; the hook front is a 34 deg slope that the socket edge rides to bend the arm in; past the edge the arm springs out into the side window; the hook back is flat (90 deg to the pull) so pulling cannot bend the arm; squeezing the hooks releases it.',
  hook='IT CLICKS IN. / WHY NOT OUT?', title="Why Won't a Backpack Buckle Pull Apart? 🎒",
  principle='Hook = polygon (14,7)-(19,7)-(19,12)-(14,19.5) per arm; housing lip x 15..19, y 0..7; bend needed solved by bisection (shapely) at every frame; at m = -0.05 the hook needs the full 4.0 mm at once (flat back), at the slope it grows gradually 0 -> 4 mm over 6 mm of travel.',
  tests='none (E after p126 V; rotation max 3 in a row kept)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo, sources=src)
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
