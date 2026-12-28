"""The four star ratings on the Manager profiles page, and the figures behind them on the Ratings page under History (#/rating/<which>/<manager>).

    python3 tools/ratings.py                  everyone's figures and stars

Everything is worked out from the database and nothing needs upkeep. It starts in 2018, the first season with line-ups on record, and a season counts once its regular season is over. Trades run to the end of the league's season and everything else is the regular season. The spreadsheet and the ghost are not rated and set no averages, and only current managers get stars.
The curve goes by place alone: first gets five stars, last gets half a star, and the rest are spread evenly in between. Anyone level shares a place and the stars for the middle of it.
p_data.py writes it all to ratings.js for explore.js to show. That file is made by every build and is not kept in git.
"""
import json,math,os,re
from collections import defaultdict
from functools import lru_cache
from statistics import mean,median
import statues,league
from urllib.parse import quote
YEARS=[y for y in league.SLEEPER if league.finished_table(y)]
BETTER=3   # points a week that make a trade good, or bad if he lost them
WORDS=['none','one','two','three','four','five','six','seven','eight','nine','ten']
FEWEST=3   # trades before anyone is rated on them
who=statues.who
def weeks(y): return range(1,league.SEASON[y]['regular_weeks']+1)
def pos(p): k=league.PLAYER[p]['position']; return 'RB' if k=='FB' else k
SLOTS=(('qb',{'QB'}),('rb',{'RB'}),('wr',{'WR'}),('te',{'TE'}),('k',{'K'}),('def',{'DEF'}),('flex',{'RB','WR','TE'}),('super_flex',{'QB','RB','WR','TE'}))
def best(y,points,squad):
    """What the best line-up from a squad would have scored."""
    pool=sorted(((points.get(p,0),pos(p)) for p in squad),reverse=True); t=0
    for k,ok in SLOTS:
        for x in [x for x in pool if x[1] in ok and x[0]>0][:int(league.rule(y,'slots_'+k,'draft'))]: t+=x[0]; pool.remove(x)
    return t
@lru_cache(None)
def preseason():
    """The squad each manager had in week 1, and its best line-up every week. Not the draft itself, because some leave the kicker and the defence until afterwards."""
    out=[]
    for y in YEARS:
        rounds={(r['manager'],r['player']):r['round'] for r in league.R('draft_picks',y)}; A=[statues.week(y,w,'stats') for w in weeks(y)]
        for m in who(y):
            P=[r['player'] for r in league.lineup(y,1,m) if r['player']]; tot={p:sum(a.get(p,0) for a in A) for p in P}; p=max(P,key=tot.get)
            out.append(dict(y=y,m=m,v=mean(best(y,a,P) for a in A),p=p,round=rounds.get((m,p)),pts=round(tot[p],2)))
    return out
@lru_cache(None)
def gameday():
    """What he scored out of every 100 points that his best line-up would have."""
    out=[]
    for y in YEARS:
        for m in who(y):
            got=sum(league.score(y,w,m) for w in weeks(y)); could=sum(league.best_possible(y,w,m) for w in weeks(y))
            out.append(dict(y=y,m=m,v=100*got/could,left=(could-got)/len(weeks(y)),lost=league.perfect_wins(y,m)-sum(league.won(y,w,m) for w in weeks(y)),blank=sum(len(league.did_not_play(y,w,m)) for w in weeks(y))))
    return out
@lru_cache(None)
def pickups():
    """Everyone a manager signed once the season had begun, and then started. Whoever was in his squad in week 1 belongs to preseason() unless he was let go and signed again. Every start counts, and it is a hit if it beat the median of all the other starters at that position that week."""
    out=[]
    for y in YEARS:
        came=defaultdict(list); D={}
        for t in league.R('transactions',y):
            if t['status']=='complete': came[t['tx']]=t
        how=defaultdict(list)
        for x in league.R('transaction_moves',y):
            if x['action']=='add' and x['tx'] in came: t=came[x['tx']]; how[x['manager'],x['player']].append((t['created'],t['week'],t['type'],t['bid'] or 0))
        first={(m,r['player']) for m in league.managers(y) for r in league.lineup(y,1,m)}
        for w in weeks(y)[1:]:
            S=defaultdict(list)
            for m in league.managers(y):
                for r in league.lineup(y,w,m):
                    if r['slot']!='BN' and r['player']: S[pos(r['player'])].append((r['points'] or 0,m,r['player']))
            for L in S.values():
                for i,(q,m,p) in enumerate(L):
                    e=sorted(x for x in how.get((m,p),[]) if (2 if (m,p) in first else 1)<=x[1]<=w); rest=[x[0] for j,x in enumerate(L) if j!=i]
                    if not e or e[-1][2]=='trade' or m not in who(y): continue   # he was there from the start, or came in a trade
                    d=D.setdefault((m,p),dict(y=y,m=m,p=p,w=e[-1][1],bid=0,n=0,hits=0,pts=0)); d['bid']=max(d['bid'],e[-1][3]); d['n']+=1; d['pts']+=q; d['hits']+=bool(rest) and q>median(rest)
        out+=D.values()
    return [dict(d,pts=round(d['pts'],2)) for d in out]
@lru_cache(None)
def pick(y,rnd,original):
    """Who was taken with a manager's own pick in a round, whoever held it by then. None if that draft has not been held."""
    D=league.R('draft_picks',y) if y in league.SLEEPER else []; now={(r['round'],r['original']):r['owner'] for r in league.R('traded_picks',y) if r['season']==y} if D else {}
    slots=[s for s in {r['slot'] for r in D} if all(r['manager']==now.get((r['round'],original),original) for r in D if r['slot']==s)]
    if D and len(slots)!=1: raise SystemExit(f'{original} has no one place in the {y} draft, so his traded picks cannot be followed')
    return next((r['player'] for r in D if r['slot']==slots[0] and r['round']==rnd),None)
@lru_cache(None)
def forecast(y,w,p):
    """What he was forecast to score. A few of the early seasons have none at all for a man who played, such as Tom Brady in 2021: then it is what he averaged in his other games."""
    f=lambda w:statues.week(y,w,'projections').get(p,0); got=lambda w:statues.week(y,w,'stats').get(p,0); W=range(1,league.finished(y)+1)
    if f(w)>0 or not got(w) or sum(f(x)>0 for x in W)>2: return f(w)
    L=[got(x) for x in W if x!=w and got(x)]; return mean(L) if L else 0
@lru_cache(None)
def free(y):
    """{position: (forecast, points)} of a typical free agent: the three best forecast that nobody had, every week of the season."""
    D=defaultdict(list)
    for w in range(1,league.finished(y)+1):
        had={r['player'] for r in league.R('lineups',y) if r['week']==w}; B=defaultdict(list)
        for p,f in statues.week(y,w,'projections').items():
            if p not in had and p in league.PLAYER: B[pos(p)].append((f,p))
        for k,L in B.items(): D[k]+=[(f,statues.week(y,w,'stats').get(p,0)) for f,p in sorted(L,reverse=True)[:3]]
    return {k:(mean(f for f,_ in L),mean(q for _,q in L)) for k,L in D.items()}
CAN={k.upper():v for k,v in SLOTS}
def without(y,w,m,got,gave):
    """What his line-up would have scored without the trade. It is the one he set, less the players he got. Those he gave up are back in his squad, and the best forecast of whoever is left goes in: from the bench, or a free agent if nobody there is better."""
    line=league.lineup(y,w,m); here={r['player'] for r in line}; f=lambda p:forecast(y,w,p); real=lambda p:statues.week(y,w,'stats').get(p,0); fr=free(y)
    team=[dict(can=CAN[r['slot']],p=r['player'],q=r['points'] or 0,f=f(r['player']) if r['player'] else 0) for r in line if r['slot']!='BN']; bench=[r['player'] for r in line if r['slot']=='BN' and r['player'] not in got]+[p for p in gave if p not in here]
    for x in sorted((x for x in team if x['p'] in got),key=lambda x:len(x['can'])):
        p=max((p for p in bench if pos(p) in x['can']),key=f,default=None); a=max((fr[k] for k in x['can'] if k in fr),default=(0,0))
        if p and f(p)>=a[0]: bench.remove(p); x.update(p=p,q=real(p),f=f(p))
        else: x.update(p=None,q=a[1],f=a[0])
    for p in sorted((p for p in gave if p in bench),key=f,reverse=True):   # and one he gave up goes in ahead of a worse forecast
        x=min((x for x in team if pos(p) in x['can'] and x['f']<f(p)),key=lambda x:x['f'],default=None)
        if x: x.update(p=p,q=real(p),f=f(p))
    return sum(x['q'] for x in team)
@lru_cache(None)
def trades():
    """Each side of every trade with a player or a pick on both: his line-ups with the trade and without it, every week he had a game until the season ended. A pick counts as the player it became, and a trade waits until all its picks have been used."""
    out=[]
    for y in YEARS:
        for t in league.R('transactions',y):
            if t['type']!='trade' or t['status']!='complete': continue
            G=defaultdict(list); rounds={}
            for x in league.R('transaction_moves',y):
                if x['tx']==t['tx'] and x['action']=='add': G[x['manager']].append(x['player'])
            for x in league.R('transaction_picks',y):
                if x['tx']==t['tx']: p=pick(y,x['round'],x['original']) if x['season']==y else None; G[x['to']].append(p); rounds[p]=x['round']
            if len(G)!=2 or None in rounds: continue
            for m,o in(tuple(G),tuple(G)[::-1]):
                W=[]; got,gave=set(G[m]),set(G[o])
                for w in range(t['week'],league.finished(y)+1):
                    if (w,m) not in statues.played(y): continue
                    here={r['player'] for r in league.lineup(y,w,m)}
                    if not W and gave&here and not got&here: continue   # the trade came too late for that week's games
                    a=league.score(y,w,m); b=a-sum(r['points'] or 0 for r in league.lineup(y,w,m) if r['slot']!='BN')+without(y,w,m,got,gave); g=next(g for g in league.games(y) if g['week']==w and m in(g['a'],g['b'])); W.append([w,a,round(b,2),league.score(y,w,g['b'] if g['a']==m else g['a']),g['stage']])
                if W: out.append(dict(y=y,tx=t['tx'],date=t['created'],m=m,o=o,got=G[m],gave=G[o],v=round(mean(a-b for _,a,b,*_ in W),1),won=sum((a>c)-(b>c) for _,a,b,c,_ in W),weeks=W,**({'rounds':rounds} if rounds else {})))
    return out
def against(rows,share=False):
    """How far each manager has been above or below the season's average, on average."""
    A={y:mean(r['v'] for r in rows if r['y']==y) for y in YEARS}; D=defaultdict(list)
    for r in rows: r['d']=(100*(r['v']/A[r['y']]-1) if share else r['v']-A[r['y']]); D[r['m']].append(r['d'])
    return {m:mean(v) for m,v in D.items()}
def plus(x,d=1): s=f'{abs(x):.{d}f}'; return s if not float(s) else ('−' if x<0 else '+')+s
def waivers():
    D=defaultdict(lambda:[0,0])
    for r in pickups(): D[r['m']][0]+=r['hits']; D[r['m']][1]+=r['n']
    return {m:100*h/n for m,(h,n) in D.items()}
def dealt(m): return sum(t['m']==m for t in trades())
def trading():
    """{manager: (good, bad, seasons)}, for those with enough trades"""
    D=defaultdict(lambda:[0,0])
    for t in trades():
        if t['m'] not in who(t['y']): continue
        D[t['m']][0]+=t['v']>=BETTER; D[t['m']][1]+=t['v']<=-BETTER
    return {m:(g,b,sum(m in who(y) for y in YEARS)) for m,(g,b) in D.items() if dealt(m)>=FEWEST}
def curve(X):
    """{manager: figure} to {manager: (place, whether it is shared, stars)}"""
    V=sorted(X.values(),reverse=True); n=max(1,len(V)-1); out={}
    for m,v in X.items(): a=V.index(v); b=a+V.count(v)-1; out[m]=(a+1,b>a,math.floor(2*(5-4.5*(a+b)/2/n)+.5)/2)
    return out
assert curve(dict(a=3,b=2,c=1))==dict(a=(1,False,5),b=(2,False,3),c=(3,False,.5)) and curve(dict(a=2,b=2,c=1,d=0))['a']==curve(dict(a=2,b=2,c=1,d=0))['b']==(1,True,4.5)
CURVED=' The stars go by place alone: first gets five, last gets half a star, and the others are spread evenly in between. Anyone level shares.'
@lru_cache(None)
def ratings():
    """[(key, name, question, what the figure is, what the ? says, {manager: figure}, how to write it, what a manager with no rating is told, what they all have in common)]"""
    T=trading(); now=lambda X:{m:round(v,6) for m,v in X.items() if m in league.CURRENT}
    return [
     ('preseason','Preseason','How good was the squad when the season began?','Points from the best line-up in the manager’s Week 1 squad every week: per cent above or below the average squad','Take each squad as it stood in Week 1, kept players included, and put out the best line-up it had in every week of the regular season, as if nobody had made a move after that. It is compared with the average squad of that season, and the manager’s figure is the average of all seasons played since 2018. It starts from Week 1 and not from the draft because some managers sign a kicker or a defence afterwards.',now(against(preseason(),True)),lambda m,v:plus(v),lambda m:'Not rated yet','Not rated yet'),
     ('gameday','Gameday','Did the manager start the right players?','Out of every 100 points the squad could have scored, how many more or fewer the manager got than average','Suppose the best line-up a manager could have picked one week would have scored 150 points, and the one actually picked scored 135. That is 90 of every 100 points on offer. This is worked out over each regular season and compared with the league’s average for that season, so that no season counts for more because it was easier. The manager’s figure is the average of all seasons played since 2018.',now(against(gameday())),lambda m,v:plus(v),lambda m:'Not rated yet','Not rated yet'),
     ('waivers','Waivers','Did the manager’s pick-ups deliver?','Of all the games the manager’s pick-ups started, the share in which they beat the typical starter at their position','Every week that a player signed from waivers or as a free agent was in the manager’s starting line-up counts, for as long as he was kept, in the regular season since 2018. Players signed before Week 1 do not count here: they are part of Preseason. It is a hit if the player scored more than the median of all the other starters at his position in the league that week. A pick-up who was never started counts for nothing either way.',now(waivers()),lambda m,v:f'{v:.1f}%',lambda m:'Not rated yet','Not rated yet'),
     ('trading','Trading','Was the manager better off for the trades?','A trade is rated by simulating what would have happened if it did not take place at all. The figure is good trades less bad trades, per season in the league.',f'For every week after a trade, take the line-up the manager really set, take out the players who came in, and put back the ones who were given up. The difference in points is what the trade did. {WORDS[BETTER].capitalize()} points a week better is a good trade, {WORDS[BETTER]} worse is a bad one, and anything in between is neutral. Each side is judged on its own team, so both can win a trade, or both can lose it. A player who was given up only goes back in if he was forecast to do better than whoever else could play. Any gap is filled from the bench, or by a typical free agent. A traded draft pick counts as the player it became. Nobody is rated until he has made {WORDS[FEWEST]} trades. All trades since 2018 with a player or a pick on both sides.',now({m:(g-b)/n for m,(g,b,n) in T.items()}),lambda m,v:f'{T[m][0]} good, {T[m][1]} bad in {T[m][2]} season{"s"*(T[m][2]!=1)}',lambda m:f'Only {dealt(m)} trade{"s"*(dealt(m)!=1)}' if dealt(m) else 'No trades yet',f'Fewer than {WORDS[FEWEST]} trades')]
_p=''.join(('L' if k else 'M')+f'{10+21.5*i+r*math.cos(a):.1f} {10.6+r*math.sin(a):.1f}'+('z' if k==9 else '') for i in range(5) for k in range(10) for r,a in [(4 if k%2 else 9.4,math.pi*(k/5-.5))])
DEFS=f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><path id="stars5" d="{_p}"/></svg>'   # five stars in a row, once on each page that shows any
def stars(n):
    w=math.floor(n)*21.5+(10 if n%1 else 0)
    return f'<span class="st" role="img" aria-label="{n:g} out of 5 stars"><svg viewBox="-1 0 108 20"><svg x="-1" width="{w+1:g}" height="20" viewBox="-1 0 {w+1:g} 20"><use href="#stars5" class="f"/></svg><use href="#stars5" class="e"/></svg></span>'
def card(m):
    """The four lines under a manager's name."""
    out=''
    for k,n,*_,X,_,none,_ in ratings(): out+=f'<a href="history-ratings.html#/rating/{k}/{quote(m)}"><span>{n}</span><i></i>{stars(curve(X)[m][2]) if m in X else f"<em>{none(m)}</em>"}</a>'
    return f'<div class="rate">{out}</div>'
def script():
    """ratings.js, for the Ratings page."""
    R=[]
    for k,n,q,unit,tip,X,say,_,none in ratings():
        C=curve(X); R.append(dict(key=k,name=n,ask=q,unit=unit,tip=tip+CURVED,none=none,rows=[dict(m=m,v=X[m],say=say(m,X[m]),place=C[m][0],stars=stars(C[m][2])) for m in sorted(X,key=lambda m:(-X[m],m))],out=sorted(set(league.CURRENT)-set(X))))
    cur=lambda L:[{k:round(v,2) if isinstance(v,float) else v for k,v in r.items()} for r in L if r['m'] in league.CURRENT]
    return 'export default '+json.dumps(dict(better=BETTER,ratings=R,preseason=cur(preseason()),gameday=cur(gameday()),waivers=cur(pickups()),trading=[t for t in trades() if t['m'] in league.CURRENT]),ensure_ascii=False,separators=(',',':'))+'\n'
if __name__=='__main__':
    for k,n,q,unit,tip,X,say,_,none in ratings():
        print(f'\n{n}: {unit}'); C=curve(X)
        for m in sorted(X,key=lambda m:-X[m]): print(f'  {C[m][0]:2}  {m:8} {C[m][2]:3g}  {say(m,X[m])}')
