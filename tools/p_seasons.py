import os,re
from base import *
import summary,prose,trophies
NOTE={2015:'ESPN only counted whole points in 2015. The fixtures and the weekly scores are lost.',2016:'The points and fixtures are lost.',2017:'The points against come from fixtures worked out from the results.'}
from urllib.parse import quote
NEWEST=league.YEARS[::-1]   # the whole page runs from the latest season back to the first
def disp(o): return 'The Ghost' if o=='Ghost' else 'The Spreadsheet' if o=='Spreadsheet' else nm(o)
PWK=league.semi_week
UNF=f' {NOW} is not finished.' if LIVE else ''
def face(o,mood='',c='face'):
    i=ID[o]; m=f'{i}_{mood}' if mood and os.path.exists(os.path.join(OUT,f'img/{i}_{mood}.webp')) else i
    return f'<span class="{c}" style="--c:{COL[i]}"><img src="img/{m}.webp" width="480" height="600" loading="lazy" alt=""></span>'
def tro(k,m): return f'<img class="t" src="img/trophies/{k}-{ID[m]}.webp" width="440" height="533" loading="lazy" alt="">'
def prize(x,c,inner,y=None):
    """A trophy you can tap for its story."""
    k,m,n,s=x; t=html.escape(f'{n}. {s}'); g=y and trophies.game_of(k,y,m); go=f' data-go="data.html#/game/{y}/{g}/{quote(m)}"' if g else ''; return f'<button type="button" class="tip pz {c} k-{k}"{go} data-tip="{t}" aria-label="{html.escape(nm(m))}: {t}">{inner}</button>'
def by_season():
    R=[]; who=lambda o:nm(o).replace(' ','&nbsp;')
    for y in NEWEST:
        S=D['stand'][str(y)]; L=[(p,o,w) for Y,w,a,s,b,t in D['games'] if Y==y and (PWK(y) is None or w<PWK(y)) for o,p in ((a,s),(b,t))]
        def rec(f): k=f(r[1] for r in S); T=[r for r in S if r[1]==k]; return f'<b>{T[0][1]}–{T[0][2]}</b><small>'+', '.join(who(r[0]) for r in T)+'</small>'
        sc=lambda x:(x[0],f'{x[0]:.2f}'.rstrip('0').rstrip('.') if y==2017 else f'{x[0]:.2f}',f'<small><<{who(x[1])}, week&nbsp;{x[2]}|{y},{x[2]},{x[1]}>></small>')
        R.append((y,CHN.get(y),TOILET.get(y),rec(max),rec(min),*( [sc(max(L)),sc(min(L)),(lambda v:(v,f'{v:.1f}',''))(sum(x[0] for x in L)/len(L))] if L else [None]*3 if not all(r[4] for r in S) else [None,None,(lambda v:(v,f'{v:.1f}',''))(sum(r[4] for r in S)/sum(r[1]+r[2]+r[3] for r in S))])))
    X=[[f(r[i][0] for r in R if r[i]) for f in (max,min)] for i in (5,6,7)]
    def num(c,x): return '<td><span>–</span></td>' if c is None else f'<td class="{"hi" if c[0]==x[0] else "lo" if c[0]==x[1] else ""}"><span>{c[1]}</span>{c[2]}</td>'
    champ=lambda y,o:f'<td><div class="cm">{face(o,"win","fc")}<b>{who(o)}</b>{tip("Not confirmed yet.","Champion") if league.unsure(y) else ""}</div></td>' if o else '<td><i>–</i></td>'
    H=[('Champion',UNF.strip()),('Toilet bowl','The winner of the consolation bracket, who gets the first pick of the next draft. None is known before 2018.'),('Best record','Regular season.'),('Worst record','Regular season.'),('High score','Highest score by one team in one week. The scores from 2015 and 2016 are lost.'),('Low score','Lowest score by one team in one week. The scores from 2015 and 2016 are lost.'),('Average PPG','Average points per game across the whole league, regular season only.')]
    return ('<p class="key"><b class="hi">Highest</b> <b class="lo">Lowest</b></p><div class="scroll" tabindex="0" role="region" aria-label="Season by season"><table class="ys"><thead><tr><th>Season</th>'+''.join(f'<th>{h}{tip(t,h) if t else ""}</th>' for h,t in H)+'</tr></thead>'
     +''.join(f'<tbody class="{c}"><tr class="era"><th colspan="8" scope="rowgroup"><span>{h}</span></th></tr>'+''.join(f'<tr><th scope="row"><a href="#y{r[0]}">{r[0]}</a></th>{champ(r[0],r[1])}<td><i>{who(r[2]) if r[2] else "–"}</i></td><td>{r[3]}</td><td>{r[4]}</td>'+''.join(num(c,x) for c,x in zip(r[5:],X))+'</tr>' for r in R if (r[0]<2018)==(c=='es'))+'</tbody>' for c,h in (('sl','Sleeper'),('es','ESPN')))+'</table></div>')
def stage(y):
    """The prize-giving: the champion on the top step, then the shield and the toilet bowl, and everyone else who won something underneath."""
    def step(k,name,mood,c):
        x=trophies.won(k,y)
        if x: return f'<div class="step {c}"><div class="pp">{face(x[1],mood,"fc")}{tro(k,x[1])}</div>{prize((k,x[1],x[2],x[3]) if x[3] else (k,x[1],x[2],f"{nm(x[1])} won it."),"bx",f"<b>{nm(x[1])}</b><small>{name}</small>",y)}</div>'
        return '<div class="step c1 tb"><i>?</i><div class="bx"><b>Not yet</b><small>Champion</small></div></div>' if k=='cup' else ''
    row=''.join(prize(x,'mm',f'<span class="duo">{face(x[1],"","fc")}{tro(x[0],x[1])}</span><b>{nm(x[1])}</b><small>{x[2]}</small>',y) for x in trophies.others(y))
    return f'<!--pips {y}--><div class="stg">{step("shield","League shield","","c2")}{step("cup","Champion","win","c1")}{step("toilet","Toilet bowl","sad","c3")}</div>'+(f'<div class="rec">{row}</div>' if row else '')
def st(y):
    S=D['stand'][str(y)]
    return f'<details><summary>Final table, {y}</summary>'+table(['','','Won','Lost','For','Against'],[[i+1,disp(r[0]),r[1],r[2],*((f'{v:,.0f}' if y==2015 else f'{v:,.1f}') if v else '–' for v in r[4:6])] for i,r in enumerate(S)],num=(2,3,4,5),win=lambda r,y=y:CHN.get(y) and r[1]==disp(CHN[y]))+(f'<p style="margin-top:10px">The champion is in bold. {tip(NOTE[y],"About this table")}</p>' if y in NOTE else '<p style="margin-top:10px">The champion is in bold.</p>' if y in CHN else f'<p style="margin-top:10px">After week {league.finished(y)}.</p>')+'</details>'
def bracket(y):
    """A tournament bracket with everybody's picture. The top four play first v fourth and second v third, then the final and a game for third."""
    S=[r[0] for r in D['stand'][str(y)][:4]]
    PO,_=trophies.in_playoffs(y); after={'silver':'semi','cup':'final','third':'third'}
    def hang(k,o):
        """What he had won by then, in a row under his name: a medal or the cup, and the belt and Keeping George Out if he won them in the game that got him here."""
        L=[('cup',o,*trophies.won('cup',y)[2:])] if k=='cup' else [] if k=='third' else [(k,o,*({'bronze':('Bronze medal','For making the playoffs.'),'silver':('Silver medal','For reaching the final.')}[k]))]
        L+=[x for x in PO.get(after.get(k),[]) if x[1]==o]
        if k=='cup' and len(L)>2: L.insert(len(L)//2,L.pop(0))   # the cup goes in the middle of three
        return f'<span class="aw">{"".join(prize(x,"",tro(x[0],o),y) for x in L)}</span>' if L else ''
    def to(o,week):
        """Links over his face and his name plate to the game he played that week, on the Data page. None if the game is not on record, as in the first three playoffs."""
        g=o and next((g for g in league.R('games',y) if g['week']==week and o in(g['a'],g['b'])),None)
        if not g: return '',''
        x=f'href="data.html#/game/{y}/{week}/{quote(o)}"'; v=g['b'] if g['a']==o else g['a']
        return f'<a class="to" {x} tabindex="-1" aria-hidden="true"></a>',f'<a class="to" {x} aria-label="{html.escape(nm(o))} v {html.escape(nm(v))}, week {week} of {y}: the game in the data"></a>'
    def one(o,g=None,c='',k='',at=0):
        if not o: return '<li class="tbd"><span class="face">?</span><span class="pl"><b>To be decided</b></span></li>'
        r='' if not g else 'won' if g[1]==o else 'lost'
        return f'<li class="{r}{c}">{face(o,"sad" if r=="lost" else "win" if c else "")}{to(o,at)[0]}<span class="pl"><b>{nm(o)}</b>{to(o,at)[1]}'+(f'<span>{g[0][o]:.2f}</span>' if g else '')+(hang(k,o) if k else '')+'</span></li>'
    def col(h,L,c=''): return f'<div class="col{c}"><p>{h}</p><div class="run">'+''.join('<ul>'+''.join(x)+'</ul>' for x in L)+'</div></div>'
    def game(a,b,w):
        g=[x for x in D['games'] if x[0]==y and x[1]==w and {x[2],x[4]}=={a,b}] if a and b else []
        if not g: return None
        x=g[0]; p={x[2]:x[3],x[4]:x[5]}; assert p[a]!=p[b]
        return p,(a if p[a]>p[b] else b),(b if p[a]>p[b] else a)
    if y<2018:   # the results are known but not the scores
        B=league.playoff(y); semis=[x for x in B if not x[3]]; H=league.placing(y,3)
        def v(o,w,h):
            k='' if not w else 'won' if o==w else 'lost'
            return f'<li class="{k}">{face(o,"sad" if k=="lost" else "")}<span class="pl"><b>{nm(o)}</b>{hang(h,o) if h else ""}</span></li>'
        t='ESPN deleted the playoffs of this season, so the scores are lost. The semi-finals follow from the table, because first always plays fourth and second always plays third.'
        if y==2015: t+=' Who won them, and the final, comes from ESPN’s final standings, which a member had a screenshot of.'
        if league.doubt(y): t+=f' {nm(CHN[y])} is confirmed as the champion. That Phil beat Aaron comes from old messages and is not confirmed.'
        return f'<!--pips {y-1}--><div class="br" role="group" aria-label="Playoff bracket, {y}">'+col('Semi-finals '+tip(t,'Where this comes from'),[[v(a,w,'bronze'),v(b,w,'bronze')] for a,b,w,p in semis])+col('Final',[[v(a,w,'silver'),v(b,w,'silver')] for a,b,w,p in B if p==1])+f'<!--pips {y}-->'+col('Champion',[[one(CHN[y],None,' ch','cup')]],' end')+f'</div><!--pips {y-1}-->'+(f'<div class="br3"><p>Third place</p><ul>{v(H[0],H[0],"")}{v(H[1],H[0],"")}</ul></div>' if H else '')
    w=PWK(y)
    if not any(g['stage']=='semi' for g in league.games(y,done=False)): return ''   # the playoffs are not set yet
    g1=game(S[0],S[3],w); g2=game(S[1],S[2],w)
    f1,f2=(g[1] if g else None for g in (g1,g2)); t1,t2=(g[2] if g else None for g in (g1,g2)); F=game(f1,f2,w+1); H=game(t1,t2,w+1)
    assert (F and F[1])==CHN.get(y),(y,F)
    third=f'<div class="br3"><p>Third place</p><ul>{one(t1,H,k="third",at=w+1)}{one(t2,H,k="third",at=w+1)}</ul></div>' if H else ''
    return f'<!--pips {y-1}--><div class="br" role="group" aria-label="Playoff bracket, {y}">'+col(f'Semi-finals<small>Week {w}</small>',[[one(o,g,k='bronze',at=w) for o in L] for L,g in (((S[0],S[3]),g1),((S[1],S[2]),g2))])+col(f'Final<small>Week {w+1}</small>',[[one(o,F,k='silver',at=w+1) for o in (f1,f2)]])+f'<!--pips {y}-->'+col('Champion',[[one(CHN.get(y),None,' ch','cup',w+1)]],' end')+f'</div><!--pips {y-1}-->'+third
def yr(y):
    t,P_,e=summary.T.get(y) or (summary.say("{'So far' if is_live(%d) else show(champion(%d))+' wins it'}"%(y,y)),[],[]); w=str(y); para=lambda L:' '.join(x.html(w) for x in L); dash=lambda x:re.sub(r"(?<=[0-9])–(?=[0-9])","\u2060–\u2060",x)
    return f'<article class="yr" id="y{y}"><p class="d">{y}</p><h3>{t.render(w)}</h3>{stage(y)}{bracket(y)}<!--pips--><div class="txt">{prose.once(dash(P(*map(para,P_)))+(f'<p class="end">{dash(para(e))}</p>' if e else ''))}</div>{st(y)}<p class="more"><a href="data.html#/season/{y}">All the data from {y}</a></p></article>'
SWAP=scene('swap','Phil on one plinth marked 8th to 1st, celebrating. Miguel on another marked 1st to 8th, not celebrating.','December 2018 to December 2019.')
PICK='<nav class="pick" aria-label="Seasons"><ul>'+''.join(f'<li><a href="#y{y}">{y}</a></li>' for y in NEWEST)+'</ul></nav>'
JS="""<script>{if(location.hash==='#standings')location.replace('history.html#standings');
// the row of years: light up the season on the screen
const Y=[...document.querySelectorAll('.yr')],A=[...document.querySelectorAll('.pick a')],P=document.querySelector('.pick'),U=P.firstChild;let was;
const go=()=>{const b=P.getBoundingClientRect().bottom+90,e=Y.findLast(e=>e.getBoundingClientRect().top<b),y=e&&e.id;if(y===was)return;was=y;for(const a of A){const on=a.hash==='#'+y;if(on){a.setAttribute('aria-current','true');U.scrollLeft=a.parentNode.offsetLeft-U.clientWidth/2+a.offsetWidth/2}else a.removeAttribute('aria-current')}};
addEventListener('scroll',go,{passive:true});go()}</script>"""
CSS=open(os.path.join(HERE,'seasons.css')).read()
body=f"""<style>{CSS}</style><h1 style="font-size:clamp(28px,9.2cqw,106px)">Summaries</h1>
{sec('Season by season',by_season(),id='by-season')}
<section>{PICK}{''.join(yr(y)+(SWAP if y==2019 else '') for y in NEWEST)}</section>"""
prose.finish()
page('seasons.html','Summaries',f'Every season of the redraft league from {league.YEARS[0]} to {NOW}, with playoff brackets, trophies and final tables.',body,JS)
