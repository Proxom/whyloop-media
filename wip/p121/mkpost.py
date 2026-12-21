import json
caption = ("How Does a Torque Wrench Know When to Click? 🔧\nGuess: a spring, a sensor, or a magnet? 👇\nSend this to someone who still tightens by feel\n"
           "Follow @whyloop.hq for a new machine every day\n#torquewrench #tools #howitworks #engineering #mechanism")
first = """Answer: a spring 🔧

In a click torque wrench, the head isn't fixed solid to the tube: it turns on a pivot pin, and an arm from the head reaches back inside the tube.

1. A spring inside the tube pushes a plunger, and the plunger presses a small block (a trip block, or pawl) against the end of that arm. That holds the arm in line with the tube.
2. When you pull, the bolt resists, so the arm tries to swing on its pivot and pushes sideways on the block. Below the setting, the spring wins, and the wrench acts like one solid bar.
3. At the set torque, your pull beats the spring: the block tips, the plunger is pushed back, the arm swings slightly and its end hits the inside of the tube. That's the click you hear and feel.
4. Twisting the handle turns a screw that squeezes the spring harder (a higher setting) or lets it relax (a lower one).

Let go, and the spring pushes everything back in line, ready for the next pull.
Tip: the click is only a signal. Stop pulling when you hear it: the wrench won't stop you from tightening more.

(Simplified 3D model, slowed down; the parts are drawn bigger and the swing is exaggerated. Designs differ: some use a ball in a cup instead of a block.)

Sources:
US 7,174,818 B1, Snap-on, Click-type torque wrench and improved cam assembly (a spring-loaded plunger traps a trip block against the pivot arm; at the set torque the arm pivots, tips the block and strikes the tube: the click; the spring resets it): https://patents.google.com/patent/US7174818B1/en
Snap-on Industrial, Torque Wrench 101 (turning the handle tightens the spring; the spring pushes a block that pivots at the setting): https://snapon-industrial.co.uk/wp-content/uploads/2023/12/Torque_Wrench_101_-_Sales_Team_Guide.pdf
US 2016/0144492 A1 (the pawl sits between the head's bar and the plunger; turning the adjuster compresses the spring and changes the preset torque): https://patents.google.com/patent/US20160144492A1/en
Wikipedia, Torque wrench (it only clicks and bends slightly at the head; you can keep applying torque): https://en.wikipedia.org/wiki/Torque_wrench"""
alt = ("3D animation of a click torque wrench on a socket over a bolt on a steel plate on a workbench, with a voiceover. Under the question How does it know when to click? the wrench is pulled, the head snaps a little and a burst marks the click. "
       "The top half of the tube fades away for a cut view, its cut edges in red: inside are the head's arm on a pivot pin, a small yellow block, a brass plunger, a blue spring and an adjusting screw. "
       "1, a spring holds a block: a green arrow shows the spring pushing the plunger and the block against the arm, and a dashed line shows the arm held straight. "
       "2, pull: an orange arrow shows the arm pushing sideways on the block while a meter fills a PULL bar below a SPRING bar, labelled Spring wins: one solid bar. "
       "3, at the setting it tips: the PULL bar reaches the SPRING mark, and in slow motion the block tips, the plunger moves back and the arm swings until its end hits the tube wall, labelled It hits the tube: click! "
       "4, the handle sets the spring: the grip twists, the screw moves in and the spring gets shorter, labelled Harder spring = later click. "
       "The payoff reads The spring sets the click, pull beats it: click; the view returns to the outside, a follow line appears and the video loops.")
on = ['INSIDE IT', 'HOW DOES IT KNOW', 'WHEN TO CLICK?', 'CLICK!', 'CUT VIEW', 'A SPRING HOLDS A BLOCK', 'SPRING', 'BLOCK', "HEAD'S ARM", 'PIVOT', 'IT HOLDS THE ARM STRAIGHT',
      'PULL: THE ARM PUSHES', 'THE ARM PUSHES THE BLOCK', 'PULL', 'SPRING WINS: ONE SOLID BAR', 'AT THE SETTING: IT TIPS', 'PULL BEATS THE SPRING', 'BLOCK TIPS', 'ARM SWINGS', 'SLOW MOTION',
      'IT HITS THE TUBE: CLICK!', 'THE HANDLE SETS THE SPRING', 'TWIST THE HANDLE', 'SPRING SQUEEZED HARDER', 'HARDER SPRING = LATER CLICK', 'THE SPRING SETS THE CLICK', 'PULL BEATS IT: CLICK!', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p121', track='A', group='E', slot='2026-12-23T17:00 Europe/London', topicKey='torque wrench',
  topicKeyLine='topic key: torque wrench (synonyms: click torque wrench, micrometer torque wrench, trip block / pawl, break-over wrench) - not in learnings/topics-used.md (checked the full table + not-published + in-progress lists; nearest: p045/p048 ratchet wrench = socket-wrench pawl, door handle torque = lever arm, p118 door check = spring rollers in dips = different mechanisms)',
  outlier='scorecard rule 2 (hand tool on a workbench, "why does it click" question; learning 17 Dec: a tool on a bench seen from above reaches visual 5); our own model, script, words and sound',
  topic='Click torque wrench: a spring-loaded plunger traps a trip block against the arm of the pivoting head; below the set torque the spring keeps the arm in line; at the setting the arm overcomes the spring, tips the block and strikes the tube (the click); the handle screw sets the spring force.',
  hook='HOW DOES IT KNOW / WHEN TO CLICK?', title='How Does a Torque Wrench Know When to Click? 🔧',
  principle='Force threshold: the pivot arm\'s side load on the trip block is resisted by the preloaded spring; when torque x geometry exceeds the spring preload, the block rocks (its diagonal is longer than its flat length, so it cams the plunger back) and the arm swings until it strikes the tube wall.',
  tests='none (E after p117 E, p118 V, p119 E, p120 V)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://patents.google.com/patent/US7174818B1/en', 'https://snapon-industrial.co.uk/wp-content/uploads/2023/12/Torque_Wrench_101_-_Sales_Team_Guide.pdf', 'https://patents.google.com/patent/US20160144492A1/en', 'https://en.wikipedia.org/wiki/Torque_wrench'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
import re
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
