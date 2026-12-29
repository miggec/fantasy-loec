"""Shared pieces for the redraft bills. Run build.py to write ../*.html"""
import json,os,re,sys,html,hashlib
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'db'))
import league
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..'); import pips; D=league.legacy()
CHN={y:league.champion(y) for y in league.YEARS if league.champion(y)}; TOILET={y:league.toilet(y) for y in league.YEARS if league.toilet(y)}; NOW=league.YEARS[-1]; LIVE=league.is_live(NOW)
CUR=['Phil','Nelms','Ben','Tommy','Rosen','Fiely',"O'Keefe",'Aaron','Miguel','George']; assert set(CUR)==set(league.CURRENT),'the managers in base.py are not the current ones in the database'
ID={'Phil':'phil','Nelms':'nelms','Ben':'ben','Tommy':'tommy','Rosen':'rosen','Fiely':'fiely',"O'Keefe":'okeefe','Aaron':'aaron','Miguel':'miguel','George':'george','Taco':'tpower','Abs':'abdulla','Rob':'rob','Spreadsheet':'sheet','Ghost':'ghost'}
COL=dict(phil='#ffd23f',nelms='#f58f7f',ben='#ffb75e',tommy='#c5cbd6',rosen='#8bb0f5',fiely='#7ccbf4',okeefe='#f7a06f',aaron='#f4b8a0',miguel='#7fd6c4',george='#a9b9ff',tpower='#e3c9f7',abdulla='#a5e0d6',rob='#f0b0a0',sheet='#f3d9a4',ghost='#8d7bb8')
MAIN=[('index.html','News','#f9d648'),('league.html','League','#a9d8b8'),('history.html','History','#a8cfe8'),('lore.html','Lore','#e3d3b4')]
LEAGUE=[('standings.html','Overall standings','#f3dc8c'),('seasons.html','Season summaries','#c3dff0'),('managers.html','Manager profiles','#f7b56c'),('trophies.html','Trophy hall','#bfe3ef'),('rules.html','Rules','#fff3d6')]
LORE=[('trades.html','Trades','#8fd8cf'),('money.html','The money','#bfe08a'),('drafts.html','Draft stories','#f4c0e0'),('records.html','Records','#ffcf8a'),('rivals.html','Rivals','#b8d4f7'),('belt.html','Championship belt','#f0c869'),('yard.html','One yard','#a9dcae'),('ghost.html','The ghost','#c9b8e8')]
RECORDS=[('history-seasons.html','Seasons','#b8dccb'),('history-drafts.html','Drafts','#e2cdeb'),('history-moves.html','Moves','#f6d2a2'),('history-managers.html','Managers','#f3c6b8'),('history-players.html','Players','#c6d5f4'),('history-ratings.html','Ratings','#f0e092')]   # explore.js draws these and Data
HIST=RECORDS+[('data.html','Data','#cfe0a4')]
COMM=[('this-week.html','This week','#fbe489'),('last-week.html','Last week','#ffcf8a'),('archive.html','Archive','#e8dcae')]
SUB={'index.html':COMM,'league.html':LEAGUE,'history.html':HIST,'lore.html':LORE}  # the pages under each main page
BROWSER=[p for p,_,_ in HIST]+['rivals.html']   # pages that write names in the browser
PAGES=MAIN+COMM+LEAGUE+HIST+LORE
CSSV=hashlib.sha1(open(os.path.join(OUT,'bill.css'),'rb').read()).hexdigest()[:8]  # a new address for every new stylesheet, so nobody gets a new page with an old one
PAPER={p:c for p,_,c in PAGES}
def nm(o): return 'Taco team' if o=='Taco' else html.escape(o.replace("'",'’'),quote=False)
def med(o,mood='',cap=None,s=None):
    i=ID[o]; m='' if i in('ghost','sheet','tpower','abdulla','rob') else mood
    return f'<figure class="med"{f" style=--s:{s}px" if s else ""}><span style="--c:{COL[i]}"><img src="img/{i}{"_"+m if m else ""}.webp" width="480" height="600" loading="lazy" alt=""></span><figcaption>{cap or nm(o)}</figcaption></figure>'
def tip(t,about='More about this'):
    """A ? button that shows an explanation. How a figure is worked out goes in one of these, never in a paragraph."""
    e=html.escape(t); return f'<button type="button" class="tip" data-tip="{e}" aria-label="{html.escape(about)}. {e}">?</button>'
def link(i,name):
    """The copy icon beside a clause, a section or a manager. It is a real link, so it still works without JavaScript."""
    return f'<a class="cp" href="#{i}" aria-label="Copy the link to {name}" title="Copy the link to {name}"><svg viewBox="0 0 20 20" aria-hidden="true"><path class="c" d="M7 6V2h11v12h-4M2 6h12v12H2z"/><path class="t" d="M3 11l5 5 9-12"/></svg></a>'
COPYJS='''<div id="said" role="status"></div><script>(()=>{const S=document.getElementById('said');let t;
const old=u=>{const x=document.createElement('textarea');x.value=u;x.style.cssText='position:fixed;top:0;opacity:0';document.body.append(x);x.select();const ok=document.execCommand('copy');x.remove();return ok};
document.querySelectorAll('.cp').forEach(a=>a.addEventListener('click',async e=>{if(e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();let ok=true;try{await navigator.clipboard.writeText(a.href)}catch{ok=old(a.href)}
if(!ok){location.hash=a.hash;return}clearTimeout(t);document.querySelectorAll('.cp.ok').forEach(x=>x.classList.remove('ok'));a.classList.add('ok');S.textContent='Copied the link'+a.getAttribute('aria-label').slice(13);t=setTimeout(()=>{a.classList.remove('ok');S.textContent=''},1800)}));
/* the fonts arrive after the browser has gone to the place in the address, and move it, so go there again unless the reader has moved */
const root=document.documentElement.style;let moved=!location.hash||performance.getEntriesByType('navigation')[0]?.type!=='navigate';if(!moved)root.scrollBehavior='auto';   // no gliding until it is there
['wheel','touchstart','keydown','pointerdown','hashchange'].forEach(k=>addEventListener(k,()=>{moved=true;root.scrollBehavior=''},{once:true,passive:true}));
const land=()=>{const e=!moved&&document.getElementById(decodeURIComponent(location.hash.slice(1)));if(e)e.scrollIntoView({behavior:'instant'})};document.fonts.ready.then(land);addEventListener('load',land)})()</script>'''   # what makes the copy icons work. Give it to page() as js on any page that has one
SRC=f'Results run to week {league.finished(NOW)} of {NOW}. ESPN deleted the first three seasons, so nearly all the fixtures and scores of 2015 and 2016 are lost, 2017’s fixtures are worked out from the results, and the first three champions come from what members remember. Head-to-head records include playoff and consolation games. A player’s points count only when he was in the starting line-up.'
TIPJS='''<div id="tip" role="tooltip" hidden></div><script>(()=>{const T=document.getElementById('tip');let on=null,pin=false;
const hide=()=>{T.hidden=true;on=null;pin=false},show=b=>{on=b;(b.closest('dialog')||document.body).append(T);const L=b.dataset.tip.split('\\n');T.textContent=L[0];L.slice(1).forEach(x=>{const d=document.createElement('div'),[,y,t]=x.match(/^(\\d{4})(?:: (.*))?$/)||[,'',x];d.className='ln';if(y){const s=document.createElement('b');s.textContent=y;d.append(s)}d.append(t||'');T.append(d)});if(b.dataset.go){const a=document.createElement('a');a.href=b.dataset.go;a.textContent='See the game';T.append(' ',a)}if(b.dataset.about){const a=document.createElement('a');a.href=b.dataset.about;a.textContent='About the award';T.append(' ',a)}T.hidden=false;const r=b.getBoundingClientRect(),w=T.offsetWidth,h=T.offsetHeight,W=document.documentElement.clientWidth;T.style.left=Math.max(8,Math.min(W-w-8,r.left+r.width/2-w/2))+'px';T.style.top=(r.bottom+h+12>innerHeight&&r.top>h+12?r.top-h-8:r.bottom+8)+'px'};
document.querySelectorAll('.tip').forEach(b=>{b.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'&&!pin)show(b)});b.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'&&!pin)hide()});b.addEventListener('focus',()=>{if(b.matches(':focus-visible'))show(b)});b.addEventListener('blur',hide);b.addEventListener('click',e=>{if(b.dataset.award)return hide();const to=b.dataset.go||b.dataset.about;if(!e.detail&&to&&on===b)return location.href=to;e.stopPropagation();if(on===b&&pin)hide();else{show(b);pin=true}})});
T.addEventListener('pointerdown',e=>{if(e.target.closest('a'))e.preventDefault()});document.addEventListener('click',hide);document.addEventListener('keydown',e=>{if(e.key==='Escape')hide()});addEventListener('scroll',hide,{passive:true,capture:true});addEventListener('resize',hide)})()</script>'''
def P(*a): return ''.join(f'<p>{x}</p>' for x in a)
def paras(t):
    """Paragraphs split by |. The links to games are made first, because they have a | in them too."""
    import prose; return P(*prose.games(t,t[:40]).split("|"))
def scene(n,alt,cap=''): return f'<figure class="scene"><img src="img/s-{n}.webp" width="1800" height="840" alt="{html.escape(alt)}"{"" if n=="stage" or n.startswith("champion") else " loading=lazy"}>{f"<figcaption>{cap}</figcaption>" if cap else ""}</figure>'
_f=[0]
def act(who,title,text,end='',date='',deal=None,id=''):
    """who: [(name,mood),…]; text: paragraphs split by |; deal: [(name,got),(name,got)]"""
    _f[0]+=1; dl=''.join(f'<div><b>{nm(a)} got</b>{b}</div>' for a,b in deal) if deal else ''
    return f'<article class="act{" r" if _f[0]%2==0 else ""}"{f" id={id}" if id else ""}><div class="who">{"".join(med(o,m) for o,m in who)}</div><div>{f"<p class=d>{date}</p>" if date else ""}<h3>{title}</h3>{f"<div class=deal>{dl}</div>" if dl else ""}{paras(text)}{f"<p class=end>{end}</p>" if end else ""}</div></article>'
def sec(t,body,sub='',id=''): _f[0]=0; return f'<section{f" id={id}" if id else ""}><h2>{t}</h2>{f"<p class=sub>{sub}</p>" if sub else ""}{body}</section>'
def two(L): return '<div class="two">'+''.join(f'<div>{f"<span class=fig>{a}</span>" if a else ""}<h3>{b}</h3>{paras(c)}</div>' for a,b,c in L)+'</div>'
def table(head,rows,num=(),win=None): return '<div class="scroll"><table><thead><tr>'+''.join(f'<th{" class=n" if i in num else ""}>{h}</th>' for i,h in enumerate(head))+'</tr></thead><tbody>'+''.join(f'<tr{" class=w" if win and win(r) else ""}>'+''.join(f'<td{" class=n" if i in num else ""}>{c}</td>' for i,c in enumerate(r))+'</tr>' for r in rows)+'</tbody></table></div>'
def page(f,title,desc,body,js='',cls='',share=None):   # share: what a chat shows for the link, if not the usual (title, line, picture)
    import prose,players,honours; news=bool({'news','tape'}&set(cls.split())); body=honours.links(players.positions(players.links(prose.games(body,f),news)),f,news); prose.finish()
    t='The redraft league' if f=='index.html' else f'{title} | The redraft league'
    deep='/' in f; home=f.split('/')[0]+'.html' if deep else f   # archive/x.html belongs to archive.html
    up=next((m for m,L in SUB.items() if home==m or home in [p for p,_,_ in L]),None)
    link=lambda p,n,c:f'<a href="{"./" if p=="index.html" else p}" style="--t:{c}"{" aria-current=page" if p==f else " aria-current=true" if p==home else ""}><span>{n}</span></a>'
    # Wide screens show every page down the side. Phones show the four main pages as tabs, with the current one's pages in a row underneath.
    tab=lambda p,n,c:f'<li>{link(p,n,c)}</li>'
    nav=f'''<nav class="index" aria-label="Pages"><ul>{''.join(f'<li>{link(p,n,c)}'+('<ul>'+''.join(tab(*x) for x in SUB[p])+'</ul>' if p in SUB else '')+'</li>' for p,n,c in MAIN)}</ul></nav>
<nav class="tabs4" aria-label="Main pages"><ul>{''.join(tab(p,n,c).replace('<a ','<a aria-current=true ') if p==up and p!=f else tab(p,n,c) for p,n,c in MAIN)}</ul></nav>
<nav class="strip" aria-label="Pages in {next(n for p,n,_ in MAIN if p==up)}" style="--s:{next(c for p,_,c in MAIN if p==up)}"><ul>{''.join(tab(*x) for x in SUB[up])}</ul></nav>
<script>{{const s=document.querySelector('.strip'),u=s.firstChild,c=u.querySelector('[aria-current]'),f=()=>s.classList.toggle('more',u.scrollWidth-4>u.scrollLeft+u.clientWidth);if(c)u.scrollLeft=c.offsetLeft-u.clientWidth/2+c.offsetWidth/2;u.onscroll=f;addEventListener('resize',f);f();document.fonts.ready.then(f)}}</script>'''
    red={'trades.html':'#8f0d18','seasons.html':'#8f0d18','data.html':'#7d0c15','ghost.html':'#7d0c15','rivals.html':'#8f0d18','managers.html':'#8a0c16','records.html':'#8f0d18','money.html':'#8f0d18'}.get(f,'#8f0d18')
    h=f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<title>{t}</title>
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="description" content="{html.escape(desc)}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#4b2736">
<meta property="og:title" content="{html.escape(share[0] if share else t.replace("The redraft league","League of Extraordinary Cunts"))}">
<meta property="og:description" content="{html.escape(share[1] if share else desc.replace("redraft league","league"))}">
<meta property="og:image" content="https://loec.miguelcortes.co.uk/{share[2] if share else "share.jpg" if f=="index.html" else "share/"+("commentary" if up=="index.html" else f[:-5])+".jpg"}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/ghost.webp">
<link rel="preload" href="fonts/gravitas.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="bill.css?v={CSSV}">
<style>:root{{--paper:{dict(news="#f1ebdc",tape="#fff").get(cls) or PAPER[home]};--red:{red}}}</style>
</head>
<body>
<div class="folder"><a class="label" href="./">The League of Extraordinary C——s</a>
{nav}
<div class="sheet"><main class="bill{" "+cls if cls else ""}"><div class="in">
{body}
</div></main>
<footer><p>{pips.pip(1)} One for every championship a manager has won.</p><p>Sleeper records since 2018, and a spreadsheet from ESPN before that. {tip(SRC,'Sources')}</p><p><a href="https://fantasy.miguelcortes.co.uk/">All leagues</a> · <a href="https://dynasty.miguelcortes.co.uk/album/">The dynasty league’s sticker album</a></p></footer>
</div></div>
{js}
{TIPJS}
</body>
</html>
'''
    if f in('data.html','rivals.html'): h=h.replace('</body>',pips.SCRIPT+'\n</body>')
    if cls!='news': h=pips.add(h)
    if '<x-pip' not in h.split('<footer>')[0] and f not in BROWSER: h=re.sub(r'<p>(<x-pip[^>]*></x-pip>) One for every.*?</p>','',h,count=1)
    if f=='seasons.html': h=h.replace(' One for every championship a manager has won.',' One for every championship a manager had won at the time.')
    if deep: h=re.sub(r'((?:href|src)=")(?![a-z]+:|#|/)(?:\./)?',r'\1../',h); os.makedirs(os.path.dirname(os.path.join(OUT,f)),exist_ok=True)
    open(os.path.join(OUT,f),'w').write(h); print(f'{f:14}{len(h)//1024:4} KB')
def moved(old,new):
    """An old address that sends people on to the new one. Never delete one of these."""
    open(os.path.join(OUT,old),'w').write(f'''<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><title>Moved | The redraft league</title><meta name="robots" content="noindex, nofollow, noarchive"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="refresh" content="0; url={new}"><script>location.replace({json.dumps(new)}+location.hash)</script></head><body><p>This page has moved: <a href="{new}">{new}</a></p></body></html>
''')
