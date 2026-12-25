import json, re
caption = ("Why Does a Click Push Out Just a Little Lead? ✏️\nGuess: a gear, a magnet, or a tiny stop? 👇\nSend this to someone who still uses one\n"
           "Follow @whyloop.hq for a new machine every day\n#mechanicalpencil #pencil #howitworks #engineering #mechanism")
first = """Answer: a tiny stop ✏️

Inside a push-button mechanical pencil, near the tip:

1. Three small jaws (the chuck) hold the lead. A ring around them squeezes them shut.
2. When you click, the jaws and the ring move toward the tip together, carrying the lead with them.
3. Then the ring hits a step inside the tip (the stop) and can't go any farther. The jaws keep going, slide out of the ring and spring open, so they let go of the lead.
4. When you let go of the button, a spring pulls the jaws back. A small rubber grip in the tip holds the lead still, so it doesn't fall out or slide back in.
5. The ring closes the jaws again, higher up the lead.

So each click pushes the lead only as far as the jaws and ring can travel before the ring hits the stop. That's why you get a little more lead with every click.

Tip: to push the lead back in, hold the button down (that opens the jaws) and gently press the lead against the paper.

(Simplified 3D cut view, slowed down: the lead, the jaws and the travel are drawn bigger. Designs differ between pencils.)

Sources:
ShinSei, Why Does Mechanical Pencil Lead Stay Out When You Release the Button? (chuck and ring move forward together until the ring stops at a shoulder; the jaws then open; a retainer holds the lead while they go back): https://mold-shinsei.co.jp/pages/technical-article.html?id=e1bedd4c-bfe5-490d-b2d7-aacb02bee398
Wikipedia, Mechanical pencil (jaws inside a ring at the tip; pushing the button moves the jaws forward and separates them; a small rubber lead retainer keeps the lead in place while the jaws go back): https://en.wikipedia.org/wiki/Mechanical_pencil
Japan Writing Instrument Manufacturers Association, How a push-button mechanical pencil works (parts; the tip sets how far the lead is fed): https://www.jwima.org/knowledge/types/mechanical-pencil/structure
EP 1151874, Mechanical pencil (a step in the tip stops the clamping ring; further travel opens the chuck): https://data.epo.org/publication-server/rest/v1.0/publication-dates/20011017/patents/EP1151874NWA1/document.html"""
alt = ("3D animation of a blue mechanical pencil with a voiceover. It lies on a lined sheet of paper; an arrow presses the button, the word CLICK appears and the lead steps out a little at the tip, under the question Why just a little lead? "
       "Then a cut view of the tip, drawn bigger: 1, a pair of gold jaws holds the dark lead and a ring around them squeezes them shut. "
       "2, click: an arrow pushes, the jaws, the ring and the lead move toward the tip until the ring hits a step marked STOP; a yellow bracket shows the gap the ring had, and a mark on the lead moved the same gap. "
       "3, the jaws keep going, slip out of the ring and spring open, and the lead is let go while the ring stays at the stop. "
       "4, an orange arrow shows a spring pulling the jaws back while a green rubber grip in the tip holds the lead still; a dashed line shows the lead does not move. "
       "5, the ring shuts the jaws again, higher up the lead. The payoff reads The stop sets how far it goes while one more click replays; the pencil on the paper returns with a follow line and the video loops.")
on = ['INSIDE IT', 'WHY JUST A', 'LITTLE LEAD?', 'CLICK!', 'LEAD', 'JAWS + A RING', 'JAWS', 'RING', 'CUT VIEW, DRAWN BIGGER', 'A RING SQUEEZES THE JAWS',
      'CLICK: JAWS PUSH THE LEAD', 'CLICK', 'GAP', 'STOP', 'SAME GAP', 'THE RING HITS THE STOP', 'THE JAWS SPRING OPEN', 'JAWS OPEN', 'RING STAYS', 'THE LEAD IS LET GO',
      'A SPRING PULLS THEM BACK', 'SPRING', 'RUBBER GRIP', 'THE LEAD STAYS PUT', 'THE RING SHUTS THEM', 'GRIPS AGAIN, HIGHER UP', 'READY FOR THE NEXT CLICK',
      'THE STOP SETS', 'HOW FAR IT GOES', 'FOLLOW → A NEW MACHINE EVERY DAY']
vo = [d['text'] for d in json.load(open('vo/vo.json'))]
P = dict(id='p125', track='A', group='E', slot='2026-12-27T17:00 Europe/London', topicKey='mechanical pencil',
  topicKeyLine='topic key: mechanical pencil (synonyms: propelling pencil, clutch pencil, push-button pencil, lead feed chuck) - not in learnings/topics-used.md (checked all 113 lines incl. not-published + in-progress lists: 0 rows for mechanical/propelling/clutch pencil; nearest: p081 pencil sharpener (cone + blade), p102 pencil tire gauge (different object), p070 click pen (rotating cam, not a jaw chuck); a-042: the object counts)',
  outlier='scorecard rule 2 (hand-held, everyday object + why does each click... question); our own model, script, words and sound',
  topic='Mechanical pencil: a three-jaw chuck closed by a ring carries the lead forward until the ring hits a stop in the tip; the chuck moves on, the jaws spring open and let go; a rubber retainer holds the lead while the spring pulls the open jaws back, then the ring closes them higher up. The stop sets the feed per click.',
  hook='WHY JUST A / LITTLE LEAD?', title='Why Does a Click Push Out Just a Little Lead? ✏️',
  principle='Feed per click = how far the closed chuck + ring can travel before the ring meets the stop (model: 2.0 mm feed + 2.0 mm opening travel, drawn bigger).',
  tests='none (E after p123 E, p124 V; rotation max 3 in a row kept)', caption=caption, firstComment=first, altText=alt, onScreen=on, voiceover=vo,
  sources=['https://mold-shinsei.co.jp/pages/technical-article.html?id=e1bedd4c-bfe5-490d-b2d7-aacb02bee398', 'https://en.wikipedia.org/wiki/Mechanical_pencil',
           'https://www.jwima.org/knowledge/types/mechanical-pencil/structure', 'https://data.epo.org/publication-server/rest/v1.0/publication-dates/20011017/patents/EP1151874NWA1/document.html'])
json.dump(P, open('post.json', 'w'), indent=1, ensure_ascii=False)
from spellchecker import SpellChecker
sp = SpellChecker(); txt = ' '.join([caption, first, alt] + on + vo)
words = set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z']+", re.sub(r'https?://\S+', ' ', txt)))
words = {w.strip("'") for w in words}; words = {w[:-2] if w.endswith("'s") else w for w in words}
print('spell flags:', sorted(sp.unknown(words)), '| first comment chars', len(first), '| caption chars', len(caption))
