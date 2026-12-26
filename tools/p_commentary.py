"""Commentary: This week, Last week, the archive, and one page for every article ever published. The articles come from commentary/ and are never rewritten here."""
from base import *
import commentary as c
from datetime import date
CSS='<style>.tie{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:clamp(12px,3vw,34px);align-items:center;text-align:center;--s:clamp(92px,17vw,180px);margin-bottom:26px}.tie p,.tie h3{margin:0 auto}.tie .gt{margin-bottom:.2em}.tale{max-width:42em;margin:0 auto}.tri{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;text-align:center}.tri .med{margin:0 auto 10px}.tri p{margin:0 auto}.res{max-width:34em;margin:0 auto}.res a{display:grid;grid-template-columns:1fr auto 1fr;gap:18px;padding:9px 0;border-bottom:2px solid var(--ink);text-decoration:none}.res b:first-child{text-align:right}.res a:hover span{text-decoration:underline}.also{text-align:center;margin:26px auto 0}.also a{margin:0 8px}.when{text-align:center;font-style:italic;margin:.6em 0 0}section[id]{scroll-margin-top:14px}@media(max-width:600px){.tie .gt{font-size:23px}.tie h3{font-size:20px}.tri{gap:12px}.tri p{font-size:16px;line-height:1.35}.tri .med{--s:92px}}</style>'
day=lambda s:(lambda d:f'{d.day} {d.strftime("%B %Y")}')(date.fromisoformat(s))
wk=lambda a:f"Week {a['week']}, {a['year']}"
A=c.articles(); has={(a['year'],a['week'],a['kind']) for a in A}
def other(a): k='back' if a['kind']=='ahead' else 'ahead'; return (a['year'],a['week'],k) if (a['year'],a['week'],k) in has else None
def article(a,h1,keep=True):
    data=lambda g:f'data.html#/game/{a["year"]}/{a["week"]}/{html.escape(g["a"])}'
    told={s['id'] for s in a.get('stories',[])}; rid=lambda g:'' if c.anchor(g['a'],g['b']) in told else f' id="{c.anchor(g["a"],g["b"])}"'
    if 'stories' in a: games=''.join(f'<section{" id="+chr(34)+s["id"]+chr(34) if s["id"] else ""}><h2>{s["title"]}</h2>{s["body"]}</section>' for s in a['stories'])+'<section><h2>The scores</h2><div class="res">'+''.join(f'<a href="{data(g)}"{rid(g)}><b>{nm(g["a"])}</b><span>{g["score"][0]:.2f}–{g["score"][1]:.2f}</span><b>{nm(g["b"])}</b></a>' for g in a['games'])+'</div></section>'
    else: games=''.join(f'<section id="{c.anchor(g["a"],g["b"])}"><h2>{nm(g["a"])} v {nm(g["b"])}</h2>{g["body"]}<p class="also"><a href="data.html#/game/{a["year"]}/{a["week"]}/{html.escape(g["a"])}">Line-ups and scores</a></p></section>' for g in a['games'])
    more=''.join(f'<section><h2>{m["title"]}</h2>{m["body"]}</section>' for m in a['more'])
    o=other(a); u=c.address(a['year'],a['week'],a['kind']); fix=' '+tip('Corrected since. '+' '.join(f"{day(x['date'])}: {x['why']}" for x in a['corrected']),'Corrections') if a['corrected'] else ''
    links=([f'<a href="{u}">Permanent link</a>'] if keep else [])+([f'<a href="{c.address(*o)}">{c.KIND[o[2]]} to week {o[1]}</a>' if o[2]=='ahead' else f'<a href="{c.address(*o)}">{c.KIND[o[2]]} at week {o[1]}</a>'] if o else [])+[f'<a href="data.html#/week/{a["year"]}/{a["week"]}">Week {a["week"]} data</a>']+([] if keep else ['<a href="archive.html">Archive</a>'])
    return f'{CSS}<h1>{h1}</h1><p class="when">{wk(a) if keep else a["year"]}. Written on {day(a["written"])}.{fix}</p><p class="lead">{a["lead"]}</p>{games}{more}<p class="also">{" ".join(links)}</p>'
for f,k,t,none in(('this-week.html','ahead','This week','The first look-ahead of the season comes out on the Wednesday before week 1.'),('last-week.html','back','Last week','The first look-back of the season comes out on the Tuesday after week 1.')):
    a=c.newest(k); page(f,t,a['title'] if a else none,article(a,t) if a else f'<h1>{t}</h1><p class="lead">{none}</p>')
for a in A:
    t=f"Week {a['week']} look-{a['kind']}"; page(c.address(a['year'],a['week'],a['kind']),f"{t}, {a['year']}",a['title'],article(a,t,False))
C={p:x for p,_,x in PAGES}
rows=''
for y in sorted({a['year'] for a in A},reverse=True):
    W=sorted({a['week'] for a in A if a['year']==y},reverse=True); T={(a['week'],a['kind']):a for a in A if a['year']==y}
    cell=lambda w,k:f'<a href="{c.address(y,w,k)}">{T[w,k]["title"]}</a>' if (w,k) in T else '–'
    rows+=f'<section id="y{y}"><h2>{y}</h2><div class="scroll"><table class="arc"><thead><tr><th>Week</th><th>Look-ahead</th><th>Look-back</th></tr></thead><tbody>'+''.join(f'<tr><td><a href="data.html#/week/{y}/{w}">{w}</a></td><td>{cell(w,"ahead")}</td><td>{cell(w,"back")}</td></tr>' for w in W)+'</tbody></table></div></section>'
page('archive.html','Archive','Every look-ahead and look-back, week by week.','<style>.arc td{vertical-align:top}.arc td:first-child{width:3.5em}.arc a{display:inline-block;padding:4px 0}</style><h1>Archive</h1>'+rows)
b,n=c.newest('back'),c.newest('ahead'); card=lambda p,t,d:f'<a href="{p}" style="--t:{C[p]}"><b>{t}</b><span>{d}</span></a>'
say_=lambda a,x:f'Week {a["week"]}. {a["title"]}' if a else x
page('commentary.html','Commentary','A look-ahead to each week of the redraft league, a look-back at the last one, and an archive.',f'''<style>h1{{font-size:clamp(34px,8.4vw,100px)}}</style><h1>Commentary</h1><section><div class="on2">{card('this-week.html','This week',say_(n,'The look-ahead.'))}{card('last-week.html','Last week',say_(b,'The look-back.'))}{card('archive.html','Archive','Every look-ahead and look-back, week by week.').replace('<a ','<a class="wide" ')}</div></section>''')
moved('semis.html',c.address(2026,16,'ahead'))
