"""PROTOTYPE, throwaway. Question: what should “This week” look like in the regular season, beside the tale of the tape in the playoffs?
Uses week 14 of 2026 as if it were the Wednesday before it. Run: python3 prototype/regular/build.py <the main checkout>, then open prototype/regular/out/index.html"""
import sys,os,re,shutil,pathlib
M=pathlib.Path(sys.argv[1]); H=pathlib.Path(__file__).parent; O=H/'out'; sys.path[:0]=[str(M/'tools'),str(M/'tools/db')]; os.chdir(M/'tools')
import league as l,commentary as c
ID=dict(Phil='phil',Nelms='nelms',Ben='ben',Tommy='tommy',Rosen='rosen',Fiely='fiely',Aaron='aaron',Miguel='miguel',George='george'); ID["O'Keefe"]='okeefe'
Y,W=2026,14; nm=lambda m:m.replace("'",'’'); im=lambda m,k:f'<img src="img/box/{ID[m]}-{k}.webp" width="480" height="600" alt="">'
B=[('Phil','Aaron','The ghost of 2019','Phil won his second title by beating Aaron in the 2019 final. Nobody has ever won three. Aaron has never won one, and he is already out of this year’s playoffs, but he beat Phil twice in 2023 and twice in 2025.','If Phil wins this and beats O’Keefe next week, he is in. If he loses, he has to beat O’Keefe and hope.'),
 ('Ben',"O'Keefe",'Ben’s unfinished business','O’Keefe beat Ben in week 5, the first of four defeats in a row. Ben has won every game since that run ended. O’Keefe lost last year’s final and has to win both his last games to be sure of another go.','If Ben wins, he is in the playoffs for the first time since 2022. If he loses, he could still miss out.'),
 ('Miguel','Nelms','The race for first','Both are through. If Miguel wins, he finishes first. That is no guarantee of a third title: only two of the last eight to finish first went on to win it.'),
 ('Tommy','Rosen','Tommy’s last chance','Tommy has to win both his games and hope. Rosen finished first in 2023, lost the semi-final to Tommy, and can knock him out here.'),
 ('Fiely','George','The champion is out','George is the first champion to miss the playoffs since O’Keefe in 2024. Fiely is out too, and still waiting for his first final.')]
T=l.table_after(Y,W-1); R={m:f'{a}–{b}' for m,a,b in T}; P={m:i+1 for i,(m,_,_) in enumerate(T)}
# every way the games left can go: the best and worst final place for a win and a loss, and how much each game changes the playoff race
from itertools import product,combinations
LAST=l.SEASON[Y]['regular_weeks']; w0={m:a for m,a,_ in T}; pf={m:l.points_after(Y,W-1,m) for m in w0}; left=[(g['week'],g['a'],g['b']) for g in l.R('games',Y) if W<=g['week']<=LAST]
pts={(g['week'],g[k]):g[k+'_points'] for g in l.games(Y,'regular') if g['week']<W for k in 'ab'}; n=LAST-W+1
SWING=max(abs(sum(pts[w+i,a]-pts[w+i,b] for i in range(n))) for w in range(1,W-n+1) for a,b in combinations(w0,2))
out={(m,k):[99,0] for m in w0 for k in(0,1)}; odds={(m,k):[0,0] for m in w0 for k in(0,1)}; path={}
for r in product((0,1),repeat=len(left)):
    w=dict(w0); me={}
    for (k,a,b),x in zip(left,r): w[a if x else b]+=1; me[k,a]=x; me[k,b]=1-x
    for m in w0:
        lo=1+sum(w[o]>w[m] or(w[o]==w[m] and pf[o]-pf[m]>SWING) for o in w0 if o!=m); hi=1+sum(w[o]>w[m] or(w[o]==w[m] and pf[m]-pf[o]<=SWING) for o in w0 if o!=m)
        q=out[m,me[W,m]]; q[0]=min(q[0],lo); q[1]=max(q[1],hi); q=odds[m,me[W,m]]; q[0]+=1+sum(w[o]>w[m] or(w[o]==w[m] and pf[o]>pf[m]) for o in w0 if o!=m)<5; q[1]+=1
        q=path.setdefault((m,me[W,m],me[W+1,m]),[99,0]); q[0]=min(q[0],lo); q[1]=max(q[1],hi)
impact={(a,b):sum(odds[m,1][0]/odds[m,1][1]-odds[m,0][0]/odds[m,0][1] for m in(a,b)) for k,a,b in left if k==W}; order=sorted(impact.items(),key=lambda x:-x[1]); print('impact',order,'swing',round(SWING,1)); print(out)
S=lambda a,b:[m for m in l.series(a,b) if (m[0],m[1])<(Y,W)]
IN=lambda q:q[1]<=4; OUT=lambda q:q[0]>4; YN=lambda m:[l.won(Y,w,m) for w in range(1,W)]
# the claims above, checked
assert {frozenset(x[0]) for x in order[:2]}=={frozenset(x[:2]) for x in B[:2]}
assert (2019,16,'Phil','final') in S('Phil','Aaron') and [y for y in l.titles('Phil')]==[2017,2019] and max(len([y for y in l.titles(m) if y<Y]) for m in w0)==2 and not l.titles('Aaron') and OUT(out['Aaron',1]) and [m[2] for m in S('Phil','Aaron') if m[0] in(2023,2025)]==['Aaron']*4
assert IN(path['Phil',1,1]) and OUT(path['Phil',0,0]) and not IN(path['Phil',0,1]) and not OUT(path['Phil',0,1]) and not IN(path['Phil',1,0]) and l.against(Y,15,'Phil')=="O'Keefe"
assert l.against(Y,5,'Ben')=="O'Keefe" and YN('Ben')[4:]==[False]*4+[True]*5 and YN('Ben')[3] and 2025 in l.lost_finals("O'Keefe") and IN(path["O'Keefe",1,1]) and not IN(path["O'Keefe",0,1])
assert IN(out['Ben',1]) and not IN(out['Ben',0]) and max(y for y in range(2018,Y) for g in l.games(y,'semi') if 'Ben' in(g['a'],g['b']))==2022
assert IN(out['Miguel',0]) and IN(out['Nelms',0]) and out['Miguel',1]==[1,1] and sum(l.rank(y,l.champion(y))==1 for y in range(2018,2026))==2
assert OUT(path['Tommy',1,0]) and OUT(out['Tommy',0]) and not OUT(path['Tommy',1,1]) and l.rank(2023,'Rosen')==1 and (2023,16,'Tommy','semi') in S('Tommy','Rosen')
assert l.champion(2025)=='George' and OUT(out['George',1]) and OUT(out['Fiely',1]) and [y+1 for y in range(2017,2025) if l.rank(y+1,l.champion(y))>4][-1]==2024 and l.champion(2023)=="O'Keefe" and not l.titles('Fiely') and not l.lost_finals('Fiely')
nth=lambda n:f"{n}{ {1:'st',2:'nd',3:'rd'}.get(n,'th')}"
def way(m,k):
    a,b=out[m,k]; t=nth(a) if a==b else f'{nth(a)} to {nth(b)}'
    return f'<div class="way"><span>{"Win" if k else "Lose"}</span><ol aria-label="{t}">{"".join(f"""<li{' class="on"' if a<=i<=b else ""}>{i}</li>""" for i in range(1,11))}</ol></div>'
def stake(a,b): return '<div class="stakes">'+''.join(f'<div class="{k}"><h4>{nm(m)}, {nth(P[m])} now</h4>{way(m,1)}{way(m,0)}</div>' for m,k in((a,'cr'),(b,'cb')))+'</div>'
def tape(a,b): return ''.join(f'<tr class="w{w}"><td>{x}</td><th scope="row">{t}</th><td>{y}</td></tr>' for t,x,y,w in c.tape(Y,W,a,b,False) if t!='Place')
def main(a,b,n,t,u): return f'''<section class="big"><div class="corner"><div class="cr">{im(a,"red")}<i>{nth(P[a])}</i><h2>{nm(a)}</h2></div><div class="cb">{im(b,"blue")}<i>{nth(P[b])}</i><h2>{nm(b)}</h2></div><table><caption>{n}</caption><tbody>{tape(a,b)}</tbody></table></div><div class="say"><p>{t}</p><p><b>{u}</b></p></div>{stake(a,b)}</section>'''
def card(a,b,n,t):
    q=S(a,b); return f'''<article><div class="vs"><div class="cr">{im(a,"red")}<i>{nth(P[a])}</i><b>{nm(a)}</b></div><div class="cb">{im(b,"blue")}<i>{nth(P[b])}</i><b>{nm(b)}</b></div></div><p class="strip"><span>{R[a]}</span><span>{sum(m[2]==a for m in q)}<i>Head to head</i>{sum(m[2]==b for m in q)}</span><span>{R[b]}</span></p><h3>{n}</h3><p>{t}</p>{stake(a,b)}</article>'''
cut=''.join(f'<li{" class=in" if i<4 else ""}><i>{i+1}</i><img src="img/{ID[m]}.webp" width="480" height="600" alt=""><div style="--w:{a/(W+1)*100:.1f}%"><b>{nm(m)}</b><span>{a}–{b}</span></div></li>' for i,(m,a,b) in enumerate(T))
from base import tip as _tip
tip=_tip(f'Every way the last {len(left)} games can go. Teams level on wins are split by points scored. That is left open when the gap is {SWING:.0f} points or less, the biggest swing between two teams over two weeks this season.','How this is worked out')
body=f'''<main class="bill tape fight"><div class="in"><header><h1>Fight night</h1><p>Week {W}, {c.weekend(Y,W)}. Two weeks left to make the playoffs.</p></header>
<section class="belt"><h2>The fight for fourth</h2><p>Phil and O’Keefe are level on wins, but only Phil is in the top four, and they play each other next week. First Phil has to beat the team at the bottom, who has won most of their games. O’Keefe has to beat one who has won five in a row.</p></section>
<p class="key"><b class="k on">3</b><b class="k on">4</b><b class="k">5</b> <span>Under each fight: the best and worst place he can finish the regular season in, if he wins and if he loses. The top four make the playoffs. {tip}</span></p>
{main(*B[0])}{main(*B[1])}<h2 class="also2">Also on the card</h2><section class="bouts">{''.join(card(*x) for x in B[2:])}</section>
<section class="rest"><h2>The cut</h2><ol class="cut">{cut}</ol></section></div></main>'''
CSS='''
/* PROTOTYPE: the regular season */
.fight .corner>div{min-height:clamp(440px,50cqw,560px)}.fight table{height:calc(100% - 54px);width:clamp(290px,36cqw,370px)}.fight .corner img{width:min(68%,330px)}.fight .big+.big{border-top:14px solid var(--ink)}.tape .corner h2{font-size:clamp(50px,11cqw,118px)}
.corner i,.vs i{position:absolute;z-index:3;top:0;font:400 46px/1 var(--thin);text-transform:uppercase;background:var(--ink);color:var(--y);padding:9px 14px 4px}.cr i{left:0}.cb i{right:0}.vs i{font-size:32px;padding:7px 10px 3px}
.say{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:8px 30px;padding:16px 22px;border-top:4px solid var(--ink)}.say p{font-size:18px;line-height:1.42}
.stakes{display:grid;grid-template-columns:1fr 1fr;gap:4px;background:var(--ink);border-top:4px solid var(--ink)}.stakes>div{background:#fff;padding:11px 22px 14px}.tape .stakes h4{font:400 27px/1 var(--thin);text-transform:uppercase;color:var(--k);margin:0 0 7px}
.way{display:grid;grid-template-columns:46px minmax(0,1fr);align-items:center}.way+.way{margin-top:5px}.way span{font:400 23px/1 var(--thin);text-transform:uppercase;padding-top:3px}.tape .way ol{display:grid;grid-template-columns:repeat(10,1fr);gap:2px;list-style:none;padding:0}.way li,.k{font:400 23px/1 var(--thin);text-align:center;padding:7px 0 3px;color:#6d6d6d;background:#e9e9e9;margin:0}.way .on{background:var(--k);color:#fff}.way li:nth-child(4){margin-right:3px;box-shadow:5px 0 0 -1px var(--ink)}
.tape .key{display:flex;gap:3px;align-items:center;padding:10px 22px;font-size:17px;line-height:1.4;border-bottom:4px solid var(--ink)}.key .k{flex:0 0 28px}.key .on{background:var(--ink);color:#fff}.key .k:nth-child(2){margin-right:3px;box-shadow:5px 0 0 -1px var(--ink)}.key span:not([class]){margin-left:12px}
.tape .also2{background:var(--ink);color:var(--y);font-size:38px;line-height:1;padding:14px 22px 6px}
.fight .bouts{border-width:4px 0;grid-template-columns:repeat(3,1fr)}.fight .bouts article{display:flex;flex-direction:column;padding:0}.bouts .stakes{margin-top:auto;grid-template-columns:1fr}.bouts article>p:nth-last-child(2){margin-bottom:14px}.bouts .stakes>div{padding:10px 14px 12px}.fight .bouts .stakes h4{font-size:23px;padding:0}.bouts .way li{font-size:20px}.bouts .strip{font-size:25px}.fight .vs>div{height:215px}.fight .vs img{width:172px;top:22px}.fight .vs b{font-size:38px}
.tape .strip{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:10px;padding:8px 14px 5px;background:repeating-linear-gradient(90deg,#141414 0 2px,#0000 2px 12px) 0 0/100% 7px no-repeat,var(--y);font:400 30px/1.1 var(--thin);font-variant-numeric:lining-nums}.strip span:last-child{text-align:right}.strip i{font-style:normal;font-size:19px;margin:0 9px;text-transform:uppercase;vertical-align:3px}
.fight .bouts h3{font-size:32px}.fight .bouts article>p:nth-last-child(2){font-size:18px;line-height:1.42}
.cut{list-style:none;padding:0;display:grid;gap:5px}.cut li{display:grid;grid-template-columns:26px 46px minmax(0,1fr);gap:8px;align-items:end;height:50px;overflow:hidden}.cut i{font:400 30px/50px var(--thin)}.cut img{width:46px;align-self:start}.cut div{position:relative;height:44px;align-self:center;display:flex;align-items:center;gap:12px;padding-left:12px;font:400 27px/1 var(--thin);text-transform:uppercase;color:#fff;background:linear-gradient(#141414,#141414) 0 0/var(--w) 100% no-repeat,repeating-linear-gradient(90deg,#14141466 0 2px,#0000 2px calc(100%/15)) 0 0/100% 100%}.cut .in div{background:linear-gradient(var(--cr),var(--cr)) 0 0/var(--w) 100% no-repeat,repeating-linear-gradient(90deg,#14141466 0 2px,#0000 2px calc(100%/15)) 0 0/100% 100%}.cut b,.cut span{font-weight:400;position:relative;top:2px}.tape .cut span{margin-left:auto;padding-right:8px;color:var(--ink);background:var(--y);padding-left:8px}.cut li:nth-child(4){height:62px;padding-bottom:12px;border-bottom:5px dashed var(--ink);margin-bottom:6px}
@container(max-width:900px){.fight .bouts{grid-template-columns:minmax(0,1fr)}.bouts .stakes{grid-template-columns:1fr 1fr}.fight .vs>div{height:230px}}
@container(max-width:760px){.fight .corner>div{height:clamp(290px,82cqw,560px);min-height:0}.fight .corner img{width:min(96%,330px)}.fight table{width:100%;height:auto}.say{grid-template-columns:minmax(0,1fr);padding:14px}}
@container(max-width:640px){.stakes,.bouts .stakes{grid-template-columns:minmax(0,1fr)}.stakes>div{padding:10px 14px 13px}.corner i{font-size:34px;padding:7px 10px 3px}.tape .key{padding:10px 14px}.key .k{display:none}.key span:not([class]){margin:0}.tape .also2{padding:12px 14px 5px}}
@container(max-width:560px){.fight .vs>div{height:210px}.fight .vs img{width:172px}.cut div{font-size:23px;gap:8px;padding-left:8px}}
'''
s=(M/'this-week.html').read_text(); i=s.index('<main'); j=s.index('</main>')+7; s=s[:i]+body+s[j:]
s=re.sub(r'<title>.*?</title>','<title>Fight night mock</title>\n<meta name="claude:search" content="A mock design for a fantasy football league’s regular-season weekly preview, drawn as a boxing fight card: two main events chosen by what they mean for the playoffs, three smaller fights, and the best and worst finish for every manager.">',s,flags=re.S); s=re.sub(r'<meta property="og:[^>]+>\n|<link rel="preload"[^>]+>\n','',s); s=re.sub(r'bill\.css\?v=\w+','bill.css',s)
s=re.sub(r'href="(?!img/|bill\.css|http|#|mailto)([^"]*)"',lambda m:f'href="https://loec.miguelcortes.co.uk/{m[1].removeprefix("./")}"',s)
shutil.rmtree(O,ignore_errors=True); (O/'fonts').mkdir(parents=True); (O/'img/box').mkdir(parents=True)
for f in('elite','gothic','gravitas','vollkorn'): shutil.copy(M/f'fonts/{f}.woff2',O/'fonts')
for f in set(re.findall(r'img/([\w/-]+\.webp)',s)): shutil.copy(M/'img'/f,O/'img'/f)
(O/'bill.css').write_text((M/'bill.css').read_text()+CSS); (O/'index.html').write_text(s); print('built',O,len(os.listdir(O/'img/box')))
