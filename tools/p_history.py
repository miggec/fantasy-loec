"""The History page: the overall standings, and the way in to the summaries and the data."""
from base import *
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
        for a,b,won,place in B:
            if not won: continue   # nobody remembers who won
            A[won]['pw']+=1; l=b if won==a else a
            if l: A[l]['pl']+=1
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
    H=[('Seasons',f'Every season played, including {NOW}.' if LIVE else 'Every season played.'),('Titles','Championships won.'+''.join(f' {nm(CHN[y])}’s from {y} is not confirmed.' for y in CHN if league.unsure(y))+UNF),('Finals','Finals reached. The losing finalist of 2015 was Phil or Miguel, and is counted for neither. Phil’s place in the 2016 final is not confirmed.'),('Playoff wins','Semi-finals and finals won. Phil or Miguel won a semi-final in 2015, which is counted for neither. Phil’s semi-final win in 2016 is not confirmed.'),('Playoffs','Seasons he made the playoffs, by finishing in the top four of the table. It has been four teams every year, even in 2015 when the league had six.'),
     ('Toilet bowls','The consolation bracket, for the first pick of the next draft. You won it by losing until 2020, and by winning since the Sleeper set-up changed in 2021. The spreadsheet won in 2020. None is known before 2018.'),
     ('Win %','Regular-season games won.'),('Points per game','Regular-season average. The scores from before 2017 are lost. Line-ups grew in 2022, so newer managers have an advantage here.'),('PPG against average','Points per game above or below the league’s average score that same week. This is the fairest way to compare people from different years.'),('Best of the week','How often he had the highest score in the league that week.'),('Worst of the week','How often he had the lowest score in the league that week.')]
    X=[[f([v[i][0] for o,v in rows if o in CUR and v[i][0] is not None]) for i in range(len(H))] for f in (max,min)]
    def td(i,c,o):
        k='' if i==0 or c[0] is None or o not in CUR or X[0][i]==X[1][i] else ' hi' if c[0]==X[0][i] else ' lo' if c[0]==X[1][i] else ''
        return f'<td class="n{k}" data-v="{"" if c[0] is None else round(c[0],5)}"><span>{c[1]}</span></td>'
    return ('<style>.ov{min-width:880px}.ov th,.ov td{padding:8px 0 8px 8px;vertical-align:middle}.ov td{text-align:right}.ov thead th{vertical-align:bottom;font-size:20px;white-space:normal;text-align:right}.ov tbody th{font:700 18px/1.2 Vollkorn,Georgia,serif;border-bottom:1px solid var(--ink)}.ov tr>:first-child{position:sticky;left:0;z-index:1;background:var(--paper);padding:8px 10px 8px 0;text-align:left;white-space:nowrap}.ov .tip{display:block;margin:2px 0 0 auto}.ov small{font-size:14px;font-weight:500;margin-left:5px}.ov .srt{font:inherit;color:inherit;background:none;border:0;padding:6px 0;cursor:pointer;text-align:right;text-decoration:underline;text-underline-offset:4px}.ov [aria-sort=descending] .srt::after{content:" ▼";font-size:.6em}.ov [aria-sort=ascending] .srt::after{content:" ▲";font-size:.6em}.ov td span{display:inline-block;padding:3px 7px;border:2px solid transparent;font-weight:500}.ov .hi span{background:var(--ink);color:#fff;font-weight:800}.ov .lo span{background:#fff;border-color:var(--ink);font-weight:800}.pick select{font:700 18px/1.2 Vollkorn,Georgia,serif;color:var(--ink);background:#fff;border:3px solid var(--ink);border-radius:0;padding:8px 10px;min-height:44px;margin:0 6px}.ov .no{display:inline-block;min-width:1.7em;font-weight:500;font-variant-numeric:tabular-nums lining-nums}.sw{display:inline-flex;align-items:center;gap:10px;min-height:44px;cursor:pointer}.sw input{position:absolute;opacity:0;width:1px;height:1px}.sw i{width:48px;height:26px;border:3px solid var(--ink);border-radius:14px;background:#fff;position:relative;flex:none}.sw i::after{content:"";position:absolute;width:14px;height:14px;border-radius:50%;background:var(--ink);top:3px;left:3px}.sw :checked+i{background:var(--ink)}.sw :checked+i::after{left:auto;right:3px;background:#fff}.sw :focus-visible+i{outline:4px solid #ffc928;outline-offset:3px}</style>'
     '<p class="key pick" id="lastbox" hidden><label>Seasons <select id="last"><option value="0">All</option>'+''.join(f'<option value="{n}">Last {n}</option>' if n>1 else f'<option value="1">{NOW} only</option>' for n in range(1,N))+'</select></label> <span id="span"></span></p>'
     '<p class="key"><b class="hi">Highest</b> <b class="lo">Lowest</b></p><p class="key" id="pastbox" hidden><label class="sw"><input type="checkbox" role="switch" id="past"><i></i>Show past league members</label></p>'
     '<div class="scroll" tabindex="0" role="region" aria-label="Overall standings"><table class="ov"><thead><tr><th></th>'+''.join(f'<th class="n" aria-sort="{"descending" if i==1 else "none"}"><button type="button" class="srt">{h}</button>{tip(t,h)}</th>' for i,(h,t) in enumerate(H))+'</tr></thead><tbody>'+''.join(f'<tr{"" if o in CUR else " class=gone hidden"}><th scope="row" data-m="{html.escape(o)}"><span class="no"></span>{nm(o)}{"" if o in CUR else "<small>left</small>"}</th>'+''.join(td(i,c,o) for i,c in enumerate(v))+'</tr>' for o,v in rows)+'</tbody></table></div><script>const LAST='+json.dumps({n:{o:[[None if c[0] is None else round(c[0],5),c[1]] for c in v] for o,v in standing_rows(league.YEARS[-n:])} for n in range(1,N)},ensure_ascii=False,separators=(',',':'))+f',YEARS={json.dumps(league.YEARS)}</script>')
C={p:c for p,_,c in PAGES}
card=lambda p,t,d:f'<a href="{p}" style="--t:{C[p]}"><b>{t}</b><span>{d}</span></a>'
body=f'''<style>.on2{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}}.on2 a{{display:flex;flex-direction:column;justify-content:center;gap:10px;background:var(--t);border:5px solid var(--ink);outline:2px solid var(--ink);outline-offset:-11px;padding:30px 20px;min-height:170px;box-sizing:border-box;text-decoration:none;text-align:center}}.on2 b{{font:400 clamp(26px,3vw,34px)/1.08 var(--fat)}}.on2 span{{font-size:18px;line-height:1.35;text-wrap:balance}}.on2 a:hover b{{text-decoration:underline;text-decoration-thickness:3px;text-underline-offset:5px}}@media(max-width:700px){{.on2{{grid-template-columns:minmax(0,1fr);gap:14px}}.on2 a{{min-height:0;padding:26px 18px}}}}</style><h1>History</h1>
{sec('Overall standings',standings(),id='standings')}
<section><div class="on2">{card('seasons.html','Summaries',f'What happened in every season since {league.YEARS[0]}, with playoff brackets and final tables.')}{card('data.html','Data','Every game, line-up, draft pick and move on record.')}</div></section>'''
page('history.html','History',f'The overall standings of the redraft league from {league.YEARS[0]} to {NOW}, a summary of every season and all the data.',body,'''<script>(()=>{const t=document.querySelector('.ov'),B=t.tBodies[0],R=[...B.rows],past=document.getElementById('past'),box=document.getElementById('pastbox'),last=document.getElementById('last'),name=r=>r.cells[0].dataset.m,cut=v=>v==null||v===''?null:+v;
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
