"""The championship belt's journey. Everything on it is drawn from trophies.belt(), so it keeps itself up to date whenever the site is built."""
from base import *
import trophies
from urllib.parse import quote
B=trophies.belt(); H=B[-1][0]; show=trophies.show; cap=lambda s:s[:1].upper()+s[1:]
# one row for every week, with a gap before each season. 2017's playoffs have results but no scores, so they are one row
ROW={}; band=[]; r=0
for y in [y for y in league.YEARS if y>2016]:
    a=r; r+=1.6; W=list(range(1,(league.finished(y) or league.SEASON[y]['regular_weeks'])+1))+([None] if y==2017 else [])
    for w in W: ROW[y,w]=r+.5; r+=1
    band.append((y,a,r-a))
SLOT=list(ROW); END=r+.4; start=lambda b:0.8 if b[1]==2016 else ROW[b[1],b[2]]
reign=[]   # who, from which row to which, the weeks he ended with it, and his wins with it
for i,b in enumerate(B):
    m,y,w,x=b; a=start(b); z=start(B[i+1]) if i+1<len(B) else END; S=[s for s in SLOT if a<=ROW[s]<z]
    D=[s for s in S if ROW[s]>a and s[1] and any(g['week']==s[1] and m in(g['a'],g['b']) for g in league.games(s[0])) and league.won(*s,m)]
    reign.append(dict(m=m,y=y,w=w,x=x,a=a,z=z,weeks=len(S),D=D))
T={m:dict(times=sum(q['m']==m for q in reign),weeks=sum(q['weeks'] for q in reign if q['m']==m),best=max(q['weeks'] for q in reign if q['m']==m),won=sum(len(q['D']) for q in reign if q['m']==m)) for m in dict.fromkeys(q['m'] for q in reign)}
C=sorted(T,key=lambda m:(-T[m]['weeks'],-T[m]['times'])); n=len(C); X=lambda m:C.index(m)+.5
wk=lambda k:f'{k} week{"" if k==1 else "s"}'; at=lambda q:trophies.when(q['y'],q['w']) if q['w'] else f'the {q["y"]} playoffs'
def result(q): return f', {league.score(q["y"],q["w"],q["m"]):.2f}–{league.score(q["y"],q["w"],q["x"]):.2f}' if q['w'] and q['x'] else ''
def seen(q): r=result(q); return f', <<{r[2:]}|{q["y"]},{q["w"]},{q["m"]}>>' if r else ''
def story(q):
    s=f'{cap(show(q["m"]))} took it from {show(q["x"])} in {at(q)}{result(q)}.' if q['x'] else f'{cap(show(q["m"]))} had it as the champion of {q["y"]}.' if q['y']==2016 else f'{cap(show(q["m"]))} got it as the champion.'
    s+=' He has it now' if q is reign[-1] else f' He kept it for {wk(q["weeks"])}' if q['weeks'] else ' He lost it at the first attempt'
    return s+(f', and won {len(q["D"])} game{"" if len(q["D"])==1 else "s"} with it.' if q['D'] else '.')
def strap(q,i):
    d=f'M{X(q["m"])} {q["a"]}V{q["z"]}'; return f'M{X(q["x"] or B[i-1][0])} {q["a"]}H{X(q["m"])}V{q["z"]}' if i else d
P=[strap(q,i) for i,q in enumerate(reign)]
svg=f'<svg viewBox="0 0 {n} {END:g}" preserveAspectRatio="none" aria-hidden="true"><g fill="none" stroke-linejoin="round" stroke-linecap="round"><path class="edge" d="{"".join(P)}"/>'+''.join(f'<path class="skin" stroke="{COL[ID[q["m"]]]}" d="{d}"/>' for q,d in zip(reign,P))+f'<path class="sew" d="{"".join(P)}"/></g></svg>'
px=lambda m:f'{100*X(m)/n:.3f}%'
studs=''.join(f'<i class="stud" style="left:{px(q["m"])};top:calc({ROW[s]:g}*var(--r))"></i>' for q in reign for s in q['D'])
face=lambda m:f'<img src="img/{ID[m]}.webp" width="480" height="600" alt="">'
go=lambda q:f' data-go="history-seasons.html#/game/{q["y"]}/{q["w"]}/{quote(q["m"])}"' if q['w'] and q['x'] else ''
nodes=''.join(f'<button type="button" class="tip stop"{go(q)} style="left:{px(q["m"])};top:calc({q["a"]:g}*var(--r));--c:{COL[ID[q["m"]]]}" data-tip="{html.escape(story(q))}" aria-label="{html.escape(story(q))}">{face(q["m"])}</button>' for q in reign)
bands=''.join(f'<div class="yr" style="top:calc({a:g}*var(--r));height:calc({h:g}*var(--r))"><b>{y}</b></div>' for y,a,h in band)
head=''.join(f'<span style="--c:{COL[ID[m]]}">{face(m)}<b>{nm(m)}</b></span>' for m in C)
q=reign[-1]; y,w=q['y'],q['w']; nxt=next((g for g in league.R('games',NOW) if g['status']!='final' and H in(g['a'],g['b']) and g['week']==(league.finished(NOW) or 0)+1),None)
foe=nxt and (nxt['b'] if nxt['a']==H else nxt['a'])
best=max(reign,key=lambda q:q['weeks']); same=[q for q in reign if q['weeks']==best['weeks']]
now=f'''<div class="holder"><div class="pic">{med(H,'win')}<img src="img/trophies/belt-{ID[H]}.webp" width="440" height="533" alt="The championship belt"></div><div><p class="gt big">{nm(H)} has it</p><p>{f"He took it from {nm(q['x'])} in {at(q)}{seen(q)}." if q["x"] else "He got it as the champion."}</p>{f'<p class="gt">Next: {nm(foe)}</p><p>In <a href="history-seasons.html#/game/{NOW}/{nxt["week"]}/{quote(H)}">week {nxt["week"]} of {NOW}</a>. If {nm(foe)} wins, it is his.</p>' if foe else ''}</div></div>'''
facts=f'''<div class="nums"><div><b>{len(B)-1}</b><span>times it has changed hands</span></div><div><b>{n}</b><span>men have had it</span></div><div><b>{best["weeks"]}</b><span>weeks is the longest anyone has kept it: {" and ".join(f"{nm(z['m'])}, from {f'<<{at(z)}|{z[chr(121)]},{z[chr(119)]},{z[chr(109)]}>>' if z['w'] else at(z)}" for z in same)}</span></div></div>'''
how=tip('It works as in boxing. Beat the man with the belt, in any game, and it is yours. Rob had it going into 2017 as the champion. That was the first season whose fixtures are all known.','How the belt works')
key=tip('Read it from the top down. Every row is a week. The strap changes lane when the belt changes hands, and each gold stud is a game its holder won. Tap a face for the result. Managers are in order of how many weeks they have had it.','How to read this')
body=f'''<style>.bill h1{{font-size:clamp(24px,7.4cqw,84px);margin-bottom:.45em}}.lanes x-pip,.pic figcaption{{display:none}}.gt{{font:400 clamp(28px,4cqw,40px)/1 var(--thin);margin:0 0 4px}}
.holder{{display:flex;align-items:center;justify-content:center;gap:clamp(18px,4cqw,46px);margin:0 auto 34px;max-width:820px}}.gt.big{{font-size:clamp(36px,6.4cqw,62px)}}.holder p{{margin:0 0 14px}}.holder .gt{{margin:0 0 4px}}.pic{{position:relative;margin-bottom:clamp(20px,5cqw,48px);flex:none;width:clamp(180px,30cqw,290px)}}.pic .med{{--s:clamp(170px,28cqw,270px);margin:0 auto}}.pic>img{{position:absolute;left:50%;top:54%;width:68%;height:auto;transform:translateX(-50%);filter:drop-shadow(2px 4px 2px #0006)}}
.nums{{display:grid;grid-template-columns:1fr 1fr 1.6fr;gap:14px;text-align:center;border:solid var(--ink);border-width:4px 0;padding:16px 0}}.nums b{{display:block;font:400 clamp(40px,7cqw,72px)/1 var(--fat)}}.nums span{{display:block;font-size:18px;line-height:1.3;text-wrap:balance}}
.trek{{--r:17px;--g:64px;margin:0}}.lanes{{position:sticky;top:var(--top,0px);z-index:5;display:grid;grid-template-columns:repeat({n},minmax(0,1fr));margin-left:var(--g);background:var(--paper);border-bottom:4px solid var(--ink)}}.lanes span{{display:grid;justify-items:center;align-content:end;padding-top:6px}}.lanes img{{width:min(94%,44px);height:auto}}.lanes b{{font:400 17px/1 var(--thin);background:var(--c);width:100%;text-align:center;padding:5px 0 3px;overflow:hidden;white-space:nowrap}}
.map{{position:relative;height:calc({END:g}*var(--r));margin-bottom:136px}}.yr{{position:absolute;left:0;right:0;border-top:2px solid var(--ink)}}.yr:nth-child(odd){{background:#fff5}}.yr b{{position:sticky;top:calc(96px + var(--top,0px));font:400 26px/1 var(--thin);display:inline-block;padding:7px 0 0 8px}}
.lane{{position:absolute;left:var(--g);right:0;top:0;bottom:0;background:repeating-linear-gradient(90deg,#0000 0 calc(50%/{n} - 1px),#0002 calc(50%/{n} - 1px) calc(50%/{n} + 1px),#0000 calc(50%/{n} + 1px) calc(100%/{n}))}}.lane svg{{position:absolute;inset:0;width:100%;height:100%;overflow:visible}}.lane path{{vector-effect:non-scaling-stroke}}.edge{{stroke:#1b1a22;stroke-width:16}}.skin{{stroke-width:10}}.sew{{stroke:#fffb;stroke-width:1.5;stroke-dasharray:4 4}}
.stud{{position:absolute;width:9px;height:9px;margin:-6.5px 0 0 -6.5px;border:2px solid #1b1a22;border-radius:50%;background:#ffcb2e}}.stop.tip{{position:absolute;width:30px;height:30px;min-width:0;margin:-15px 0 0 -15px;padding:0;border:2.5px solid #1b1a22;border-radius:50%;background:var(--c);overflow:hidden;cursor:pointer}}.stop img{{position:absolute;left:8%;top:6%;width:84%;height:auto;max-width:none}}.stop:hover,.stop:focus-visible{{z-index:4;transform:scale(1.5)}}
.buckle{{position:absolute;top:calc(100% - 14px);width:104px;height:auto;transform:translateX(-50%);filter:drop-shadow(2px 4px 2px #0005)}}
@container(max-width:640px){{.holder{{gap:14px}}.pic{{width:42%}}.pic .med{{--s:100%}}.nums{{grid-template-columns:1fr 1fr}}.nums div:last-child{{grid-column:1/-1}}.trek{{--g:34px;margin:0 -8px}}.lanes b{{writing-mode:vertical-rl;text-orientation:sideways;font-size:16px;padding:5px 0;width:100%;display:flex;align-items:center;height:64px;white-space:nowrap;hyphens:none;overflow-wrap:normal}}.lanes span{{justify-items:stretch}}.lanes img{{width:100%}}.yr b{{font-size:19px;padding-left:2px;top:calc(112px + var(--top,0px))}}.edge{{stroke-width:12}}.skin{{stroke-width:7}}.sew{{stroke-width:1}}.stop.tip{{width:23px;height:23px;margin:-11.5px 0 0 -11.5px;border-width:2px}}.stud{{width:6px;height:6px;margin:-5px 0 0 -5px}}.buckle{{width:84px}}}}</style>
<h1>Championship belt {how}</h1>
{now}{facts}
<section><h2>Its journey {key}</h2><div class="trek"><div class="lanes">{head}</div><div class="map">{bands}<div class="lane">{svg}{studs}{nodes}<img class="buckle" style="left:{'clamp(44px,'+px(H)+',calc(100% - 44px))'}" src="img/trophies/belt-{ID[H]}.webp" width="440" height="533" alt=""></div></div></div></section>
{sec('Who has had it',table(['','Times','Weeks','Longest','Games won with it'],[[nm(m),T[m]['times'],T[m]['weeks'],T[m]['best'],T[m]['won']] for m in C],num=(1,2,3,4)))}'''
page('belt.html','Championship belt',f'Where the championship belt of the redraft league has been since 2017. {show(H)} has it now.',body)
