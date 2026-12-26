"""What a look-ahead is written from.

    python3 tools/fights.py 2026 4               the briefing: the table, what each game is worth, and the history between each pair
    python3 tools/fights.py 2026 4 --rewind DIR  a copy of the database in DIR as it stood before week 4, to test the writing on an old week.
                                                 Put LOEC_DATA=DIR in front of a command to use it.
"""
import os,random,sys
from collections import Counter
from itertools import combinations,product
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'db')]
CLOSE=3   # with this many weeks left, look at the final table. Before that, at the table after this week
nth=lambda n:f"{n}{'th' if 10<n%100<14 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th')}"
def stakes(y,w):
    """What each game of a regular-season week could do.

    now: each manager's place. ways: the best and worst place for a loss and for a win, [[lose best, lose worst], [win best, win worst]], with
    everything else going for or against him. final: True if those are final places, False if they are places after this week. chance: how often
    he makes the playoffs if he loses and if he wins, with every other game a coin toss. worth: how much each game moves those chances."""
    import league as l
    last=l.SEASON[y]['regular_weeks']; top=l.SEASON[y]['playoff_teams']; before=w-1
    if not before: return dict(now={m:l.rank(y-1,m) for m in l.managers(y) if l.played_in(y-1,m)},ways={},final=False,swing=0,chance={},worth={},top=top)
    T=l.table_after(y,before); M=[m for m,_,_ in T]; W0={m:a for m,a,_ in T}; P={m:l.points_after(y,before,m) for m in M}; final=last-before<=CLOSE
    pts={(g['week'],g[k]):g[k+'_points'] for g in l.games(y,'regular') if g['week']<w for k in 'ab'}; left=[(g['week'],g['a'],g['b']) for g in l.R('games',y) if w<=g['week']<=last]
    n=min(last-before if final else 1,before); swing=max(abs(sum(pts[s+i,a]-pts[s+i,b] for i in range(n))) for s in range(1,before-n+2) for a,b in combinations(M,2))
    ways={m:[[99,0],[99,0]] for m in M}; L=[g for g in left if final or g[0]==w]
    for r in product((0,1),repeat=len(L)):
        v=dict(W0); me={}
        for (k,a,b),x in zip(L,r):
            v[a if x else b]+=1
            if k==w: me[a]=x; me[b]=1-x
        for m in M:
            q=ways[m][me[m]]; lo=hi=1
            for o in M:
                if o==m: continue
                if v[o]>v[m]: lo+=1; hi+=1
                elif v[o]==v[m]: lo+=P[o]-P[m]>swing; hi+=P[m]-P[o]<=swing
            q[0]=min(q[0],lo); q[1]=max(q[1],hi)
    sd=(sum((p-sum(pts.values())/len(pts))**2 for p in pts.values())/len(pts))**.5; rng=random.Random(y*100+w); hit={(m,x):[0,0] for m in M for x in(0,1)}
    for _ in range(20000):
        v=dict(W0); me={}
        for k,a,b in left:
            x=rng.random()<.5; v[a if x else b]+=1
            if k==w: me[a]=int(x); me[b]=int(not x)
        z=(last-before)**.5*sd; inn=set(sorted(M,key=lambda m:(-v[m],-(P[m]+rng.gauss(0,z))))[:top])
        for m in M: h=hit[m,me[m]]; h[0]+=m in inn; h[1]+=1
    ch={m:[hit[m,x][0]/hit[m,x][1] for x in(0,1)] for m in M}
    return dict(now={m:i+1 for i,m in enumerate(M)},ways=ways,final=final,swing=swing,chance=ch,top=top,worth={(a,b):sum(ch[m][1]-ch[m][0] for m in(a,b)) for k,a,b in left if k==w})
def race(l,y):
    top=max(len([z for z in l.titles(m) if z<y]) for m in l.MANAGER); L=[m for m in l.managers(y) if len([z for z in l.titles(m) if z<y])==top]
    print(f'\nTHE RACE FOR TITLE NUMBER {top+1}: {", ".join(L)} have {top} each. Finals they lost after that: '+(', '.join(f'{m} to {l.champion(z)} in {z}' for m in L for z in l.lost_finals(m) if sum(t<z for t in l.titles(m))==top) or 'none'))
def brief(y,w):
    import league as l
    import commentary as c
    G=[g for g in l.R('games',y) if g['week']==w]; last=l.SEASON[y]['regular_weeks']; po=w>last; before=min(w-1,last)
    if not G: sys.exit(f'The games of week {w} are not known yet')
    S=dict(now={m:l.rank_after(y,last,m) for m in l.managers(y)},ways={},worth={},top=l.SEASON[y]['playoff_teams'],final=True) if po else stakes(y,w)
    ran=lambda m:[k for k in range(1,w) if any(g['week']==k and m in(g['a'],g['b']) for g in l.games(y))]; rec=lambda m:l.record_after(y,before,m) if before else 'not played'
    done=[z for z in l.YEARS if z<y and l.whole(z) and z>=2018]; semi=lambda z:{m for g in l.games(z,'semi') for m in(g['a'],g['b'])}
    if po: print(f'WEEK {w} OF {y}, {c.weekend(y,w)}. The playoffs. '+', '.join(f'{g["a"]} v {g["b"]}: {g["stage"]}' for g in G)+'\nRecords are from the regular season')
    else: print(f'WEEK {w} OF {y}, {c.weekend(y,w)}. {l.SEASON[y]["regular_weeks"]-before} regular weeks left, this one included. The top {S["top"]} make the playoffs.')
    if not po: print('Playoff chances treat every game left as the toss of a coin, so they show what a game is worth and not who is better.'+(' This early they hardly differ: choose by the story.' if last-before>8 else ''))
    if not po: print('Places below are',"final places" if S['final'] else 'places in the table after this week','\n')
    if before:
        print('TABLE'); [print(f'{i+1:3} {m:8} {a}–{b}  {l.points_after(y,before,m):8.2f} points') for i,(m,a,b) in enumerate(l.table_after(y,before))]
        print('\nHOW TEAMS WITH EACH RECORD HAVE DONE SINCE 2018')
        for r in sorted({rec(m) for m in S['now']},reverse=True):
            L=[(z,m) for z in done for m in l.managers(z) if l.record_after(z,before,m)==r]
            if L: print(f'  {r}: {len(L)} teams, {sum(m in semi(z) for z,m in L)} made the playoffs{': '+', '.join(f'{m} in {z}' for z,m in L if m in semi(z)) if 0<sum(m in semi(z) for z,m in L)<5 else ''}, titles: {[(m,z) for z,m in L if l.champion(z)==m] or "none"}; missed: {[(m,z) for z,m in L if m not in semi(z)] if len(L)<13 else "many"}')
        print('\nCHAMPIONS THE SEASON AFTER, AT THIS POINT: '+', '.join(f'{l.champion(z-1)} {l.record_after(z,before,l.champion(z-1))} in {z}, finished {nth(l.rank(z,l.champion(z-1)))}' for z in done if l.played_in(z,l.champion(z-1))))
        nx=[(x,before+1-x) for x in(before+1,0)]
        for x,q in nx:
            L=[(z,m) for z in done for m in l.managers(z) if l.record_after(z,w,m)==f'{x}–{q}'] if not po else []
            if L and any(rec(m) in(f'{before}–0',f'0–{before}') for m in S['now']): print(f'  after this week, {x}–{q}: {len(L)} teams before, {sum(m in semi(z) for z,m in L)} made the playoffs')
        tot=Counter(); who={}
        for k in range(1,w):
            for m in S['now']:
                for r in l.lineup(y,k,m):
                    if r['player']: tot[r['player']]+=r['points'] or 0; who[r['player']]=m
        print('\nTOP-SCORING PLAYERS THIS SEASON: '+', '.join(f'{l.name(p)} ({who[p]})' for p,_ in tot.most_common(8)))
    if po or last-before<=CLOSE+1: race(l,y)   # who could win the title is a story only when the playoffs are in sight
    P={m:max((z for z in done if m in semi(z)),default=None) for m in l.managers(y)}; print('LAST IN THE PLAYOFFS: '+', '.join(f'{m} {z or "never since 2018"}' for m,z in sorted(P.items(),key=lambda x:x[1] or 0)))
    ids=lambda z,m,k:{r['player'] for r in l.lineup(z,k,m) if r['player']}
    for g in sorted(G,key=lambda g:-S['worth'].get((g['a'],g['b']),0)):
        a,b=g['a'],g['b']; print(f'\n{"="*6} {a} v {b}'+(f', {g["stage"]}' if po else f'   worth {S["worth"][a,b]*100:.0f} points of playoff chance' if before else ''))
        for m,o in((a,b),(b,a)):
            print(f'  {m}: {nth(S["now"][m]) if m in S["now"] else "new"}, {rec(m)}'+(f'. Win: {nth(S["ways"][m][1][0])} to {nth(S["ways"][m][1][1])}, playoffs {S["chance"][m][1]:.0%}. Lose: {nth(S["ways"][m][0][0])} to {nth(S["ways"][m][0][1])}, playoffs {S["chance"][m][0]:.0%}' if before and not po else ''))
            print(f'    this season: '+', '.join(('beat ' if l.won(y,k,m) else 'lost to ')+f'{l.against(y,k,m)} (now {rec(l.against(y,k,m))})' for k in ran(m))+(f'. Last {rec(m)} at this point: {(lambda z:f"{z}, when he finished {nth(l.rank(z,m))}"+(" and won the title" if l.champion(z)==m else f" and lost the final to {l.champion(z)}" if z in l.lost_finals(m) else "") if z else f"never since {max(2018,min(l.seasons_of(m)))}")(max((z for z in done if l.played_in(z,m) and l.record_after(z,before,m)==rec(m)),default=0))}') if before else '    first game of the season')
            z=[z for z in l.seasons_of(m) if z<y]; into=[k for k in z if k>=2018 and m in semi(k)]
            print(f'    titles {l.titles(m)}, lost finals {l.lost_finals(m)}, playoffs since 2018 {into}, finished '+', '.join(f'{nth(l.rank(k,m))} in {k}' for k in z[-3:]))
            if before:
                use=Counter(); tot=Counter()
                for k in range(1,w):
                    for r in l.lineup(y,k,m):
                        if r['slot']!='BN' and r['player']: use[r['player']]+=1; tot[r['player']]+=r['points'] or 0
                keep=ids(y,m,w-1); star=sorted((p for p in use if p in keep and use[p]*2>=before),key=lambda p:-tot[p]/use[p])[:3]
                print('    carried by '+', '.join(f'{l.name(p)} ({l.PLAYER[p]["position"]}, {tot[p]/use[p]:.1f} a start, {use[p]} starts)' for p in star))
                was=[l.name(p) for p in keep if any(p in ids(y,o,k) for k in range(1,w-1))]; ex=[l.name(p) for p in keep if y-1 in l.seasons_of(o) and p in ids(y-1,o,l.finished(y-1))]
                if was: print(f'    had been on {o}’s team this season: {", ".join(was)}')
                if ex: print(f'    were on {o}’s team at the end of {y-1}: '+', '.join(f'{n} (round {l.draft_round(y,n)} pick of {l.drafted_by(y,n)})' if l.pick(y,n) else n for n in ex))
        V=[m for m in l.series(a,b) if (m[0],m[1])<(y,w)]; big=[m for m in V if m[3]!='regular']
        print(f'  series: {a} {sum(m[2]==a for m in V)}, {b} {sum(m[2]==b for m in V)}. '+' '.join(f'{m[0]}w{m[1]}:{m[2]}' for m in V))
        if V:
            n=next((i for i,m in enumerate(reversed(V)) if m[2]!=V[-1][2]),len(V)); print(f'  {V[-1][2]} has won the last {n}. Last met: week {V[-1][1]} of {V[-1][0]}, {V[-1][3]}')
            if V[-1][3]=='toilet final' and V[-1][0]==y-1: f=[r for r in l.R('draft_picks',y) if r['pick']==1]; print(f'    that decided the first pick of the {y} draft: '+(f'{f[0]["manager"]} took {l.name(f[0]["player"])}' if f else 'not known'))
        if big: print('  beyond the regular season: '+', '.join(f'{m[2]} won the {m[0]} {m[3]}' for m in big))
        for z in l.YEARS:
            for t in l.player_trades(z):
                if {o for _,o in t['adds']}|{o for _,o in t['drops']}=={a,b} and z<=y: print(f'  trade, {t["created"][:10]}: '+', '.join(f'{p} to {o}' for p,o in t['adds']))
def rewind(y,w,out):
    """Copy the database without anything that happened after the Tuesday before a week."""
    import datetime as dt,shutil,store
    src=store.DATA
    if os.path.exists(out): sys.exit(f'{out} already exists')
    N=store.read('nfl_games',y); day=(min(dt.date.fromisoformat(g['date']) for g in N if g['week']==w)-dt.timedelta(1)).isoformat()
    R=lambda t,k=None:store.read(t,y,k); keep={}; tx=[t for t in R('transactions') if t['created'][:10]<day]; ids={t['tx'] for t in tx}
    keep['transactions']=tx
    for t in('transaction_moves','transaction_picks'): keep[t]=[r for r in R(t) if r['tx'] in ids]
    for t in('scores','lineups','weekly_ranks','standings'): keep[t]=[r for r in R(t) if r['week']<w]
    last=next(s for s in store.read('seasons') if s['season']==y)
    keep['games']=[g if g['week']<w else dict(g,status='scheduled',a_points=None,b_points=None) for g in R('games') if g['week']<w or g['week']<=last['regular_weeks']]; keep['brackets']=[]
    C=Counter(); P=Counter(); A=Counter(); Z=Counter()
    for g in keep['games']:
        if g['week']<w:
            for m,p,q in((g['a'],g['a_points'],g['b_points']),(g['b'],g['b_points'],g['a_points'])): C[m]+=p>q; Z[m]+=p<q; P[m]+=p; A[m]+=q
    order=sorted(R('teams'),key=lambda r:(-C[r['manager']],-P[r['manager']])); keep['teams']=[dict(r,rank=i+1,wins=C[r['manager']],losses=Z[r['manager']],points_for=round(P[r['manager']],2),points_against=round(A[r['manager']],2),**{k:None for k in('sleeper_points_for','sleeper_points_against','max_points','waiver_position','budget_used')}) for i,r in enumerate(order)]
    nfl=[g if g['week']<w else dict(g,status='scheduled') for g in N]; seasons=[dict(s,status='live') if s['season']==y else s for s in store.read('seasons') if s['season']<=y]; champs=[x for x in store.read('champions') if x['season']<y]
    shutil.copytree(src,out); store.DATA=out
    for t,rows in keep.items():
        if os.path.exists(os.path.join(src,store.path(t,y))): store.write(t,rows,y)
    store.write('nfl_games',nfl,y); store.write('seasons',seasons); store.write('champions',champs)
    for k in store.weeks('stats',y):
        if k>=w: os.remove(os.path.join(out,store.path('stats',y,k)))
    for s in os.listdir(os.path.join(out,'seasons')):
        if int(s)>y: shutil.rmtree(os.path.join(out,'seasons',s))
    print(f'{out} is the database as it stood before {day}')
if __name__=='__main__':
    y,w=int(sys.argv[1]),int(sys.argv[2])
    if '--rewind' in sys.argv: rewind(y,w,sys.argv[sys.argv.index('--rewind')+1])
    else: brief(y,w)
