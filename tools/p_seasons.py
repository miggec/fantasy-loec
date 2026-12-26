import os,re
from base import *
import summary,prose
NOTE={2015:'The points and fixtures are lost.',2016:'The points and fixtures are lost.',2017:'The points against come from fixtures worked out from the results.'}
def disp(o): return 'The Ghost' if o=='Ghost' else 'The Spreadsheet' if o=='Spreadsheet' else nm(o)
PWK=league.semi_week
UNF=f' {NOW} is not finished.' if LIVE else ''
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
    if y<2018:   # the results are known but not the scores
        B=league.playoff(y); semis=[x for x in B if not x[3]]; open_=[x for x in semis if not x[2]]
        def v(o,w):
            if not o: x=open_[0]; return f'<li class="tbd"><span class="face">?</span><span class="pl"><b>{nm(x[0])} or {nm(x[1])}</b></span></li>'
            k='' if not w else 'won' if o==w else 'lost'
            return f'<li class="{k}">{face(o,"sad" if k=="lost" else "")}<span class="pl"><b>{nm(o)}</b></span></li>'
        t='ESPN deleted the playoffs of this season, so the scores are lost. The semi-finals follow from the table, because first always plays fourth and second always plays third.'
        for a,b,_,_ in open_: t+=f' {nm(CHN[y])} is confirmed as the champion, but it is not known whether {nm(a)} or {nm(b)} reached the final.'
        if league.doubt(y): t+=f' {nm(CHN[y])} is confirmed as the champion. That Phil beat Aaron comes from old messages and is not confirmed.'
        return f'<div class="br" role="group" aria-label="Playoff bracket, {y}">'+col('Semi-finals '+tip(t,'Where this comes from'),[[v(a,w),v(b,w)] for a,b,w,p in semis])+col('Final',[[v(a,w),v(b,w)] for a,b,w,p in B if p==1])+col('Champion',[[one(CHN[y],None,' ch')]],' end')+'</div>'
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
body=f'''<style>.yr .more{{margin:.4em 0 0}}</style><h1 style="font-size:clamp(28px,9.2cqw,106px)">Summaries</h1>
{sec('Season by season',by_season(),id='by-season')}
<section>{''.join(yr(y)+(SWAP if y==2018 else '') for y in league.YEARS)}</section>'''
prose.finish()
page('seasons.html','Summaries',f'Every season of the redraft league from {league.YEARS[0]} to {NOW}, with playoff brackets and final tables.',body,'''<script>if(location.hash==='#standings')location.replace('history.html#standings')</script>''')
