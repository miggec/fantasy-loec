"""Commentary: This week, Last week, the archive, and one page for every article ever published. The articles come from commentary/ and are never rewritten here."""
from base import *
import re,commentary as c
from datetime import date
CSS='<style>.tie{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:clamp(12px,3cqw,34px);align-items:center;text-align:center;--s:clamp(92px,17cqw,180px);margin-bottom:26px}.tie p,.tie h3{margin:0 auto}.tie .gt{margin-bottom:.2em}.tale{max-width:42em;margin:0 auto}.tri{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;text-align:center}.tri .med{margin:0 auto 10px}.tri p{margin:0 auto}.res{max-width:34em;margin:0 auto}.res a{display:grid;grid-template-columns:1fr auto 1fr;gap:18px;padding:9px 0;border-bottom:2px solid var(--ink);text-decoration:none}.res b:first-child{text-align:right}.res a:hover span{text-decoration:underline}.also{text-align:center;margin:26px auto 0}.also a{margin:0 8px}.when{text-align:center;font-style:italic;margin:.6em 0 0}section[id]{scroll-margin-top:14px}@container(max-width:600px){.tie .gt{font-size:23px}.tie h3{font-size:20px}.tri{gap:12px}.tri p{font-size:16px;line-height:1.35}.tri .med{--s:92px}}</style>'
day=lambda s:(lambda d:f'{d.day} {d.strftime("%B %Y")}')(date.fromisoformat(s))
wk=lambda a:f"Week {a['week']}, {a['year']}"
A=c.articles(); has={(a['year'],a['week'],a['kind']) for a in A}
def other(a): k='back' if a['kind']=='ahead' else 'ahead'; return (a['year'],a['week'],k) if (a['year'],a['week'],k) in has else None
ROMAN=lambda n:'X'*(n//10)+['','I','II','III','IV','V','VI','VII','VIII','IX'][n%10]
news=lambda a:'news' if a and 'paper' in a else 'tape' if a and a.get('games') and 'tape' in a['games'][0] else ''
dropcap=lambda b:re.sub(r'^<p>(\w)',r'<p><span class="cap">\1</span>',b)
def newspaper(a,keep):
    """The look-back, laid out as the front page of a newspaper."""
    D=date.fromisoformat(a['paper']); S=a['stories']; told={s['id'] for s in S}; data=lambda g:f'data.html#/game/{a["year"]}/{a["week"]}/{html.escape(g["a"])}'; one=lambda n:next(s for s in S if s['size']==n)
    pic=lambda s:f'<figure><img src="{s["photo"]}" width="1200" height="800"{"" if s["size"]=="main" else " loading=lazy"} alt="{html.escape(s["alt"])}"><figcaption>{s["caption"]}</figcaption></figure>' if s['photo'] else ''
    def st(s): return f'<article class="{s["size"]}"{" id="+chr(34)+s["id"]+chr(34) if s["id"] else ""}><header>{"<p class=kick>"+s["kicker"]+"</p>" if s["kicker"] else ""}<h2>{s["title"]}</h2>{"<p class=deck>"+s["deck"]+"</p>" if s["deck"] else ""}</header>{pic(s)}<div class="copy">{dropcap(s["body"]) if s["size"]=="main" else s["body"]}</div></article>'
    T=[(p,g[m]) for g in a['games'] for p,m in zip(g['score'],'ab')]; hi,lo=max(T),min(T); ear=lambda t,x:f'<p class="ear"><b>{t}</b>{nm(x[1])}<br>{x[0]:.2f}</p>'
    res='<div class="res">'+''.join(f'<a href="{data(g)}"{"" if c.anchor(g["a"],g["b"]) in told else " id="+chr(34)+c.anchor(g["a"],g["b"])+chr(34)}><span>{nm(g["a"])}</span><b>{g["score"][0]:.2f}</b><span>{nm(g["b"])}</span><b>{g["score"][1]:.2f}</b></a>' for g in a['games'])+'</div>'
    box=lambda t,b,k='':f'<section class="{k}"><h3>{t}</h3>{b}</section>'; items=lambda L:''.join(f'<p><b>{x["title"]}.</b> {x["body"]}</p>' for x in L)
    o=other(a); fix=tip('Corrected since. '+' '.join(f"{day(x['date'])}: {x['why']}" for x in a['corrected']),'Corrections') if a['corrected'] else ''
    links=([f'<a href="{c.address(a["year"],a["week"],a["kind"])}">Permanent link</a>'] if keep else [])+([f'<a href="{c.address(*o)}">Look-ahead to week {o[1]}</a>'] if o else [])+['<a href="archive.html">Back issues</a>']
    minor=[s for s in S if s['size']=='minor']; side=[s for s in S if s['size']=='second']
    return f'''<header class="mast">{ear('Highest score',hi)}<h1>The Cuntish Gazette</h1>{ear('Lowest score',lo)}</header>
<p class="date"><span>Vol. {ROMAN(a["year"]-2014)}, No. {a["week"]}</span><span>{D.strftime("%A")} {day(a["paper"])}</span><span>Week {a["week"]} {fix}</span></p>
<div class="front"><div class="lead_">{st(one('main'))}<div class="under n{len(minor)}">{''.join(st(s) for s in minor)}</div></div><div class="side">{''.join(st(s) for s in side)}</div></div>
<div class="foot">{box('Results',res)}{''.join(box('The table' if m['title'].startswith('The table') else m['title'],m['body'],'tab') for m in a['more'])}{box('In brief',items(a['briefs']))}{box('Small ads',items(a['ads']),'ads')}</div>
<p class="also">{" ".join(links)}</p>'''
def glove(m,corner): return f'<img src="img/box/{ID[m]}-{corner}.webp" width="480" height="600" alt="">'
def tapes(a,keep):
    """A playoff look-ahead: the tale of the tape, one semi-final at a time."""
    big=[g for g in a['games'] if g['rounds']]; small=[g for g in a['games'] if not g['rounds']]; days=c.weekend(a['year'],a['week']); o=other(a)
    def ring(g):
        A,B=nm(g['a']),nm(g['b']); rows=''.join(f'<tr class="w{w}"><td>{x}</td><th scope="row">{l}</th><td>{y}</td></tr>' for l,x,y,w in g['tape'])
        return f'''<section class="ring" id="{c.anchor(g["a"],g["b"])}"><div class="corner"><div class="cr">{glove(g["a"],"red")}<h2>{A}</h2></div><div class="cb">{glove(g["b"],"blue")}<h2>{B}</h2></div>
<table><caption>{g["name"]}</caption><thead class="sr"><tr><th>{A}</th><th></th><th>{B}</th></tr></thead><tbody>{rows}</tbody></table></div>
<ol class="rounds">{''.join(f'<li class="{"cr" if r["corner"]=="a" else "cb"}"><span class="n">Round {i}</span><b>{r["figure"]}</b><div><h3>{r["title"]}</h3><p>{r["body"]}</p></div></li>' for i,r in enumerate(g["rounds"],1))}</ol></section>'''
    strip=lambda g:f'<article id="{c.anchor(g["a"],g["b"])}"><div class="vs"><div class="cr">{glove(g["a"],"red")}<b>{nm(g["a"])}</b></div><div class="cb">{glove(g["b"],"blue")}<b>{nm(g["b"])}</b></div></div><h3>{g["name"]}</h3><p>{g["text"]}</p></article>'
    fix=' '+tip('Corrected since. '+' '.join(f"{day(x['date'])}: {x['why']}" for x in a['corrected']),'Corrections') if a['corrected'] else ''
    links=([f'<a href="{c.address(a["year"],a["week"],a["kind"])}">Permanent link</a>'] if keep else [])+([f'<a href="{c.address(*o)}">Look-back at week {o[1]}</a>'] if o else [])+[f'<a href="data.html#/week/{a["year"]}/{a["week"]}">Week {a["week"]} data</a>','<a href="archive.html">Archive</a>']
    face=lambda m:f'<img src="img/{ID[m]}_win.webp" width="480" height="600" loading="lazy" alt="">'
    ro=a['circle']; rps=f'<section><h2>Rock, paper, scissors</h2><div class="rps">{"".join(f"<div>{face(p)}<p><b>{nm(p)}</b> beats <b>{nm(q)}</b></p><strong>{x}–{y}</strong></div>" for p,q,x,y in ro["sides"])}</div><p>{ro["text"]}</p></section>' if ro else ''
    return f'''<header><h1>Tale of the tape</h1><p>Week {a["week"]}, {days}. {a["lead"]}{fix}</p><div class="pick" role="group" aria-label="Pick a game" hidden>{''.join(f'<button type="button" data-g="{c.anchor(g["a"],g["b"])}">{nm(g["a"])} v {nm(g["b"])}</button>' for g in big) if len(big)>1 else ''}</div></header>
<section class="belt"><h2>{a["headline"]["title"]}</h2>{a["headline"]["body"]}</section>
{''.join(ring(g) for g in big)}
<div class="rest">{rps}<div class="more">{''.join(f'<section><h3>{m["title"]}</h3>{m["body"]}</section>' for m in a['more'])}</div>{f'<section><h2>The toilet bowl</h2><div class="bouts">{"".join(strip(g) for g in small)}</div></section>' if small else ''}<p class="also">{" ".join(links)}</p></div>
<script>(()=>{{const P=document.querySelector('.pick'),B=[...P.children],R=[...document.querySelectorAll('.ring')],go=i=>{{B.forEach((b,j)=>b.setAttribute('aria-pressed',i===j));R.forEach((r,j)=>r.hidden=i!==j)}},at=()=>{{const i=B.findIndex(b=>'#'+b.dataset.g===location.hash);if(i>=0){{go(i);R[i].scrollIntoView()}}}};if(B.length<2)return;P.hidden=false;go(0);at();addEventListener('hashchange',at);B.forEach((b,i)=>b.onclick=()=>go(i))}})()</script>'''
def article(a,h1,keep=True):
    if news(a)=='tape': return tapes(a,keep)
    if 'paper' in a: return newspaper(a,keep)
    data=lambda g:f'data.html#/game/{a["year"]}/{a["week"]}/{html.escape(g["a"])}'
    told={s['id'] for s in a.get('stories',[])}; rid=lambda g:'' if c.anchor(g['a'],g['b']) in told else f' id="{c.anchor(g["a"],g["b"])}"'
    if 'stories' in a: games=''.join(f'<section{" id="+chr(34)+s["id"]+chr(34) if s["id"] else ""}><h2>{s["title"]}</h2>{s["body"]}</section>' for s in a['stories'])+'<section><h2>The scores</h2><div class="res">'+''.join(f'<a href="{data(g)}"{rid(g)}><b>{nm(g["a"])}</b><span>{g["score"][0]:.2f}–{g["score"][1]:.2f}</span><b>{nm(g["b"])}</b></a>' for g in a['games'])+'</div></section>'
    else: games=''.join(f'<section id="{c.anchor(g["a"],g["b"])}"><h2>{nm(g["a"])} v {nm(g["b"])}</h2>{g["body"]}<p class="also"><a href="data.html#/game/{a["year"]}/{a["week"]}/{html.escape(g["a"])}">Line-ups and scores</a></p></section>' for g in a['games'])
    more=''.join(f'<section><h2>{m["title"]}</h2>{m["body"]}</section>' for m in a['more'])
    o=other(a); u=c.address(a['year'],a['week'],a['kind']); fix=' '+tip('Corrected since. '+' '.join(f"{day(x['date'])}: {x['why']}" for x in a['corrected']),'Corrections') if a['corrected'] else ''
    links=([f'<a href="{u}">Permanent link</a>'] if keep else [])+([f'<a href="{c.address(*o)}">{c.KIND[o[2]]} to week {o[1]}</a>' if o[2]=='ahead' else f'<a href="{c.address(*o)}">{c.KIND[o[2]]} at week {o[1]}</a>'] if o else [])+[f'<a href="data.html#/week/{a["year"]}/{a["week"]}">Week {a["week"]} data</a>']+([] if keep else ['<a href="archive.html">Archive</a>'])
    return f'{CSS}<h1>{h1}</h1><p class="when">{wk(a) if keep else a["year"]}. Written on {day(a["written"])}.{fix}</p><p class="lead">{a["lead"]}</p>{games}{more}<p class="also">{" ".join(links)}</p>'
for f,k,t,none in(('this-week.html','ahead','This week','The first look-ahead of the season comes out on the Wednesday before week 1.'),('last-week.html','back','Last week','The first look-back of the season comes out on the Tuesday after week 1.')):
    a=c.newest(k); page(f,t,a['title'] if a else none,article(a,t) if a else f'<h1>{t}</h1><p class="lead">{none}</p>',cls=news(a))
for a in A:
    t=f"Week {a['week']} look-{a['kind']}"; page(c.address(a['year'],a['week'],a['kind']),f"{t}, {a['year']}",a['title'],article(a,t,False),cls=news(a))
C={p:x for p,_,x in PAGES}
rows=''
for y in sorted({a['year'] for a in A},reverse=True):
    W=sorted({a['week'] for a in A if a['year']==y},reverse=True); T={(a['week'],a['kind']):a for a in A if a['year']==y}
    cell=lambda w,k:f'<a href="{c.address(y,w,k)}">{T[w,k]["title"]}</a>' if (w,k) in T else '–'
    rows+=f'<section id="y{y}"><h2>{y}</h2><div class="scroll"><table class="arc"><thead><tr><th>Week</th><th>Look-ahead</th><th>Look-back</th></tr></thead><tbody>'+''.join(f'<tr><td><a href="data.html#/week/{y}/{w}">{w}</a></td><td>{cell(w,"ahead")}</td><td>{cell(w,"back")}</td></tr>' for w in W)+'</tbody></table></div></section>'
page('archive.html','Archive','Every look-ahead and look-back, week by week.','<style>.arc td{vertical-align:top}.arc td:first-child{width:3.5em}.arc a{display:inline-block;padding:4px 0}</style><h1>Archive</h1>'+rows)
b,n=c.newest('back'),c.newest('ahead'); card=lambda p,t,d:f'<a href="{p}" style="--t:{C[p]}"><b>{t}</b><span>{d}</span></a>'
say_=lambda a,x:f'Week {a["week"]}. {a["title"]}' if a else x
page('commentary.html','Commentary','A look-ahead to each week of the redraft league, a look-back at the last one, and an archive.',f'''<style>h1{{font-size:clamp(22px,8.4cqw,100px)}}</style><h1>Commentary</h1><section><div class="on2">{card('this-week.html','This week',say_(n,'The look-ahead.'))}{card('last-week.html','Last week',say_(b,'The look-back.'))}{card('archive.html','Archive','Every look-ahead and look-back, week by week.').replace('<a ','<a class="wide" ')}</div></section>''')
moved('semis.html',c.address(2026,16,'ahead'))
