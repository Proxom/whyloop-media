import json
caption = ("Why Does a Pipe Wrench Grip Harder? 🔧\nGuess: a spring, a magnet, or your own pull? 👇\nSend this to someone who calls it a Stillson\n"
           "Follow @whyloop.hq for a new machine every day\n#howitworks #engineering #mechanism #tools #plumbing")
first = """Answer: your own pull 🔧

A pipe wrench (Stillson wrench) has two toothed jaws: the heel jaw, fixed to the handle, and the hook jaw on top, which you set with the knurled nut.

1. The hook jaw is loose on purpose: together with its frame it can tip a little on a pin.
2. Set the jaws a little wider than the pipe. Pull the handle, and it turns on that pin, which tips the hook jaw down, so the jaws close and the hard teeth bite into the pipe.
3. Your pull is what closes the jaws, so the harder you pull, the harder it squeezes. That's why it holds round, smooth or rusty pipe that an ordinary wrench would slip on.
4. Push the handle back, and the jaw rocks open: the teeth slide around the pipe, so you can grab again. It only grips in one direction (the way the hook jaw points).

In Daniel Stillson's 1869 patent, the frame that holds the hook jaw is pinned to the handle, a spring holds it in place, and a stop keeps the jaws from crushing the pipe. Most modern wrenches let the hook jaw rock in its housing instead; the idea is the same.

(Simplified 3D model, slowed down; the gap and the rocking are drawn bigger than on a real wrench.)

Sources:
Wikipedia, Pipe wrench (intentional play lets the jaw bind on the pipe; forward pressure on the handle pulls the jaws tighter): https://en.wikipedia.org/wiki/Stillson_wrench
US 95,744, D. C. Stillson, 1869 (the handle pressed forward turns on its pivot and shuts the jaws; a stop prevents crushing; removing the pressure releases the pipe): https://patentimages.storage.googleapis.com/24/33/55/3fa81a64ad8681/US95744.pdf
BuildWiz, Pipe wrenches (the harder you pull, the tighter it grips; leave a small gap; grips in one direction only): https://www.buildwiz.uk/knowledge/tools/plumbing-tools/pipe-wrench
Midland Tool, What Is a Pipe Wrench? (self-tightening jaws; it releases when you reverse direction): https://www.midlandtool.com/blog/21338/what-is-a-pipe-wrench-types-sizes-how-to-use"""
alt = ("3D animation of a pipe wrench with a red handle gripping a steel pipe that stands up out of a floor flange on a wooden workbench, seen from above, with a voiceover. Under the question Why does it grip harder? an arrow pulls the handle, the jaws close on the pipe and the pipe turns, then the wrench swings back. "
       "1, the top jaw is loose: the hook jaw and its frame glow as one part, labelled Top jaw + frame, next to the Bottom jaw; the part tips up and down on a pin, labelled Pin and One loose part: it tips on the pin, and a yellow band marks the Gap between the hook jaw and the pipe, labelled Drawn bigger. "
       "2, pull = the top jaw tips down: an arrow pulls the handle, labelled Pull, Handle and Handle turns: top jaw tips down; the yellow gap shrinks to nothing and the teeth of both jaws bite into the pipe, labelled The teeth bite in. "
       "3, pull harder = squeeze harder: the pull arrow and orange squeeze arrows on both jaws grow together, labelled Harder pull and Harder squeeze; then the wrench and the pipe turn together, shown by a yellow paint mark on the pipe, labelled The pipe turns with it. "
       "4, push back = it lets go: an arrow pushes the handle back, the jaw rocks open and the wrench swings back while the paint mark stays put, labelled Pipe stays and The teeth slide back. "
       "The payoff reads Your pull is the clamp, pull harder = grip harder, while the camera moves in and one more pull makes the teeth bite; the jaw opens, a follow line appears and the video loops.")
on = ['INSIDE IT', 'WHY DOES IT', 'GRIP HARDER?', 'THE TOP JAW IS LOOSE', 'TOP JAW + FRAME', 'BOTTOM JAW', 'PIN', 'GAP', 'DRAWN BIGGER', 'ONE LOOSE PART: IT TIPS ON THE PIN', 'PULL = THE TOP JAW TIPS DOWN', 'PULL',
      'HANDLE TURNS: TOP JAW TIPS DOWN', 'HANDLE', 'THE TEETH BITE IN', 'PULL HARDER = SQUEEZE HARDER', 'HARDER PULL', 'HARDER SQUEEZE', 'PAINT MARK', 'THE PIPE TURNS WITH IT', 'PUSH BACK = IT LETS GO', 'PUSH BACK',
      'THE JAW ROCKS OPEN', 'PIPE STAYS', 'THE TEETH SLIDE BACK', 'YOUR PULL IS THE CLAMP', 'PULL HARDER = GRIP HARDER', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p119', track='A', group='E', slot='2026-12-21T17:00 Europe/London', topicKey='pipe wrench',
  topicKeyLine='topic key: pipe wrench (synonyms: Stillson wrench, stillsons, pipe spanner, self-tightening hook jaw) - not in learnings/topics-used.md (checked 107 lines incl. not-published + in-progress lists; nearest: p048/p050 ratchet wrench (pawl + gear), p111 caulk gun (tilting grip plate binds on a rod), p117 locking pliers (over-center) = different mechanisms)',
  outlier='scorecard rule 1 (held tool + "why does it grip/lock one way"); learning 17 Dec (tool lying open on a bench, mechanism visible from above, no cut view); our own model, script, words and sound',
  topic='Pipe wrench: the hook jaw sits loosely in a frame pinned to the handle; pulling the handle turns it on that pin against the hook jaw, so the jaws close and the teeth bite; the pull closes the jaws, so a harder pull squeezes harder; pushing back lets the jaw rock open and the teeth slide (one-way grip).',
  hook='WHY DOES IT / GRIP HARDER?', title='Why Does a Pipe Wrench Grip Harder? 🔧',
  principle='Self-energizing grip: the hook jaw is held with intentional play (Stillson: a frame pivoted on the handle); the handle torque turns the handle about that pivot relative to the hook jaw, closing the jaws, so the clamping force rises with the applied pull; reversing the load opens the jaws.',
  tests='none (E after p116 V, p117 E, p118 V)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://en.wikipedia.org/wiki/Stillson_wrench', 'https://patentimages.storage.googleapis.com/24/33/55/3fa81a64ad8681/US95744.pdf', 'https://www.buildwiz.uk/knowledge/tools/plumbing-tools/pipe-wrench', 'https://www.midlandtool.com/blog/21338/what-is-a-pipe-wrench-types-sizes-how-to-use'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
