import os,re
from base import *
CHN={2015:'Rosen',2016:'Phil',2017:'Rob',2018:'Miguel',2019:'Phil',2020:'Ben',2021:'Miguel',2022:'Tommy',2023:"O'Keefe",2024:'Nelms',2025:'George'}
NOTE={2015:'The points and fixtures are lost.',2016:'The points and fixtures are lost.',2017:'The points against come from fixtures worked out from the results.'}
def disp(o): return 'The Ghost' if o=='Ghost' else 'The Spreadsheet' if o=='Spreadsheet' else nm(o)
# Overall standings. Rates, because people joined in different years.
# No known toilet bowl before 2018.
TOILET={2018:'Phil',2019:"O'Keefe",2020:'Spreadsheet',2021:'Rosen',2022:'Rosen',2023:'Miguel',2024:'Fiely',2025:'Fiely'}  # who got the next year's first pick
WHO=CUR+['Rob','Taco','Abs']
PWK=lambda y:15 if y<=2020 else 16
def tally():
    A={o:dict(se=[],w=0,g=0,top=0,wk=0,hi=0,lo=0,pf=0,rel=0,n=0,pw=0,pl=0,fin=0) for o in WHO}; wk={}
    top={int(y):[r[0] for r in S[:4]] for y,S in D['stand'].items()}
    for y,S in D['stand'].items():
        for i,r in enumerate(S):
            if r[0] in A: a=A[r[0]]; a['se'].append(int(y)); a['w']+=r[1]; a['g']+=r[1]+r[2]; a['top']+=i<4
    for y,w,a,s,b,t in D['games']:
        if w<PWK(y): wk.setdefault((y,w),{}).update({a:s,b:t})
        elif y<2026 and a in top[y] and b in top[y]:
            won,lost=(a,b) if s>t else (b,a)
            if w==PWK(y): A[won]['pw']+=1; A[lost]['pl']+=1; A[won]['fin']+=1
            elif CHN[y] in (a,b): A[won]['pw']+=1; A[lost]['pl']+=1; assert won==CHN[y]
    for (y,w),L in wk.items():
        m=sum(L.values())/len(L)
        for o,p in L.items():
            if o in A: a=A[o]; a['pf']+=p; a['rel']+=p-m; a['n']+=1
    for L in list(wk.values())+[x for y in D['ranks'].values() for x in y]:
        for o,p in L.items():
            if o in A: a=A[o]; a['wk']+=1; a['hi']+=p==max(L.values()); a['lo']+=p==min(L.values())
    return A
def standings():
    A=tally(); rows=[]
    for o in WHO:
        a=A[o]; full=[y for y in a['se'] if y<2026]; sl=[y for y in full if y>=2018]; ti=sum(CHN[y]==o for y in full)
        I=lambda v:(v,str(v)) if sl else (None,'–')
        pc=lambda k,n:(a[k]/a[n],f'{100*a[k]/a[n]:.1f}%'); d=a['rel']/a['n']
        rows.append((o,[(len(a['se']),str(len(a['se']))),(ti,str(ti)),(lambda v:(v,str(v)))(a['fin']+sum(CHN[y]==o for y in full if y<2018)),(lambda v:(v,str(v)))(a['pw']+2*sum(CHN[y]==o for y in full if y<2018)),(a['top'],str(a['top'])),I(sum(TOILET[y]==o for y in sl)),pc('w','g'),(a['pf']/a['n'],f"{a['pf']/a['n']:.1f}"),(d,f'{d:+.1f}'.replace('-','−')),pc('hi','wk'),pc('lo','wk')]))
    H=[('Seasons','Every season played, including 2026.'),('Titles','Championships won since 2015. 2026 is not finished.'),('Finals','Finals reached. Nobody recorded who lost the finals of 2015, 2016 and 2017, so those three count only for the winners.'),('Playoff wins','Semi-finals and finals won. The champions of 2015, 2016 and 2017 get two each, because it takes two wins to win the title. Anyone else’s playoff wins from those years are unknown.'),('Playoffs','Seasons he made the playoffs, by finishing in the top four of the table. It has been four teams every year, even in 2015 when the league had six.'),
     ('Toilet bowls','The consolation bracket, for the first pick of the next draft. You won it by losing until 2020, and by winning since the Sleeper set-up changed in 2021. The spreadsheet won in 2020. None is known before 2018.'),
     ('Win %','Regular-season games won since 2015.'),('Points per game','Regular-season average since 2017. Older scores are lost. Line-ups grew in 2022, so newer managers have an advantage here.'),('PPG against average','Points per game above or below the league’s average score that same week. This is the fairest way to compare people from different years.'),('Best of the week','How often he had the highest score in the league that week, since 2015.'),('Worst of the week','How often he had the lowest score in the league that week, since 2015.')]
    rows.sort(key=lambda r:(-r[1][1][0],-r[1][6][0]))
    X=[[f([v[i][0] for o,v in rows if o in CUR and v[i][0] is not None]) for i in range(len(H))] for f in (max,min)]
    def td(i,c,o):
        k='' if i==0 or c[0] is None or o not in CUR else ' hi' if c[0]==X[0][i] else ' lo' if c[0]==X[1][i] else ''
        return f'<td class="n{k}" data-v="{"" if c[0] is None else round(c[0],5)}"><span>{c[1]}</span></td>'
    for o,v in rows: print(o,[c[1] for c in v])
    return ('<style>.ov{min-width:880px}.ov th,.ov td{padding:8px 0 8px 8px;vertical-align:middle}.ov td{text-align:right}.ov thead th{vertical-align:bottom;font-size:20px;white-space:normal;text-align:right}.ov tbody th{font:700 18px/1.2 Vollkorn,Georgia,serif;border-bottom:1px solid var(--ink)}.ov tr>:first-child{position:sticky;left:0;z-index:1;background:var(--paper);padding:8px 10px 8px 0;text-align:left;white-space:nowrap}.ov .tip{display:block;margin:2px 0 0 auto}.ov small{font-size:14px;font-weight:500;margin-left:5px}.ov .srt{font:inherit;color:inherit;background:none;border:0;padding:6px 0;cursor:pointer;text-align:right;text-decoration:underline;text-underline-offset:4px}.ov [aria-sort=descending] .srt::after{content:" ▼";font-size:.6em}.ov [aria-sort=ascending] .srt::after{content:" ▲";font-size:.6em}.ov td span,.key b{display:inline-block;padding:3px 7px;border:2px solid transparent;font-weight:500}.ov .hi span,.key .hi{background:var(--ink);color:#fff;font-weight:800}.ov .lo span,.key .lo{background:#fff;border-color:var(--ink);font-weight:800}.key{margin:0 auto 12px;text-align:center}.key b{margin:0 3px;font-size:16px}.sw{display:inline-flex;align-items:center;gap:10px;min-height:44px;cursor:pointer}.sw input{position:absolute;opacity:0;width:1px;height:1px}.sw i{width:48px;height:26px;border:3px solid var(--ink);border-radius:14px;background:#fff;position:relative;flex:none}.sw i::after{content:"";position:absolute;width:14px;height:14px;border-radius:50%;background:var(--ink);top:3px;left:3px}.sw :checked+i{background:var(--ink)}.sw :checked+i::after{left:auto;right:3px;background:#fff}.sw :focus-visible+i{outline:4px solid #ffc928;outline-offset:3px}</style>'
     '<p class="key"><b class="hi">Highest</b> <b class="lo">Lowest</b></p><p class="key" id="pastbox" hidden><label class="sw"><input type="checkbox" role="switch" id="past"><i></i>Show past league members</label></p>'
     '<div class="scroll" tabindex="0" role="region" aria-label="Overall standings"><table class="ov"><thead><tr><th></th>'+''.join(f'<th class="n" aria-sort="{"descending" if i==1 else "none"}"><button type="button" class="srt">{h}</button>{tip(t,h)}</th>' for i,(h,t) in enumerate(H))+'</tr></thead><tbody>'+''.join(f'<tr{"" if o in CUR else " class=gone hidden"}><th scope="row">{nm(o)}{"" if o in CUR else "<small>left</small>"}</th>'+''.join(td(i,c,o) for i,c in enumerate(v))+'</tr>' for o,v in rows)+'</tbody></table></div>')
def by_season():
    R=[]; who=lambda o:nm(o).replace(' ','&nbsp;')
    for y in range(2015,2027):
        S=D['stand'][str(y)]; L=[(p,o,w) for Y,w,a,s,b,t in D['games'] if Y==y and w<PWK(y) for o,p in ((a,s),(b,t))]
        def rec(f): k=f(r[1] for r in S); T=[r for r in S if r[1]==k]; return f'<b>{T[0][1]}–{T[0][2]}</b><small>'+', '.join(who(r[0]) for r in T)+'</small>'
        sc=lambda x:(x[0],f'{x[0]:.2f}'.rstrip('0').rstrip('.') if y==2017 else f'{x[0]:.2f}',f'<small>{who(x[1])}, week&nbsp;{x[2]}</small>')
        R.append((y,CHN.get(y),TOILET.get(y),rec(max),rec(min),*( [sc(max(L)),sc(min(L)),(lambda v:(v,f'{v:.1f}',''))(sum(x[0] for x in L)/len(L))] if L else [None]*3)))
    X=[[f(r[i][0] for r in R if r[i]) for f in (max,min)] for i in (5,6,7)]
    def num(c,x): return '<td><span>–</span></td>' if c is None else f'<td class="{"hi" if c[0]==x[0] else "lo" if c[0]==x[1] else ""}"><span>{c[1]}</span>{c[2]}</td>'
    H=[('Champion','2026 is not finished.'),('Toilet bowl','The winner of the consolation bracket, who gets the first pick of the next draft. None is known before 2018.'),('Best record','Regular season.'),('Worst record','Regular season.'),('High score','Highest score by one team in one week. The scores from 2015 and 2016 are lost.'),('Low score','Lowest score by one team in one week. The scores from 2015 and 2016 are lost.'),('Average PPG','Average points per game across the whole league, regular season only.')]
    for r in R: print(*r[:3],*(c and c[1:] for c in r[5:]))
    return ('<style>.ys{min-width:860px}.ys th,.ys td{padding:9px 14px 9px 0;vertical-align:top;text-align:left}.ys thead th{vertical-align:bottom;white-space:nowrap}.ys tr>:first-child{position:sticky;left:0;z-index:1;background:var(--paper)}.ys tbody th{font:700 19px/1.3 Vollkorn,Georgia,serif;font-variant-numeric:lining-nums;border-bottom:1px solid var(--ink)}.ys .es{--e:#8f0d18}.ys .sl{--e:#143a6b}.ys tbody tr>th{box-shadow:inset 8px 0 var(--e);padding-left:18px}.ys thead tr>:first-child{padding-left:18px}.ys tbody .era th{background:var(--e);color:#fff;font:400 21px/1 var(--thin);padding:8px 18px;border-bottom:0}.era span{position:sticky;left:18px}.ys tbody th a{display:inline-block;padding:3px 0}.ys td>span,.ys td>b,.ys td>i{display:inline-block;padding:3px 0;border:2px solid transparent;border-width:2px 0;font-style:normal;font-weight:700}.ys small{display:block;font-size:15px;line-height:1.3}.ys .hi>span,.ys .lo>span{padding:3px 7px;margin-left:-7px;border-width:2px}.ys .hi>span{background:var(--ink);color:#fff}.ys .lo>span{background:#fff;border-color:var(--ink)}</style>'
     '<p class="key"><b class="hi">Highest</b> <b class="lo">Lowest</b></p><div class="scroll" tabindex="0" role="region" aria-label="Season by season"><table class="ys"><thead><tr><th>Season</th>'+''.join(f'<th>{h}{tip(t,h) if t else ""}</th>' for h,t in H)+'</tr></thead>'
     +''.join(f'<tbody class="{c}"><tr class="era"><th colspan="8" scope="rowgroup"><span>{h}</span></th></tr>'+''.join(f'<tr><th scope="row"><a href="#y{r[0]}">{r[0]}</a></th>'+''.join(f'<td><i>{who(o) if o else "–"}</i></td>' for o in r[1:3])+f'<td>{r[3]}</td><td>{r[4]}</td>'+''.join(num(c,x) for c,x in zip(r[5:],X))+'</tr>' for r in R if (r[0]<2018)==(c=='es'))+'</tbody>' for c,h in (('es','ESPN'),('sl','Sleeper')))+'</table></div>')
def st(y):
    S=D['stand'][str(y)]
    if y==2021: S=[r for r in S]
    return f'<details><summary>Final table, {y}</summary>'+table(['','','Won','Lost','For','Against'],[[i+1,disp(r[0]),r[1],r[2],*(f'{v:,.1f}' if v else '–' for v in r[4:6])] for i,r in enumerate(S)],num=(2,3,4,5),win=lambda r,y=y:CHN.get(y) and r[1]==disp(CHN[y]))+(f'<p style="margin-top:10px">The champion is in bold. {tip(NOTE[y],"About this table")}</p>' if y in NOTE else '<p style="margin-top:10px">The champion is in bold.</p>' if y in CHN else '<p style="margin-top:10px">After week 15.</p>')+'</details>'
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
    if y<2018:  # only the champion's path is known, until the rest is filled in
        c=CHN[y]; assert c in S; q='<li class="tbd"><span class="face">?</span><span class="pl"><b>Unknown</b></span></li>'
        me=lambda:one(c).replace('class=""','class="won"'); rest=[nm(o) for o in S if o!=c]
        t=tip(f'The other three in the playoffs were {rest[0]}, {rest[1]} and {rest[2]}. ESPN deleted the playoffs of this season, so who played whom and the scores are not known yet.','What is missing')
        return f'<div class="br" role="group" aria-label="Playoff bracket, {y}">'+col(f'Semi-finals {t}',[[me(),q],[q,q]])+col('Final',[[me(),q]])+col('Champion',[[one(c,None,' ch')]],' end')+'</div>'
    w=PWK(y); g1=game(S[0],S[3],w); g2=game(S[1],S[2],w)
    f1,f2=(g[1] if g else None for g in (g1,g2)); t1,t2=(g[2] if g else None for g in (g1,g2)); F=game(f1,f2,w+1); H=game(t1,t2,w+1)
    assert (F and F[1])==CHN.get(y),(y,F)
    third=f'<div class="br3"><p>Third place</p><ul>{one(t1,H)}{one(t2,H)}</ul></div>' if H else ''
    return f'<div class="br" role="group" aria-label="Playoff bracket, {y}">'+col(f'Semi-finals<small>Week {w}</small>',[[one(S[0],g1),one(S[3],g1)],[one(S[1],g2),one(S[2],g2)]])+col(f'Final<small>Week {w+1}</small>',[[one(f1,F),one(f2,F)]])+col('Champion',[[one(CHN.get(y),None,' ch')]],' end')+'</div>'+third
def yr(y,title,text,end): return f'<article class="yr" id="y{y}"><p class="d">{y}</p><h3>{title}</h3>{bracket(y)}<div class="txt">{re.sub(r"(?<=[0-9])–(?=[0-9])","\u2060–\u2060",P(*text.split("|")))}<p class="end">{end}</p></div>{st(y)}</article>'
body=f'''<h1 style="font-size:clamp(28px,10.2vw,118px)">Historical record</h1>
{sec('Overall standings',standings(),id='standings')}
{sec('Season by season',by_season(),id='by-season')}
<section>{yr(2015,'Six people and Tim Tebow','Miguel had the first pick of the first draft and took Adrian Peterson. George found Cam Newton in the seventh round, in the year Newton was the NFL’s most valuable player, and Todd Gurley in the tenth. He used his last pick on Tim Tebow, who was released before the season started.|George and Phil both went 8–5 and George finished first. Aaron went 3–10.','Rosen finished fourth and won the title. The whole draft is on the <a href="drafts.html#first">drafts page</a>.')}
{yr(2016,'Aaron finishes first, Phil wins it','Abs and the Taco team made it eight. Aaron went 11–3, one win ahead of Rosen. It is the only time he has ever been top, and nobody beat eleven wins until 2026.|Abs went 1–13. He had the lowest score of the week seven times.','Phil went 8–6, finished fourth and won the title. That was two years running for the team in fourth.')}
{yr(2017,'First to last, the first time','Aaron went from 11–3 to 3–11 and from first to last. He scored 66.5 in week 1, the lowest of the year, and 174.7 in week 4, the highest.|Rosen finished first with nine wins and the most points. Phil, Rob, George and Miguel all went 8–6 behind him, and were separated on points.|The Taco team had no owner. It was given a middling score each week, won six, and finished above Aaron.','Rob beat Abs 172.7 to 165.8 in the last week, finished third and won the title. By the next draft he had left.')}
{yr(2018,'Miguel buys a quarterback','The league moved to Sleeper, and O’Keefe came in as Rob went out. The draft took three days. Before anyone picked, Miguel swapped his first, second and fourth for Aaron’s. He took Todd Gurley, Leonard Fournette and Davante Adams. Aaron took Aaron Rodgers, Christian McCaffrey and Mike Evans.|In November Miguel was 7–2 and Aaron was 3–6, so Miguel went back for Rodgers too, with the Minnesota defence thrown in. That defence scored 27.2 in the semi-final. Rodgers scored 42.88 in the final.|Rosen had finished top, with 245 points more than anyone else, and gone past 200 three weeks running. He scored 101.48 in his semi-final with Derrick Henry’s 29.74 on the bench.','Phil came last, at 3–11. Remember that.')}
{scene('swap','Phil on one plinth marked 8th to 1st, celebrating. Miguel on another marked 1st to 8th, not celebrating.','December 2018 to December 2019.')}
{yr(2019,'Last to first, first to last','The champion finished last and the team that had finished last became champion. Miguel went 3–11. Phil went 7–7, lost his final game by 42 and was fourth.|He then beat both of the 10–4 teams. The semi-final was 153.44 to 149.56 against the Taco team, who had been top since week 7. In the final Ryan Fitzpatrick scored 32.66 and Lamar Jackson, a seventh-round pick, 27.82.|Aaron lost that final by 22.70. DK Metcalf was in his team and scored nothing. Kenyan Drake was on his bench and scored 31.9. Swap the two and Aaron is champion. Drake had also been on the bench the week before, with 39.1.','Nobody made a trade all year. The Taco team and Abs left at the end of it.')}
{yr(2020,'New faces, one of them a formula','Ben, Fiely, Tommy and a spreadsheet joined. Ben won the league at the first attempt.|He paid sixty dollars for Andy Dalton in October, which looked like panic. Dalton scored 27.58 in the final. Stefon Diggs, an eighth-round pick, scored 37.0. George lost by 14.58 with Kirk Cousins’s 22.64 on the bench, which would not quite have done it.|Five teams finished 7–7. Miguel had the most points of the five and got the last playoff place, in spite of losing to the spreadsheet in week 14.','On Christmas Day Alvin Kamara ran for six touchdowns and scored 54.7 for Miguel. It is still the most anybody has scored in this league. It won him third place.')}
{yr(2021,'From two and six','After eight weeks Miguel was 2–6 and ninth. Only George was below him.|He sold Tom Brady to Fiely for Jalen Hurts. He sold Aaron three players for Austin Ekeler and CeeDee Lamb. He picked up Rashaad Penny for nothing. Then he won nine in a row, the last of them the final, in which Penny scored 31.5 and only three of his ten starters were men he had drafted.|He was also running a second team that year. It had no owner, no functioning players and a better record than four of its rivals.','The winning run went on into the next season and reached twelve.')}
{yr(2022,'Three dollars','Nelms took over the empty seat. Miguel, Fiely and Tommy all finished 10–5.|In December Tommy dropped Jimmy Garoppolo, for whom Fiely had once paid ninety dollars, and claimed Brock Purdy for three. Purdy started the semi-final and the final. Austin Ekeler scored 30.1, the Jacksonville defence 23.0, and Tommy beat Miguel by 41.16 with Mike Evans’s 43.7 left on the bench.|Miguel had reached the final by beating Ben with a Detroit defence that scored minus 12.4. Phil led the table with a week to go, lost to Miguel and missed the playoffs on points.','George went 3–12. His team was called Throw Rogan.')}
{yr(2023,'The champion’s first two picks scored 21.1','O’Keefe spent his first-round pick on keeping Nick Chubb, who was hurt in week 2, and his second on Aaron Rodgers, who was hurt four plays into the season. Together they gave him 21.1 points.|He won the league anyway, with Jordan Love from round 11, Raheem Mostert from round 16 and Tyrod Taylor, bought that week for twenty-five dollars. He was sixth on points scored.|Tommy was first on points scored, with the most in the league’s history, and lost the final by 14.82. His best possible team would have won it by 0.14.','The best score in each of the last two weeks, 192.72 and 228.02, was Miguel’s. He was playing for fifth.')}
{yr(2024,'The best final there has been','George won nine in a row, finished 11–4 and scored 196.26 in the final. That would have won every other final this league has played.|Nelms scored 207.94. His quarterbacks were Baker Mayfield, a tenth-round pick, who had 34.56, and Aidan O’Connell, a ten-dollar pick-up, who had 17.58.|He also had 22.0 from Jameson Williams, who had been on George’s own bench in October. George lost by 11.68.','404.20 between them, the most in any game. George’s is the second-highest losing score ever. He also has the highest.')}
{yr(2025,'Believe it or not','George won it. He finished top again, with more points than anyone, and nobody got within twenty of him in the playoffs.|Puka Nacua scored 40.5 in the semi-final. Bijan Robinson scored 37.4 in the final, Drake Maye 32.44 and Trevor Lawrence, a tenth-round pick, 24.12. O’Keefe managed 88.86, the lowest score in any final, and lost by 106.40, the widest margin in one.|Rosen scored 39.2 in week 12 with eight men who did not play.','There is a thirteen-minute film about George trying to reach the playoffs in the dynasty league. Nobody has made one about this.')}
{yr(2026,'So far','Nelms and Miguel both finished 12–3. Nobody had won more than eleven before.|Nobody has made a trade, for the first time since 2019. Rosen has not made a move of any kind. George, the champion, started 2–9 and finished eighth.|Aaron let Patrick Mahomes back into the draft after keeping him for four years, got him again in the fourth round, and went 3–12.','Four former champions are left.')}</section>'''
page('seasons.html','Historical record','Every season of the redraft league from 2015 to 2026, with final tables.',body,'''<script>(()=>{const t=document.querySelector('.ov'),c=document.getElementById('past'),R=[...t.tBodies[0].rows];document.getElementById('pastbox').hidden=false;
const go=()=>{R.forEach(r=>{if(r.classList.contains('gone'))r.hidden=!c.checked});const S=R.filter(r=>!r.hidden);for(let i=2;i<R[0].cells.length;i++){const V=S.map(r=>r.cells[i].dataset.v).filter(v=>v!=='').map(Number),a=Math.max(...V),z=Math.min(...V);R.forEach(r=>{const d=r.cells[i],v=d.dataset.v,on=!r.hidden&&v!=='';d.classList.toggle('hi',on&&+v===a);d.classList.toggle('lo',on&&+v===z&&a!==z)})}};c.onchange=go;go()})();
document.querySelectorAll('.ov').forEach(t=>t.querySelectorAll('.srt').forEach((b,i)=>b.onclick=()=>{const h=b.parentNode,d=h.getAttribute('aria-sort')==='descending'?1:-1,B=t.tBodies[0];t.querySelectorAll('[aria-sort]').forEach(x=>x.setAttribute('aria-sort','none'));h.setAttribute('aria-sort',d<0?'descending':'ascending');[...B.rows].sort((x,y)=>d*((x.cells[i+1].dataset.v||-99)-(y.cells[i+1].dataset.v||-99))).forEach(r=>B.append(r))}))</script>''')
