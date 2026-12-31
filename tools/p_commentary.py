"""News: This week, Last week, the archive, and one page for every article ever published. The articles come from commentary/ and are never rewritten here."""
from base import *
import re,commentary as c
import fights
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
    D=date.fromisoformat(a['paper']); S=a['stories']; told={s['id'] for s in S}; data=lambda g:f'history-seasons.html#/game/{a["year"]}/{a["week"]}/{html.escape(g["a"])}'; one=lambda n:next(s for s in S if s['size']==n)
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
    late=' '+tip(f'Written on {day(a["written"])}, after the games, using only what was known before them.','When this was written') if a.get('late') else ''
    fix=' '+tip('Corrected since. '+' '.join(f"{day(x['date'])}: {x['why']}" for x in a['corrected']),'Corrections') if a['corrected'] else ''
    links=([f'<a href="{c.address(a["year"],a["week"],a["kind"])}">Permanent link</a>'] if keep else [])+([f'<a href="{c.address(*o)}">Look-back at week {o[1]}</a>'] if o else [])+[f'<a href="history-seasons.html#/week/{a["year"]}/{a["week"]}">Week {a["week"]} data</a>','<a href="archive.html">Archive</a>']
    face=lambda m:f'<img src="img/{ID[m]}_win.webp" width="480" height="600" loading="lazy" alt="">'
    ro=a['circle']; rps=f'<section><h2>Rock, paper, scissors</h2><div class="rps">{"".join(f"<div>{face(p)}<p><b>{nm(p)}</b> beats <b>{nm(q)}</b></p><strong>{x}–{y}</strong></div>" for p,q,x,y in ro["sides"])}</div><p>{ro["text"]}</p></section>' if ro else ''
    return f'''<header><h1>Tale of the tape</h1><p>Week {a["week"]}, {days}. {a["lead"]}{late}{fix}</p></header>
<section class="belt"><h2>{a["headline"]["title"]}</h2>{a["headline"]["body"]}</section>
{''.join(ring(g) for g in big)}
<div class="rest">{rps}<div class="more">{''.join(f'<section><h3>{m["title"]}</h3>{m["body"]}</section>' for m in a['more'])}</div>{''.join(f'<section><h2>{t}</h2><div class="bouts">{"".join(strip(g) for g in L)}</div></section>' for t,L in (('Third place',[g for g in small if g['stage']=='third']),('The toilet bowl',[g for g in small if g['stage']!='third'])) if L)}<p class="also">{" ".join(links)}</p></div>'''
def fightcard(a,keep):
    """A regular-season look-ahead: a fight card. One or two main events, then the rest, then the table as a line of who is in and who is out."""
    G=a['games']; K=a['card']; days=c.weekend(a['year'],a['week']); o=other(a); from_=fights.nth; top=K['top']; n=len(G)*2; old=not K['weeks']
    badge=lambda g,i:f'<i>{from_(g["place"][i])}</i>' if g['place'][i] and not old else ''
    def way(q,k): t=from_(q[0]) if q[0]==q[1] else f'{from_(q[0])} to {from_(q[1])}'; return f'<div class="way"><span>{k}</span><ol aria-label="{t}">{"".join(f"<li{" class=on" if q[0]<=i<=q[1] else ""}>{i}</li>" for i in range(1,n+1))}</ol></div>'
    stake=lambda g:'' if old else '<div class="stakes">'+''.join(f'<div class="{k}"><h4>{nm(g[m])}, {from_(g["place"][i])} now</h4>{way(g["ways"][i][1],"Win")}{way(g["ways"][i][0],"Lose")}</div>' for i,(m,k) in enumerate((('a','cr'),('b','cb'))))+'</div>'
    def main(g):
        rows=''.join(f'<tr class="w{w}"><td>{x}</td><th scope="row">{l}</th><td>{y}</td></tr>' for l,x,y,w in g['tape'] if l!='Place')
        return f'''<section class="big" id="{c.anchor(g["a"],g["b"])}"><div class="corner"><div class="cr">{glove(g["a"],"red")}{badge(g,0)}<h2>{nm(g["a"])}</h2></div><div class="cb">{glove(g["b"],"blue")}{badge(g,1)}<h2>{nm(g["b"])}</h2></div>
<table><caption>{g["name"]}</caption><thead class="sr"><tr><th>{nm(g["a"])}</th><th></th><th>{nm(g["b"])}</th></tr></thead><tbody>{rows}</tbody></table></div><div class="say"><p>{g["text"]}</p><p><b>{g["stake"]}</b></p></div>{stake(g)}</section>'''
    def small(g):
        t={l:(x,y) for l,x,y,_ in g['tape']}; r=t.get('Record',('','')); h=t['Head to head']
        return f'''<article id="{c.anchor(g["a"],g["b"])}"><div class="vs"><div class="cr">{glove(g["a"],"red")}{badge(g,0)}<b>{nm(g["a"])}</b></div><div class="cb">{glove(g["b"],"blue")}{badge(g,1)}<b>{nm(g["b"])}</b></div></div><p class="strip"><span>{r[0]}</span><span>{h[0]}<i>Head to head</i>{h[1]}</span><span>{r[1]}</span></p><h3>{g["name"]}</h3><p class="what">{g["text"]}</p>{stake(g)}</article>'''
    late=' '+tip(f'Written on {day(a["written"])}, after the games, using only what was known before them.','When this was written') if a.get('late') else ''
    fix=' '+tip('Corrected since. '+' '.join(f"{day(x['date'])}: {x['why']}" for x in a['corrected']),'Corrections') if a['corrected'] else ''
    links=([f'<a href="{c.address(a["year"],a["week"],a["kind"])}">Permanent link</a>'] if keep else [])+([f'<a href="{c.address(*o)}">Look-back at week {o[1]}</a>'] if o else [])+[f'<a href="history-seasons.html#/week/{a["year"]}/{a["week"]}">Week {a["week"]} data</a>','<a href="archive.html">Archive</a>']
    when='finish the regular season in' if K['final'] else 'be in after this week'
    how=f'Every way the {"games left" if K["final"] else "five games this week"} can go. Teams level on wins are split by points scored. That is left open when the gap is {K["swing"]} points or less, the biggest swing between two teams in {"that many weeks" if K["final"] and K["weeks"]+1<league.SEASON[a["year"]]["regular_weeks"] else "a week"} this season.'
    key='' if old else f'<p class="key"><b class="k on">{top-1}</b><b class="k on">{top}</b><b class="k">{top+1}</b> <span>Under each fight: the best and worst place he can {when}, if he wins and if he loses. The top {["","one","two","three","four","five","six"][top]} make the playoffs. {tip(how,"How this is worked out")}</span></p>'
    cut='' if old else '<h2>The cut</h2><ol class="cut">'+''.join(f'<li{" class=in" if i<top else ""}><i>{i+1}</i><img src="img/{ID[m]}.webp" width="480" height="600" alt=""><b>{nm(m)}</b><div style="--w:{x/K["weeks"]*100:.1f}%;--n:{K["weeks"]}"></div><span>{x}–{y}</span></li>' for i,(m,x,y) in enumerate(K['cut']))+'</ol>'
    more=f'<div class="more">{"".join(f"<section><h3>{m["title"]}</h3>{m["body"]}</section>" for m in a["more"])}</div>' if a['more'] else ''
    return f'''<div class="fight"><header><h1>Fight night</h1><p>Week {a["week"]}, {days}. {a["lead"]}{late}{fix}</p></header>
<section class="belt"><h2>{a["headline"]["title"]}</h2>{a["headline"]["body"]}</section>
{key}{"".join(main(g) for g in G if g["main"])}<h2 class="also2">Also on the card</h2><section class="bouts{" four" if sum(not g["main"] for g in G)==4 else ""}">{"".join(small(g) for g in G if not g["main"])}</section>
<div class="rest">{more}{cut}<p class="also">{" ".join(links)}</p></div></div>'''
def article(a,h1,keep=True):
    if 'card' in a: return fightcard(a,keep)
    if news(a)=='tape': return tapes(a,keep)
    if 'paper' in a: return newspaper(a,keep)
    data=lambda g:f'history-seasons.html#/game/{a["year"]}/{a["week"]}/{html.escape(g["a"])}'
    told={s['id'] for s in a.get('stories',[])}; rid=lambda g:'' if c.anchor(g['a'],g['b']) in told else f' id="{c.anchor(g["a"],g["b"])}"'
    if 'stories' in a: games=''.join(f'<section{" id="+chr(34)+s["id"]+chr(34) if s["id"] else ""}><h2>{s["title"]}</h2>{s["body"]}</section>' for s in a['stories'])+'<section><h2>The scores</h2><div class="res">'+''.join(f'<a href="{data(g)}"{rid(g)}><b>{nm(g["a"])}</b><span>{g["score"][0]:.2f}–{g["score"][1]:.2f}</span><b>{nm(g["b"])}</b></a>' for g in a['games'])+'</div></section>'
    else: games=''.join(f'<section id="{c.anchor(g["a"],g["b"])}"><h2>{nm(g["a"])} v {nm(g["b"])}</h2>{g["body"]}<p class="also"><a href="history-seasons.html#/game/{a["year"]}/{a["week"]}/{html.escape(g["a"])}">Line-ups and scores</a></p></section>' for g in a['games'])
    more=''.join(f'<section><h2>{m["title"]}</h2>{m["body"]}</section>' for m in a['more'])
    o=other(a); u=c.address(a['year'],a['week'],a['kind']); fix=' '+tip('Corrected since. '+' '.join(f"{day(x['date'])}: {x['why']}" for x in a['corrected']),'Corrections') if a['corrected'] else ''
    links=([f'<a href="{u}">Permanent link</a>'] if keep else [])+([f'<a href="{c.address(*o)}">{c.KIND[o[2]]} to week {o[1]}</a>' if o[2]=='ahead' else f'<a href="{c.address(*o)}">{c.KIND[o[2]]} at week {o[1]}</a>'] if o else [])+[f'<a href="history-seasons.html#/week/{a["year"]}/{a["week"]}">Week {a["week"]} data</a>']+([] if keep else ['<a href="archive.html">Archive</a>'])
    return f'{CSS}<h1>{h1}</h1><p class="when">{wk(a) if keep else a["year"]}. Written on {day(a["written"])}.{fix}</p><p class="lead">{a["lead"]}</p>{games}{more}<p class="also">{" ".join(links)}</p>'
# The first three articles were saved before games had links. Their words never change, so the links are put in here. From week 16's look-back on they come with the article
LINKS={(2026,15,'ahead'):[('which he has done once this season',(2026,10,"O'Keefe")),('the 2023 semi-final',(2023,16,'Phil')),('the 2021 final',(2021,17,'Miguel')),('the 2022 semi-final',(2022,16,'Miguel')),('in week 6',(2026,6,'Miguel'))],
 (2026,15,'back'):[('scored 2.96 points',(2026,14,'George')),('made 6.46 points',(2026,15,'Aaron')),('by 3.06 points on Sunday',(2026,15,'Nelms')),('Phil won by 34.56 points',(2026,15,'Phil')),('lost to Rosen by 12.6 points',(2026,15,'Rosen')),('Miguel won by 45.4 points',(2026,15,'Miguel')),('114.46 points',(2026,15,'Ben')),('221.14 points',(2026,12,'Ben')),('Lamb','CeeDee Lamb'),('St. Brown','Amon-Ra St. Brown')],
 (2026,16,'ahead'):[('in week 9',(2026,9,'Phil')),('the 2024 semi-final',(2024,16,'Nelms')),('the 2020 semi-final',(2020,15,'Ben')),('the 2021 final',(2021,17,'Miguel')),('the 2022 semi-final',(2022,16,'Miguel')),('played Miguel last week',(2026,15,'Miguel')),('beating O’Keefe in the final',(2025,17,'George'))]}
def linked(a):
    K=LINKS.get((a['year'],a['week'],a['kind']),[]); left=dict(K)
    def go(x,k=''):
        if isinstance(x,dict): return {q:go(v,q) for q,v in x.items()}
        if isinstance(x,list): return [go(v,k) for v in x]
        if isinstance(x,str) and k in('body','text','stake'):
            for w,g in list(left.items()):
                if w in x: x=x.replace(w,'<<'+w+'|'+(g if isinstance(g,str) else ','.join(map(str,g)))+'>>',1); del left[w]
        return x
    b=go(a); assert not left,f'{a["year"]} week {a["week"]}, {a["kind"]}: {list(left)} is not in the article'; return b
def chat(a):
    """What WhatsApp shows under a link to an article."""
    h,d=(a['stories'][0]['title'],a['stories'][0]['deck']) if a['kind']=='back' else (lambda s:(s['title'],s['text']))(c.headlines(a)[0])
    return f"Week {a['week']} look-{a['kind']}, {a['year']} | League of Extraordinary Cunts",html.unescape(re.sub('<[^>]+>','',f'{h}. {d}')),c.preview(a)
for f,k,t,none in(('this-week.html','ahead','This week','The first look-ahead of the season comes out on the Thursday of week 1.'),('last-week.html','back','Last week','The first look-back of the season comes out on the Tuesday after week 1.')):
    a=c.newest(k); page(f,t,a['title'] if a else none,article(linked(a),t) if a else f'<h1>{t}</h1><p class="lead">{none}</p>',cls=news(a),share=chat(a) if a else None)
for a in A:
    t=f"Week {a['week']} look-{a['kind']}"; page(c.address(a['year'],a['week'],a['kind']),f"{t}, {a['year']}",a['title'],article(linked(a),t,False),cls=news(a),share=chat(a))
C={p:x for p,_,x in PAGES}
rows=''
for y in sorted({a['year'] for a in A},reverse=True):
    W=sorted({a['week'] for a in A if a['year']==y},reverse=True); T={(a['week'],a['kind']):a for a in A if a['year']==y}
    cell=lambda w,k:f'<a href="{c.address(y,w,k)}">{T[w,k]["title"]}</a>' if (w,k) in T else '–'
    rows+=f'<section id="y{y}"><h2>{y}</h2><div class="scroll"><table class="arc"><thead><tr><th>Week</th><th>Look-ahead</th><th>Look-back</th></tr></thead><tbody>'+''.join(f'<tr><td><a href="history-seasons.html#/week/{y}/{w}">{w}</a></td><td>{cell(w,"ahead")}</td><td>{cell(w,"back")}</td></tr>' for w in W)+'</tbody></table></div></section>'
page('archive.html','Archive','Every look-ahead and look-back, week by week.','<style>.arc td{vertical-align:top}.arc td:first-child{width:3.5em}.arc a{display:inline-block;padding:4px 0}</style><h1>Archive</h1>'+rows)
moved('commentary.html','./')
moved('semis.html',c.address(2026,16,'ahead'))
