import os,re
from base import *
import summary,prose
NOTE={2015:'The points and fixtures are lost.',2016:'The points and fixtures are lost.',2017:'The points against come from fixtures worked out from the results.'}
def disp(o): return 'The Ghost' if o=='Ghost' else 'The Spreadsheet' if o=='Spreadsheet' else nm(o)
# Overall standings. Rates, because people joined in different years.
# No known toilet bowl before 2018.
WHO=CUR+['Rob','Taco','Abs']
PWK=league.semi_week
def tally(Y=None):
    """Everything in the standings table, for the seasons in Y."""
    Y=set(Y or league.YEARS)
    A={o:dict(se=[],w=0,g=0,top=0,wk=0,hi=0,lo=0,pf=0,rel=0,n=0,pw=0,pl=0,fin=0) for o in WHO}; wk={}
    top={int(y):[r[0] for r in S[:4]] for y,S in D['stand'].items()}
    for y,S in D['stand'].items():
        if int(y) not in Y: continue
        for i,r in enumerate(S):
            if r[0] in A: a=A[r[0]]; a['se'].append(int(y)); a['w']+=r[1]; a['g']+=r[1]+r[2]; a['top']+=i<4
    for y,w,a,s,b,t in D['games']:
        if y not in Y: continue
        if PWK(y) is None or w<PWK(y): wk.setdefault((y,w),{}).update({a:s,b:t})
        elif y in CHN and a in top[y] and b in top[y]:
            won,lost=(a,b) if s>t else (b,a)
            if w==PWK(y): A[won]['pw']+=1; A[lost]['pl']+=1; A[won]['fin']+=1
            elif CHN[y] in (a,b): A[won]['pw']+=1; A[lost]['pl']+=1; assert won==CHN[y]
    for y in Y&set(CHN):   # playoffs we know the results of but not the scores
        if any(g['stage']=='semi' for g in league.games(y)): continue
        B=league.playoff(y)
        if not B: A[CHN[y]]['pw']+=2; A[CHN[y]]['fin']+=1   # only the champion is known
        for a,b,won,place in B:
            A[won]['pw']+=1; A[b if won==a else a]['pl']+=1
            if not place: A[won]['fin']+=1
    for (y,w),L in wk.items():
        m=sum(L.values())/len(L)
        for o,p in L.items():
            if o in A: a=A[o]; a['pf']+=p; a['rel']+=p-m; a['n']+=1
    for L in list(wk.values())+[x for y,W in D['ranks'].items() if int(y) in Y for x in W]:
        for o,p in L.items():
            if o in A: a=A[o]; a['wk']+=1; a['hi']+=p==max(L.values()); a['lo']+=p==min(L.values())
    return A
UNF=f' {NOW} is not finished.' if LIVE else ''
def standing_rows(Y=None):
    A=tally(Y); rows=[]
    for o in WHO:
        a=A[o]
        if not a['se']: continue
        full=[y for y in a['se'] if y in CHN]; sl=[y for y in full if y in TOILET]; ti=sum(CHN[y]==o for y in full)
        I=lambda v:(v,str(v)) if sl else (None,'–')
        pc=lambda k,n:(a[k]/a[n],f'{100*a[k]/a[n]:.1f}%'); d=a['rel']/a['n']
        rows.append((o,[(len(a['se']),str(len(a['se']))),(ti,str(ti)),(lambda v:(v,str(v)))(a['fin']),(lambda v:(v,str(v)))(a['pw']),(a['top'],str(a['top'])),I(sum(TOILET[y]==o for y in sl)),pc('w','g'),(a['pf']/a['n'],f"{a['pf']/a['n']:.1f}"),(d,'0.0' if abs(d)<.05 else f'{d:+.1f}'.replace('-','−')),pc('hi','wk'),pc('lo','wk')]))
    rows.sort(key=lambda r:(-r[1][1][0],-r[1][6][0])); return rows
def standings():
    rows=standing_rows(); N=len(league.YEARS)
    H=[('Seasons',f'Every season played, including {NOW}.' if LIVE else 'Every season played.'),('Titles','Championships won.'+''.join(f' {nm(CHN[y])}’s from {y} is not confirmed.' for y in CHN if league.unsure(y))+UNF),('Finals','Finals reached. The losing finalist of 2015 is not known, and the finalists of 2016 are not confirmed.'),('Playoff wins','Semi-finals and finals won. The champion of 2015 gets two, because it takes two wins to win the title. Anyone else’s from that year are unknown, and those of 2016 are not confirmed.'),('Playoffs','Seasons he made the playoffs, by finishing in the top four of the table. It has been four teams every year, even in 2015 when the league had six.'),
     ('Toilet bowls','The consolation bracket, for the first pick of the next draft. You won it by losing until 2020, and by winning since the Sleeper set-up changed in 2021. The spreadsheet won in 2020. None is known before 2018.'),
     ('Win %','Regular-season games won.'),('Points per game','Regular-season average. The scores from before 2017 are lost. Line-ups grew in 2022, so newer managers have an advantage here.'),('PPG against average','Points per game above or below the league’s average score that same week. This is the fairest way to compare people from different years.'),('Best of the week','How often he had the highest score in the league that week.'),('Worst of the week','How often he had the lowest score in the league that week.')]
    X=[[f([v[i][0] for o,v in rows if o in CUR and v[i][0] is not None]) for i in range(len(H))] for f in (max,min)]
    def td(i,c,o):
        k='' if i==0 or c[0] is None or o not in CUR or X[0][i]==X[1][i] else ' hi' if c[0]==X[0][i] else ' lo' if c[0]==X[1][i] else ''
        return f'<td class="n{k}" data-v="{"" if c[0] is None else round(c[0],5)}"><span>{c[1]}</span></td>'
    return ('<style>.ov{min-width:880px}.ov th,.ov td{padding:8px 0 8px 8px;vertical-align:middle}.ov td{text-align:right}.ov thead th{vertical-align:bottom;font-size:20px;white-space:normal;text-align:right}.ov tbody th{font:700 18px/1.2 Vollkorn,Georgia,serif;border-bottom:1px solid var(--ink)}.ov tr>:first-child{position:sticky;left:0;z-index:1;background:var(--paper);padding:8px 10px 8px 0;text-align:left;white-space:nowrap}.ov .tip{display:block;margin:2px 0 0 auto}.ov small{font-size:14px;font-weight:500;margin-left:5px}.ov .srt{font:inherit;color:inherit;background:none;border:0;padding:6px 0;cursor:pointer;text-align:right;text-decoration:underline;text-underline-offset:4px}.ov [aria-sort=descending] .srt::after{content:" ▼";font-size:.6em}.ov [aria-sort=ascending] .srt::after{content:" ▲";font-size:.6em}.ov td span,.key b{display:inline-block;padding:3px 7px;border:2px solid transparent;font-weight:500}.ov .hi span,.key .hi{background:var(--ink);color:#fff;font-weight:800}.ov .lo span,.key .lo{background:#fff;border-color:var(--ink);font-weight:800}.key{margin:0 auto 12px;text-align:center}.key b{margin:0 3px;font-size:16px}.pick select{font:700 18px/1.2 Vollkorn,Georgia,serif;color:var(--ink);background:#fff;border:3px solid var(--ink);border-radius:0;padding:8px 10px;min-height:44px;margin:0 6px}.ov .no{display:inline-block;min-width:1.7em;font-weight:500;font-variant-numeric:tabular-nums lining-nums}.sw{display:inline-flex;align-items:center;gap:10px;min-height:44px;cursor:pointer}.sw input{position:absolute;opacity:0;width:1px;height:1px}.sw i{width:48px;height:26px;border:3px solid var(--ink);border-radius:14px;background:#fff;position:relative;flex:none}.sw i::after{content:"";position:absolute;width:14px;height:14px;border-radius:50%;background:var(--ink);top:3px;left:3px}.sw :checked+i{background:var(--ink)}.sw :checked+i::after{left:auto;right:3px;background:#fff}.sw :focus-visible+i{outline:4px solid #ffc928;outline-offset:3px}</style>'
     '<p class="key pick" id="lastbox" hidden><label>Seasons <select id="last"><option value="0">All</option>'+''.join(f'<option value="{n}">Last {n}</option>' if n>1 else f'<option value="1">{NOW} only</option>' for n in range(1,N))+'</select></label> <span id="span"></span></p>'
     '<p class="key"><b class="hi">Highest</b> <b class="lo">Lowest</b></p><p class="key" id="pastbox" hidden><label class="sw"><input type="checkbox" role="switch" id="past"><i></i>Show past league members</label></p>'
     '<div class="scroll" tabindex="0" role="region" aria-label="Overall standings"><table class="ov"><thead><tr><th></th>'+''.join(f'<th class="n" aria-sort="{"descending" if i==1 else "none"}"><button type="button" class="srt">{h}</button>{tip(t,h)}</th>' for i,(h,t) in enumerate(H))+'</tr></thead><tbody>'+''.join(f'<tr{"" if o in CUR else " class=gone hidden"}><th scope="row" data-m="{html.escape(o)}"><span class="no"></span>{nm(o)}{"" if o in CUR else "<small>left</small>"}</th>'+''.join(td(i,c,o) for i,c in enumerate(v))+'</tr>' for o,v in rows)+'</tbody></table></div><script>const LAST='+json.dumps({n:{o:[[None if c[0] is None else round(c[0],5),c[1]] for c in v] for o,v in standing_rows(league.YEARS[-n:])} for n in range(1,N)},ensure_ascii=False,separators=(',',':'))+f',YEARS={json.dumps(league.YEARS)}</script>')
def by_season():
    R=[]; who=lambda o:nm(o).replace(' ','&nbsp;')
    for y in league.YEARS:
        S=D['stand'][str(y)]; L=[(p,o,w) for Y,w,a,s,b,t in D['games'] if Y==y and (PWK(y) is None or w<PWK(y)) for o,p in ((a,s),(b,t))]
        def rec(f): k=f(r[1] for r in S); T=[r for r in S if r[1]==k]; return f'<b>{T[0][1]}–{T[0][2]}</b><small>'+', '.join(who(r[0]) for r in T)+'</small>'
        sc=lambda x:(x[0],f'{x[0]:.2f}'.rstrip('0').rstrip('.') if y==2017 else f'{x[0]:.2f}',f'<small>{who(x[1])}, week&nbsp;{x[2]}</small>')
        R.append((y,CHN.get(y),TOILET.get(y),rec(max),rec(min),*( [sc(max(L)),sc(min(L)),(lambda v:(v,f'{v:.1f}',''))(sum(x[0] for x in L)/len(L))] if L else [None]*3)))
    X=[[f(r[i][0] for r in R if r[i]) for f in (max,min)] for i in (5,6,7)]
    def num(c,x): return '<td><span>–</span></td>' if c is None else f'<td class="{"hi" if c[0]==x[0] else "lo" if c[0]==x[1] else ""}"><span>{c[1]}</span>{c[2]}</td>'
    H=[('Champion',UNF.strip()),('Toilet bowl','The winner of the consolation bracket, who gets the first pick of the next draft. None is known before 2018.'),('Best record','Regular season.'),('Worst record','Regular season.'),('High score','Highest score by one team in one week. The scores from 2015 and 2016 are lost.'),('Low score','Lowest score by one team in one week. The scores from 2015 and 2016 are lost.'),('Average PPG','Average points per game across the whole league, regular season only.')]
    return ('<style>.ys{min-width:860px}.ys th,.ys td{padding:9px 14px 9px 0;vertical-align:top;text-align:left}.ys thead th{vertical-align:bottom;white-space:nowrap}.ys tr>:first-child{position:sticky;left:0;z-index:1;background:var(--paper)}.ys tbody th{font:700 19px/1.3 Vollkorn,Georgia,serif;font-variant-numeric:lining-nums;border-bottom:1px solid var(--ink)}.ys .es{--e:#8f0d18}.ys .sl{--e:#143a6b}.ys tbody tr>th{box-shadow:inset 8px 0 var(--e);padding-left:18px}.ys thead tr>:first-child{padding-left:18px}.ys tbody .era th{background:var(--e);color:#fff;font:400 21px/1 var(--thin);padding:8px 18px;border-bottom:0}.era span{position:sticky;left:18px}.ys tbody th a{display:inline-block;padding:3px 0}.ys td>span,.ys td>b,.ys td>i{display:inline-block;padding:3px 0;border:2px solid transparent;border-width:2px 0;font-style:normal;font-weight:700}.ys small{display:block;font-size:15px;line-height:1.3}.ys .hi>span,.ys .lo>span{padding:3px 7px;margin-left:-7px;border-width:2px}.ys .hi>span{background:var(--ink);color:#fff}.ys .lo>span{background:#fff;border-color:var(--ink)}</style>'
     '<p class="key"><b class="hi">Highest</b> <b class="lo">Lowest</b></p><div class="scroll" tabindex="0" role="region" aria-label="Season by season"><table class="ys"><thead><tr><th>Season</th>'+''.join(f'<th>{h}{tip(t,h) if t else ""}</th>' for h,t in H)+'</tr></thead>'
     +''.join(f'<tbody class="{c}"><tr class="era"><th colspan="8" scope="rowgroup"><span>{h}</span></th></tr>'+''.join(f'<tr><th scope="row"><a href="#y{r[0]}">{r[0]}</a></th>'+''.join(f'<td><i>{who(o) if o else "–"}</i>{tip("Not confirmed yet.","Champion") if k==0 and o and league.unsure(r[0]) else ""}</td>' for k,o in enumerate(r[1:3]))+f'<td>{r[3]}</td><td>{r[4]}</td>'+''.join(num(c,x) for c,x in zip(r[5:],X))+'</tr>' for r in R if (r[0]<2018)==(c=='es'))+'</tbody>' for c,h in (('es','ESPN'),('sl','Sleeper')))+'</table></div>')
def st(y):
    S=D['stand'][str(y)]
    return f'<details><summary>Final table, {y}</summary>'+table(['','','Won','Lost','For','Against'],[[i+1,disp(r[0]),r[1],r[2],*(f'{v:,.1f}' if v else '–' for v in r[4:6])] for i,r in enumerate(S)],num=(2,3,4,5),win=lambda r,y=y:CHN.get(y) and r[1]==disp(CHN[y]))+(f'<p style="margin-top:10px">The champion is in bold. {tip(NOTE[y],"About this table")}</p>' if y in NOTE else '<p style="margin-top:10px">The champion is in bold.</p>' if y in CHN else f'<p style="margin-top:10px">After week {league.finished(y)}.</p>')+'</details>'
def bracket(y):
    """A tournament bracket with everybody's picture. The top four play first v fourth and second v third, then the final and a game for third."""
    S=[r[0] for r in D['stand'][str(y)][:4]]
    def face(o,mood=''):
        i=ID[o]; m=f'{i}_{mood}' if mood and os.path.exists(os.path.join(OUT,f'img/{i}_{mood}.webp')) else i
        return f'<span class="face" style="--c:{COL[i]}"><img src="img/{m}.webp" width="480" height="600" loading="lazy" alt=""></span>'
    def one(o,g=None,c=''):
        if not o: return '<li class="tbd"><span class="face">?</span><span class="pl"><b>To be decided</b></span></li>'
        k='' if not g else 'won' if g[1]==o else 'lost'
        return f'<li class="{k}{c}">{face(o,"sad" if k=="lost" else "win" if c else "")}<span class="pl"><b>{nm(o)}</b>'+(f'<span>{g[0][o]:.2f}</span>' if g else '')+'</span></li>'
    def col(h,L,c=''): return f'<div class="col{c}"><p>{h}</p><div class="run">'+''.join('<ul>'+''.join(x)+'</ul>' for x in L)+'</div></div>'
    def game(a,b,w):
        g=[x for x in D['games'] if x[0]==y and x[1]==w and {x[2],x[4]}=={a,b}] if a and b else []
        if not g: return None
        x=g[0]; p={x[2]:x[3],x[4]:x[5]}; assert p[a]!=p[b]
        return p,(a if p[a]>p[b] else b),(b if p[a]>p[b] else a)
    if y<2018 and league.playoff(y):   # the results are known but not the scores
        B=league.playoff(y); v=lambda o,w:one(o).replace('class=""',f'class="{"won" if o==w else "lost"}"').replace(f'{ID[o]}.webp',f'{ID[o]}.webp' if o==w or not os.path.exists(os.path.join(OUT,f'img/{ID[o]}_sad.webp')) else f'{ID[o]}_sad.webp')
        return f'<div class="br" role="group" aria-label="Playoff bracket, {y}">'+col('Semi-finals '+tip('ESPN deleted the playoffs of this season, so the scores are lost. '+('This is pieced together from old messages and the seeding, and it is not confirmed.' if league.unsure(y) else 'A member remembers who played in the final. The semi-finals follow from that, because first always plays fourth and second always plays third.'),'Where this comes from'),[[v(a,w),v(b,w)] for a,b,w,p in B if not p])+col('Final',[[v(a,w),v(b,w)] for a,b,w,p in B if p==1])+col('Champion',[[one(CHN[y],None,' ch')]],' end')+'</div>'
    if y<2018:  # only the champion's path is known, until the rest is filled in
        c=CHN[y]; assert c in S; q='<li class="tbd"><span class="face">?</span><span class="pl"><b>Unknown</b></span></li>'
        me=lambda:one(c).replace('class=""','class="won"'); rest=[nm(o) for o in S if o!=c]
        t=tip(f'The other three in the playoffs were {rest[0]}, {rest[1]} and {rest[2]}. ESPN deleted the playoffs of this season, so who played whom and the scores are not known yet.'+(f' {nm(c)} is thought to have won, but it is not confirmed.' if league.unsure(y) else ''),'What is missing')
        return f'<div class="br" role="group" aria-label="Playoff bracket, {y}">'+col(f'Semi-finals {t}',[[me(),q],[q,q]])+col('Final',[[me(),q]])+col('Champion',[[one(c,None,' ch')]],' end')+'</div>'
    w=PWK(y)
    if not any(g['stage']=='semi' for g in league.games(y,done=False)): return ''   # the playoffs are not set yet
    g1=game(S[0],S[3],w); g2=game(S[1],S[2],w)
    f1,f2=(g[1] if g else None for g in (g1,g2)); t1,t2=(g[2] if g else None for g in (g1,g2)); F=game(f1,f2,w+1); H=game(t1,t2,w+1)
    assert (F and F[1])==CHN.get(y),(y,F)
    third=f'<div class="br3"><p>Third place</p><ul>{one(t1,H)}{one(t2,H)}</ul></div>' if H else ''
    return f'<div class="br" role="group" aria-label="Playoff bracket, {y}">'+col(f'Semi-finals<small>Week {w}</small>',[[one(S[0],g1),one(S[3],g1)],[one(S[1],g2),one(S[2],g2)]])+col(f'Final<small>Week {w+1}</small>',[[one(f1,F),one(f2,F)]])+col('Champion',[[one(CHN.get(y),None,' ch')]],' end')+'</div>'+third
def yr(y):
    t,P_,e=summary.T.get(y) or (summary.say("{'So far' if is_live(%d) else show(champion(%d))+' wins it'}"%(y,y)),[],[]); w=str(y); para=lambda L:' '.join(x.render(w) for x in L); dash=lambda x:re.sub(r"(?<=[0-9])–(?=[0-9])","\u2060–\u2060",x)
    return f'<article class="yr" id="y{y}"><p class="d">{y}</p><h3>{t.render(w)}</h3>{bracket(y)}<div class="txt">{dash(P(*map(para,P_)))}{f'<p class="end">{dash(para(e))}</p>' if e else ''}</div>{st(y)}<p class="more"><a href="data.html#/season/{y}">All the data from {y}</a></p></article>'
SWAP=scene('swap','Phil on one plinth marked 8th to 1st, celebrating. Miguel on another marked 1st to 8th, not celebrating.','December 2018 to December 2019.')
body=f'''<style>.yr .more{{margin:.4em 0 0}}</style><h1 style="font-size:clamp(28px,9.2vw,106px)">Historical summary</h1>
{sec('Overall standings',standings(),id='standings')}
{sec('Season by season',by_season(),id='by-season')}
<section>{''.join(yr(y)+(SWAP if y==2018 else '') for y in league.YEARS)}</section>'''
prose.finish()
page('seasons.html','Historical summary',f'Every season of the redraft league from {league.YEARS[0]} to {NOW}, with playoff brackets and final tables.',body,'''<script>(()=>{const t=document.querySelector('.ov'),B=t.tBodies[0],R=[...B.rows],past=document.getElementById('past'),box=document.getElementById('pastbox'),last=document.getElementById('last'),name=r=>r.cells[0].dataset.m,cut=v=>v==null||v===''?null:+v;
document.getElementById('lastbox').hidden=false;LAST[0]=Object.fromEntries(R.map(r=>[name(r),[...r.cells].slice(1).map(c=>[cut(c.dataset.v),c.textContent])]));let by=1,dir=-1;
const go=()=>{const n=+last.value,L=LAST[n],gone=r=>r.classList.contains('gone');
document.getElementById('span').textContent=n===1?'':(n?YEARS[YEARS.length-n]:YEARS[0])+' to '+YEARS.at(-1);
box.hidden=!R.some(r=>gone(r)&&L[name(r)]);
R.forEach(r=>{const v=L[name(r)];r.hidden=!v||gone(r)&&!past.checked;if(v)v.forEach(([x,s],i)=>{const c=r.cells[i+1];c.dataset.v=x??'';c.firstChild.textContent=s})});
const S=R.filter(r=>!r.hidden),val=(r,i)=>cut(r.cells[i+1].dataset.v);
for(let i=0;i<R[0].cells.length-1;i++){const V=S.map(r=>val(r,i)).filter(v=>v!=null),a=Math.max(...V),z=Math.min(...V);R.forEach(r=>{const v=val(r,i),on=i>0&&!r.hidden&&v!=null&&a!==z;r.cells[i+1].classList.toggle('hi',on&&v===a);r.cells[i+1].classList.toggle('lo',on&&v===z)})}
const less=(x,y,i,d)=>{x=val(x,i);y=val(y,i);return x==null||y==null?(x==null)-(y==null):d*(x-y)};
S.sort((x,y)=>less(x,y,by,dir)||less(x,y,6,-1));S.forEach(r=>B.append(r));
S.forEach(r=>{const v=val(r,by);r.querySelector('.no').textContent=v==null?'–':1+S.filter(q=>{const w=val(q,by);return w!=null&&dir*(w-v)<0}).length})};
last.onchange=past.onchange=go;t.querySelectorAll('.srt').forEach((b,i)=>b.onclick=()=>{dir=by===i?-dir:-1;by=i;t.querySelectorAll('[aria-sort]').forEach(x=>x.setAttribute('aria-sort','none'));b.parentNode.setAttribute('aria-sort',dir<0?'descending':'ascending');go()});go()})()</script>''')
