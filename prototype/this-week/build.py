"""PROTOTYPE, throwaway. Question: what should “This week” look like as a sports promo?
Three variants of this-week.html, inside the real page, switched with ?variant=A|B|C, the bar at the bottom, or the arrow keys.
Run: python3 prototype/this-week/build.py && python3 -m http.server -d prototype/this-week/out 8000"""
import re,shutil,pathlib
H=pathlib.Path(__file__).parent; R=H.parent.parent; O=H/'out'
BOUTS=[dict(k='nelms-phil',a='Nelms',b='Phil',n='The rematch',card='Main event',sub='First plays fourth',
 tape=[('Record','12–3','9–6','a'),('Average score','158.9','147.9','a'),('Best week','200.14','190.58','a'),('Worst week','122.86','89.42','a'),('Last week','165.66','171.30','b'),('Head to head','4','5','b'),('Titles','1','2','b'),('Moves this year','27','39','')],
 st=[('5–4','Phil has the edge','He has won five of their nine. The last was in week 9 this season, 166.22 to 122.86, and he did it with nobody in his defence slot. The Chiefs were on his bench with 22.5.','b'),
  ('6','What Nelms has done since','Won six in a row, scoring more than 165 in five of them. Jahmyr Gibbs averages 27.2 a start for him. Keeping Gibbs cost him his first-round pick.','a'),
  ('2024','They have been here before','Same round, two years ago. Nelms won 186.66 to 157.66 and went on to take the title. Phil had 190.60 available if he had picked the right men.','a'),
  ('$50','Phil’s last throw','Last week he spent half his year’s money on Sean Tucker, forty-three dollars more than the next bid. Tucker went straight into the team and scored 21.3.','b')]),
 dict(k='miguel-ben',a='Miguel',b='Ben',n='Part four',card='Co-main event',sub='Second plays third',
 tape=[('Record','12–3','9–6','a'),('Average score','155.5','149.5','a'),('Best week','199.40','221.14','b'),('Worst week','110.54','98.78','a'),('Last week','159.86','114.46','a'),('Head to head','10','5','a'),('Titles','2','1','a'),('Moves this year','35','6','')],
 st=[('4th','Playoff meeting','Ben won the 2020 semi-final and then the cup. Miguel won the 2021 final. Miguel won the 2022 semi-final. A win for Ben would level it at two each.','b'),
  ('10–2','Miguel’s form in this fixture','Since week 12 of 2021 he has lost to Ben twice in twelve tries. This year he won 168.02 to 98.78 in week 6 and then, last week, 159.86 to 114.46.','a'),
  ('$0','Bid by Ben','He has not spent anything on waivers for two seasons and has made six moves all year. He drafted Chuba Hubbard in the eleventh round, got 287.9 points for it, and left well alone.','b'),
  ('82','Games without a stinker','Miguel has scored at least 100 in every regular-season game since week 9 of 2021. It is the kind of record that ends in a semi-final.','a')])]
TRI=[('Miguel','Ben','10–5',''),('Ben','Phil','8–3',''),('Phil','Miguel','10–7','and the last six in a row')]
TRIT='Three of the four have a favourite victim among the other three, and it goes round in a circle. Nelms is outside it. He is 5–4 against Ben, 4–5 against Phil and 4–6 against Miguel.'
STAKE=[('Nobody has three','Miguel has two titles, from 2018 and 2021. Phil has two as well, from 2017 and 2019. They can only meet in the final.'),
 ('All four have won it','Miguel in 2018 and 2021, Phil in 2017 and 2019, Ben in 2020, Nelms in 2024. Since 2018 there has never been a last four made up entirely of former champions.'),
 ('The top seed’s problem','The team that finishes first has won the title twice in the last eight years: Ben in 2020 and George in 2025. Rosen finished first in 2018 and 2023 and lost both semi-finals.'),
 ('Two leagues, one weekend','Nelms, Ben and Phil are in the dynasty semi-finals this weekend as well. Nobody has ever won both leagues in the same year.')]
WHEN='Week 16, 24 to 28 December 2026'
im=lambda n,c='',alt=None:f'<img class="{c}" src="proto/{n.lower()}.webp" width="720" height="900" alt="{n if alt is None else alt}">'

# ---------- A: a fight poster. One sheet, read top to bottom, type does the work.
def VariantA():
    def bout(b,i):
        return f'''<section class="bout b{i}"><p class="card">{b["card"]}</p>
<div class="pair">{im(b["a"],"l")}<b class="vs">v</b>{im(b["b"],"r")}</div>
<h2><span>{b["a"]}</span><span>{b["b"]}</span></h2>
<div class="bar"><b>12–3</b><span>{b["n"]}</span><b>9–6</b></div>
<div class="small">{"".join(f"<div><strong>{f}</strong><h3>{h}</h3><p>{t}</p></div>" for f,h,t,_ in b["st"])}</div></section>'''
    return f'''<div class="v pa"><header><p>{WHEN}</p><h1>Double header</h1><p class="two"><b>Two semi-finals</b><i></i><b>Two places in the final</b></p></header>
{bout(BOUTS[0],1)}{bout(BOUTS[1],2)}
<section class="also"><h2>Also on the card</h2><ul>{"".join(f"<li><b>{a}</b> beats <b>{b}</b> {r}{', '+x if x else ''}</li>" for a,b,r,x in TRI)}</ul><p class="c">{TRIT}</p><div class="small">{"".join(f"<div><h3>{h}</h3><p>{t}</p></div>" for h,t in STAKE)}</div></section></div>'''

# ---------- B: the broadcast. A television promo you flick through, one shot at a time.
def VariantB():
    def match(b,i): return f'''<li class="shot match"><div class="half l"></div><div class="half r"></div>{im(b["a"],"fl")}{im(b["b"],"fr")}<p class="bug">Game {i}</p>
<div class="plate"><span class="nl"><b>{b["a"]}</b><i>12–3</i></span><em>v</em><span class="nr"><b>{b["b"]}</b><i>9–6</i></span><strong>{b["sub"]}</strong></div></li>'''
    def tell(b,i): return "".join(f'''<li class="shot tell {"cr" if s=="a" else "cb"}">{im(b[s],"solo","")}<p class="bug">Game {i}</p><div class="big">{f}</div><div class="third"><h2>{h}</h2><p>{t}</p></div></li>''' for f,h,t,s in b["st"])
    names=['Titles','Game one']+['']*4+['Game two']+['']*4+['The stakes','']
    shots=f'''<li class="shot ttl"><div class="beam"></div><div class="beam two"></div><p class="wk">{WHEN}</p><h1><span>Semi-final</span><span>double header</span></h1><div class="four">{"".join(im(n) for n in("Nelms","Phil","Miguel","Ben"))}</div><div class="fix"><span>Nelms <i>v</i> Phil</span><span>Miguel <i>v</i> Ben</span></div></li>
{match(BOUTS[0],"one")}{tell(BOUTS[0],"one")}{match(BOUTS[1],"two")}{tell(BOUTS[1],"two")}
<li class="shot board"><p class="bug">The stakes</p><h2>Rock, paper, scissors</h2><div class="rows">{"".join(f"<div>{im(a)}<b>{a}</b><i>beats</i><b>{b}</b><strong>{r}</strong></div>" for a,b,r,x in TRI)}</div><p>{TRIT}</p></li>
<li class="shot board stake"><p class="bug">The stakes</p><h2>What is at stake</h2><div class="grid">{"".join(f"<div><h3>{h}</h3><p>{t}</p></div>" for h,t in STAKE)}</div></li>'''
    return f'''<div class="v pb"><div class="tv"><ol class="reel" tabindex="0" aria-label="The promo, thirteen shots">{shots}</ol></div>
<div class="ctl"><button type="button" class="pv" aria-label="Previous shot">Back</button><div class="ch"><button type="button" data-to="0">Titles</button><button type="button" data-to="1">Game one</button><button type="button" data-to="6">Game two</button><button type="button" data-to="11">The stakes</button></div><button type="button" class="nx" aria-label="Next shot">Next</button><div class="prog"><i></i></div></div></div>'''

# ---------- C: the tale of the tape. Two corners, a tape measure between them, then a card for each round.
def VariantC():
    def bout(b,i):
        rows="".join(f'<tr class="{w}"><td>{x}</td><th scope="row">{l}</th><td>{y}</td></tr>' for l,x,y,w in b["tape"])
        return f'''<section class="ring" id="{b["k"]}" {"hidden" if i else ""}><div class="corner"><div class="cr">{im(b["a"],"","")}<h2>{b["a"]}</h2></div><div class="cb">{im(b["b"],"","")}<h2>{b["b"]}</h2></div>
<table><caption>{b["n"]}</caption><thead class="sr"><tr><th>{b["a"]}</th><th>Measure</th><th>{b["b"]}</th></tr></thead><tbody>{rows}</tbody></table></div>
<ol class="rounds">{"".join(f'<li class="{s}"><b class="n">Round {j}</b><strong>{f}</strong><div><h3>{h}</h3><p>{t}</p></div></li>' for j,(f,h,t,s) in enumerate(b["st"],1))}</ol></section>'''
    return f'''<div class="v pc"><header><h1>Tale of the tape</h1><p>{WHEN}. The semi-finals.</p><div class="pick" role="group" aria-label="Pick a semi-final">{"".join(f'<button type="button" data-b="{b["k"]}" aria-pressed="{"false" if i else "true"}">{b["a"]} v {b["b"]}</button>' for i,b in enumerate(BOUTS))}</div></header>{bout(BOUTS[0],0)}{bout(BOUTS[1],1)}
<section class="belt"><h2>Who beats whom</h2><div class="tri">{"".join(f"<p><b>{a}</b> beats <b>{b}</b><strong>{r}</strong>{x}</p>" for a,b,r,x in TRI)}</div><p class="c">{TRIT}</p><h2>For the title</h2><div class="grid">{"".join(f"<div><h3>{h}</h3><p>{t}</p></div>" for h,t in STAKE)}</div></section></div>'''

NAMES={'A':'Fight poster','B':'TV broadcast','C':'Tale of the tape'}
SWITCH='''<div class="protobar" role="group" aria-label="Prototype"><button type="button" aria-label="Previous design">←</button><span></span><button type="button" aria-label="Next design">→</button></div>'''
def main():
    s=(R/'this-week.html').read_text(); i=s.index('<div class="sheet">')+len('<div class="sheet">'); j=s.index('</main>')+7
    body=''.join(f'<main class="variant" data-v="{k}" hidden>{f()}</main>' for k,f in(('A',VariantA),('B',VariantB),('C',VariantC)))
    s=s[:i]+body+s[j:]
    s=re.sub(r'<title>.*?</title>','<title>This week promo prototypes</title>\n<meta name="claude:search" content="Three throwaway design prototypes for a fantasy football league’s weekly preview page, done as a boxing poster, a television double-header promo and a tale of the tape. A bar at the bottom switches between them.">',s,flags=re.S)
    s=re.sub(r'<meta property="og:[^>]+>\n|<link rel="preload"[^>]+>\n','',s)
    s=re.sub(r'href="(?!img/|bill\.css|http|#|mailto|proto)([^"]*)"',lambda m:f'href="https://loec.miguelcortes.co.uk/{m[1].removeprefix("./")}"',s)
    s=s.replace('</head>','<link rel="stylesheet" href="proto/proto.css">\n</head>').replace('</body>',SWITCH+f'<script>const NAMES={NAMES};</script><script src="proto/proto.js"></script>\n</body>')
    shutil.rmtree(O,ignore_errors=True); (O/'proto').mkdir(parents=True); (O/'img').mkdir(); shutil.copytree(R/'fonts',O/'fonts'); shutil.copy(R/'bill.css',O)
    for f in set(re.findall(r'img/([\w-]+\.webp)',s)): shutil.copy(R/'img'/f,O/'img')
    for f in(H/'img').glob('*.webp'): shutil.copy(f,O/'proto')
    for f in('proto.css','proto.js'): shutil.copy(H/f,O/'proto')
    (O/'index.html').write_text(s); print('built',O)
main()
