"""The statuettes in the Trophy hall: consolation prizes of which there is one each, or a copy each if it is a tie. They stand on the floor of the room of whoever holds them.

    python3 tools/statues.py                  who has what, and who is closest

They go on the modern era, since 2020, when the league went to ten teams, except that the two trades go back to 2018, the first season with line-ups on record. The worst draft starts in 2022, when the draft got its 19 rounds, and puts every season's teams into today's line-up, superflex included. The spreadsheet and the ghost cannot win one.
The statuettes are drawn in tools/statues.js, one for everybody, so when one changes hands it moves to the other room by itself.
The Calvin Johnson Award for Almost Winning stands on the floor with them, but it is kept for good, so it is worked out in trophies.py (FLOOR).
Each award is (key, name, what the ? says, how it is won, its table). A row is (figure to compare, manager, what the table says, what the tooltip says). The first row is the winner's.
"""
import os,re,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'db'))
import league
from collections import Counter,defaultdict
from functools import lru_cache
from urllib.parse import quote
from trophies import names,show,FLOOR
MODERN=2020; NOBODY={'Spreadsheet','Ghost'}
assert MODERN==next(y for y in league.YEARS if len(league.table(y))==10)
E=[y for y in league.YEARS if y>=MODERN]; ALL=[y for y in league.YEARS if y>=2018]
who=lambda y:[t['manager'] for t in league.table(y) if t['manager'] not in NOBODY]
over=lambda y:league.finished_table(y)
word=lambda n:['no','one','two','three','four','five','six','seven','eight','nine','ten'][n] if n<11 else str(n)
times=lambda n:{1:'once',2:'twice'}.get(n) or f'{word(n)} times'
apos=lambda s:s.replace("'",'’')
def years(L): L=[str(x) for x in L]; return L[0] if len(L)==1 else ', '.join(L[:-1])+' and '+L[-1]
def game(y,w,m,t): return f'<<{t}|{y},{w},{m}>>'
def ident(i): p=league.PLAYER[i]; return apos(p['name'])+(' defence' if p['position']=='DEF' else '')
def signed(x): return ('−' if x<0 else '+')+f'{abs(x):.2f}'
@lru_cache(None)
def played(y):
    """Every line-up in a finished game: {(week, manager): [starters]}."""
    G={(g['week'],m) for g in league.games(y) for m in(g['a'],g['b'])}; D=defaultdict(list)
    for r in league.R('lineups',y):
        if r['slot']!='BN' and (r['week'],r['manager']) in G and r['week']<=league.finished(y): D[r['week'],r['manager']].append(r)
    return D
@lru_cache(None)
def scoring(y): return {r['key']:float(r['value']) for r in league.R('settings',y) if r['section']=='scoring'}
def worth(y,stats):
    """What a line of statistics is worth with the scoring of that season."""
    S=scoring(y); return sum(S[k]*float(v) for k,v in(x.rsplit(':',1) for x in stats.split()) if k in S)
@lru_cache(None)
def week(y,w,table):
    D={r['player']:worth(y,r['stats']) for r in league.R(table,y,w)}
    if table=='stats': D.update({r['player']:r['points'] for r in league.R('lineups',y) if r['week']==w and r['player'] and r['points'] is not None})   # what he officially scored, if he was in a team
    return D
def middle():
    """Finished outside the top four and the bottom four."""
    D={m:[y for y in E if over(y) and m in who(y) and 4<league.rank(y,m)<=len(league.table(y))-4] for m in {m for y in E for m in who(y)}}
    return [(len(v),m,[times(len(v)).capitalize() if v else 'Never',years(v) if v else '–'],f'{show(m)} has finished fifth or sixth {times(len(v))}: {years(v)}.' if v else '',times(len(v))) for m,v in D.items()]
def miser():
    D=defaultdict(dict)
    for y in E:
        if over(y):
            for m in who(y): D[m][y]=league.spent(y,m)
    return [(-sum(v.values())/len(v),m,[f'${sum(v.values())/len(v):.2f}',f'${sum(v.values()):.0f}',str(len(v))],f'{show(m)} has spent ${sum(v.values()):.0f} of FAAB in {word(len(v))} seasons, an average of ${sum(v.values())/len(v):.2f} a season.',f'${sum(v.values())/len(v):.2f} a season') for m,v in D.items()]
EARLY=5
def chosen():
    """Starts by a player in seasons when he was not drafted in the first five rounds, or first of his position by the man who started him."""
    C=defaultdict(Counter)
    for y in E:
        P=sorted((r for r in league.R('draft_picks',y) if r['player']),key=lambda r:r['pick']); early={r['player'] for r in P if r['round']<=EARLY}; first={}
        for r in P: first.setdefault((r['manager'],league.PLAYER[r['player']]['position']),r['player'])
        for (w,m),L in played(y).items():
            if m in NOBODY: continue
            for r in L:
                if r['player'] and r['player'] not in early and first.get((m,league.PLAYER[r['player']]['position']))!=r['player']: C[m,r['player']][y]+=1
    return [(sum(c.values()),m,[ident(p),str(sum(c.values())),years(sorted(c))],f'{show(m)} has started {ident(p)} {sum(c.values())} times: {years(f"{n} in {y}" for y,n in sorted(c.items()))}.',f'with {ident(p)}, {sum(c.values())} starts') for (m,p),c in C.items()]
def outlaws():
    """Line-ups with an empty slot or a starter who did not play."""
    out=[]
    for y in E:
        D=defaultdict(list)
        for w,m in sorted(played(y)):
            if m not in NOBODY and league.did_not_play(y,w,m): D[m].append(w)
        for m,W in D.items():
            run=W==list(range(W[0],W[-1]+1)) and len(W)>2; said=f'every week from {game(y,W[0],m,W[0])} to {game(y,W[-1],m,W[-1])}' if run else years(game(y,w,m,w) for w in W)
            out.append((len(W),m,[str(y),str(len(W)),said[:1].upper()+said[1:]],f'{show(m)} fielded {word(len(W))} illegal line-ups in {y}'+(f', one every week from week {W[0]} to week {W[-1]}.' if run else '.'),f'{word(len(W))} in {y}'))
    return out
def flaky():
    """What his starters scored against Sleeper's forecast, for every starter it had one for."""
    D=defaultdict(list)
    for y in E:
        for (w,m),L in played(y).items():
            F=week(y,w,'projections'); D[m].append(sum((r['points'] or 0)-F[r['player']] for r in L if r['player'] in F))
    return [(-sum(v)/len(v),m,[signed(sum(v)/len(v)),str(len(v))],f'{show(m)}’s starters have scored {abs(sum(v)/len(v)):.2f} points per game {"less" if sum(v)<0 else "more"} than forecast, over {len(v)} games.',f'{abs(sum(v)/len(v)):.2f} points per game {"less" if sum(v)<0 else "more"} than forecast') for m,v in D.items() if m not in NOBODY]
def dud():
    return [(-r['points'],m,[('The ' if league.PLAYER[r['player']]['position']=='DEF' else '')+ident(r['player']),signed(r['points']),f'{game(y,w,m,f"Week {w}")} of {y}'],f'{show(m)} started {"the " if league.PLAYER[r["player"]]["position"]=="DEF" else ""}{ident(r["player"])} in week {w} of {y} and got −{-r["points"]:.2f} points.',f'−{-r["points"]:.2f} points from {"the " if league.PLAYER[r["player"]]["position"]=="DEF" else ""}{ident(r["player"])}') for y in E for (w,m),L in played(y).items() if m not in NOBODY for r in L if r['player'] and (r['points'] or 0)<0]
def inches():
    D=defaultdict(list)
    for y in E:
        for g in league.games(y):
            d=round(g['a_points']-g['b_points'],2)
            if 0<abs(d)<1: m=g['b'] if d>0 else g['a']; D[m].append((y,g['week'],abs(d)))
    return [(len(v),m,[str(len(v)),', '.join(f'{game(y,w,m,f"by {d:.2f} points")} in {y}' for y,w,d in v)],f'{show(m)} has lost {word(len(v))} games by less than a point.',word(len(v))) for m,v in D.items() if m not in NOBODY]
@lru_cache(None)
def drafts(today=False):
    """The best line-up each drafted team could have put out in every week of the regular season, with nobody added, dropped or traded: [(points per game, season, manager, points in all)]. A slot is left empty if everyone who could fill it scored less than nothing. The slots are that season's, or today's for every season."""
    out=[]
    for y in E:   # the fewer the teams, the better each one is, so the smaller leagues before 2020 do not count
        if not over(y): continue
        T=defaultdict(list)
        for r in league.R('draft_picks',y): T[r['manager']].append(r['player'])
        n=lambda k:int(league.rule(league.YEARS[-1] if today else y,'slots_'+k,'draft'))
        for m,L in T.items():
            if m in NOBODY: continue
            t=0
            for w in range(1,league.SEASON[y]['regular_weeks']+1):
                P=week(y,w,'stats'); pool=sorted(((P.get(p,0),league.PLAYER[p]['position']) for p in L if p),reverse=True)
                for k,ok in(('qb',{'QB'}),('rb',{'RB'}),('wr',{'WR'}),('te',{'TE'}),('k',{'K'}),('def',{'DEF'}),('flex',{'RB','WR','TE'}),('super_flex',{'QB','RB','WR','TE'})):
                    for x in [x for x in pool if x[1] in ok and x[0]>0][:n(k)]: t+=x[0]; pool.remove(x)
            out.append((t/league.SEASON[y]['regular_weeks'],y,m,round(t,2)))
    return out
def dealer(sign):
    """Accepted trades per season, for players, picks or FAAB."""
    def f():
        D=defaultdict(dict)
        for y in E:
            if over(y):
                deal={t['tx']:set() for t in league.R('transactions',y) if t['type']=='trade' and t['status']=='complete'}
                for f,K in(('transaction_moves',('manager',)),('transaction_picks',('from','to')),('transaction_budget',('from','to'))):
                    for x in league.R(f,y):
                        if x['tx'] in deal: deal[x['tx']]|={x[k] for k in K if x[k]}
                C=Counter(m for M in deal.values() for m in M)
                for m in who(y): D[m][y]=C[m]
        return [(sign*sum(v.values())/len(v),m,[f'{sum(v.values())/len(v):.2f}',str(sum(v.values())),str(len(v))],f'{show(m)} has not made a trade in {word(len(v))} seasons.' if not sum(v.values()) else f'{show(m)} has made {word(sum(v.values()))} trade{"s"*(sum(v.values())!=1)} in {word(len(v))} seasons, an average of {sum(v.values())/len(v):.2f} a season.',f'{sum(v.values())/len(v):.2f} a season') for m,v in D.items()]
    return f
def rounds(y): return max(r['round'] for r in league.R('draft_picks',y))
LONG=[y for y in E if rounds(y)==rounds(league.YEARS[-1])]   # the seasons whose draft was as long as today's
def draft(y,m,words): return f'<a href="history-drafts.html#/draft/{y}/{quote(m)}">{words}</a>'   # his picks that season, under History
def drafted(sign,today=False):
    def f(): return [(sign*g,m,[draft(y,m,y),f'{g:.1f}',f'{t:,.2f}',league.record(y,m)],f'{show(m)}’s draft of {y} would have scored {g:.1f} points per game in the regular season with the best line-up every week.',f'{g:.1f} points per game in {y}') for g,y,m,t in drafts(today) if not today or y in LONG]
    return f
@lru_cache(None)
def trades():
    """Every trade with a player on both sides, and what each side's new players scored as starters for him in the rest of that season: [(season, week, {manager: ([players], points)})]."""
    out=[]
    for y in ALL:
        if not over(y): continue
        for t in league.R('transactions',y):
            if t['type']!='trade' or t['status']!='complete': continue
            G=defaultdict(list)
            for x in league.R('transaction_moves',y):
                if x['tx']==t['tx'] and x['action']=='add': G[x['manager']].append(x['player'])
            if len(G)==2: out.append((y,t['week'],{m:([ident(p) for p in L],round(sum(r['points'] or 0 for (w,o),S in played(y).items() if o==m and w>=t['week'] for r in S if r['player'] in L),2)) for m,L in G.items()}))
    return out
def dealt(sign):
    def f():
        out=[]
        for y,w,D in trades():
            for m in D:
                o=next(x for x in D if x!=m); (A,a),(B,b)=D[m],D[o]; d=round(a-b,2)
                if m in NOBODY or d*sign<=0: continue
                got=lambda L,p:f'{years(L)} ({p:.2f} points)'
                out.append((d*sign,m,[f'{y}: {got(A,a)} from {show(o)} for {got(B,b)}',f'{abs(d):.2f}'],f'{show(m)} got {years(A)} from {show(o)} for {years(B)} in {y}. Over the rest of that season it {"was worth" if sign>0 else "cost him"} {abs(d):.2f} points{" to him" if sign>0 else ""}.',f'{years(A)} for {years(B)} in {y}, {abs(d):.2f} points {"better" if sign>0 else "worse"} off'))
        return out
    return f
SINCE={   # the first season each one counts, and why. It is in the window, after how it is won
 'avp':(2020,', the first season with ten teams. Until then there were eight at most, so nobody could finish outside both the top four and the bottom four.'),
 'havisham':(2020,', the first season with ten teams. In a smaller league more good players are left over, so there is less need to bid.'),
 'chains':(2020,', the first season with ten teams. Counting defeats from the smaller leagues would give the older members a head start.'),
 'choose':(2020,f', the first season with ten teams. In a smaller league fewer players go in the first {word(EARLY)} rounds, so better ones would qualify.'),
 'center':(2020,', the first season with ten teams. In a smaller league more good players are left over, so it is easier to fill a gap.'),
 'flake':(2020,', the first season with ten teams. In a smaller league everyone has better players to start, so the averages would not compare.'),
 'sucks':(2020,', the first season with ten teams. In a smaller league everyone has better players to start.'),
 'chosen':(2020,', the first season with ten teams. In a smaller league everyone gets more of the good players, so every draft looks better.'),
 'adult':(2022,f', when the draft went from {rounds(LONG[0]-1)} rounds to {rounds(LONG[0])}. A shorter draft leaves a team with fewer players to choose from, so it would look worse than it was.'),
 'deal':(2018,', the league’s first season on Sleeper. ESPN deleted the seasons before that, so their trades are lost.'),
 'refund':(2018,', the league’s first season on Sleeper. ESPN deleted the seasons before that, so their trades are lost.'),
 'prime':(2020,', the first season with ten teams. In a smaller league there are fewer people to trade with.'),
 'trader':(2020,', the first season with ten teams. In a smaller league there are fewer people to trade with.'),
}
assert all(y=={'adult':LONG[0],'deal':ALL[0],'refund':ALL[0]}.get(k,E[0]) for k,(y,_) in SINCE.items()),'SINCE gives the wrong first season'
def since(k): return f'It counts from {SINCE[k][0]}{SINCE[k][1]}'
STATUES=[
 ('avp','AVP','A season counts once its regular season is over.','Average Valuable Player. It goes to the manager who has finished outside the top four and the bottom four the most times. He is never good enough for the playoffs and never bad enough to be remembered.',middle,['Manager','Fifth or sixth','Seasons']),
 ('havisham','Miss Havisham','Winning bids only. Losing a bid costs nothing. A season counts once its regular season is over.','It goes to the manager who has spent the least FAAB per season. Every season starts with $100, and it cannot be taken into the next.',miser,['Manager','Per season','In all','Seasons']),
 ('chains','Bring the Chains Out','Consolation games are included. A tie does not count.','It goes to the manager who has lost the most games by less than a point. That close, somebody ought to measure it.',inches,['Manager','Defeats','Games']),
 ('choose','I choose you!','Playoffs and consolation games are included.',f'It goes to the manager and player with the most starts together. Like Pikachu, the player cannot have been the manager’s first choice, but he has to have been a reliable starter nonetheless.|So a season does not count if anyone drafted him in the first {word(EARLY)} rounds, or if he was the first player his manager drafted at his position.',chosen,['Manager','Player','Starts','Seasons']),
 ('center','Everyone but the center','Playoffs and consolation games are included. A starter who was left out late counts too, because the records do not say when it was announced.','It goes to the manager who has fielded the most illegal line-ups in one season. The Cuntstitution calls a line-up illegal if it has an empty slot or an inactive player in it, and three in a season can get a man thrown out. This one is an outlaw.',outlaws,['Manager','Season','Illegal','Weeks']),
 ('flake','Cadbury’s Flake Award','Sleeper’s forecasts, with the league’s own scoring. A starter with no forecast is left out.','It goes to the manager whose starters have done the worst, on average, against what they were forecast to score.',flaky,['Manager','Points per game against forecast','Games']),
 ('sucks','This Guy Sucks!','Finished games only. Defences count.','It goes to whoever started the lowest-scoring starter of all.',dud,['Manager','Starter','Points','When']),
 ('chosen','The Chosen One','Players who were kept are included. The points of a player who was in nobody’s team are worked out from his NFL statistics.','It goes to the best draft.|Take the team as it was drafted, with nobody added, dropped or traded, and put out the highest-scoring line-up it could have had in every week of the regular season. Then work out the points per game.',drafted(1),['Manager','Season','Points per game','In all','Record']),
 ('adult','Ask an adult to help you','Every team is put into today’s line-up. Before 2025 there were two quarterbacks and no superflex. Players who were kept are included. The points of a player who was in nobody’s team are worked out from his NFL statistics.','It goes to the worst draft. Neil Buchanan said it on Art Attack whenever the scissors came out, and this manager should not be left alone with a draft either.|Take the team as it was drafted, with nobody added, dropped or traded, and put out the highest-scoring line-up it could have had in every week of the regular season, by today’s rules, superflex included. Then work out the points per game.',drafted(-1,True),['Manager','Season','Points per game','In all','Record']),
 ('deal','Art of the Deal','Trades with a player on both sides only. Points are what each man scored as a starter for his new manager in the rest of that season. Keeping him for the next one does not count.','It goes to the best trade ever: the one where the players who came in outscored the players who went out by the most.',dealt(1),['Manager','Trade','Better off by']),
 ('refund','I demand a refund!','Trades with a player on both sides only. Points are what each man scored as a starter for his new manager in the rest of that season. Keeping him for the next one does not count.','It goes to the worst trade ever: the one where the players who went out outscored the players who came in by the most.',dealt(-1),['Manager','Trade','Worse off by']),
 ('prime','Prime Directive','Accepted trades, whether for players, picks or FAAB. A season counts once its regular season is over.','It goes to the manager who has made the fewest trades per season. The Prime Directive forbids Starfleet from interfering with less advanced species.',dealer(-1),['Manager','Per season','Trades','Seasons']),
 ('trader','Rule of Acquisition no. 21','Accepted trades, whether for players, picks or FAAB. A season counts once its regular season is over.','It goes to the manager who has made the most trades per season. The Ferengi live by the Rules of Acquisition. The 21st is “Never place friendship above profit.”',dealer(1),['Manager','Per season','Trades','Seasons']),
]
@lru_cache(None)
def rows(k):
    """Everyone in the running, best first."""
    return sorted(next(a[4] for a in STATUES if a[0]==k)(),key=lambda r:(-round(r[0],6),str(r[2]),r[1]))   # the name last, so that a tie comes out the same way every time
HALF={k:int(v) for k,v in re.findall(r'(\w+): (\d+)',re.search(r'const HALF = \{(.*?)\}',open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'statues.js')).read())[1])}   # half the width of each, as drawn
def picture(k,i): return f'{k}-{i}'
assert set(HALF)=={a[0] for a in STATUES}|FLOOR and set(SINCE)=={a[0] for a in STATUES},'tools/statues.js and STATUES or SINCE do not have the same statuettes'
def holders(k): R=rows(k); return list(dict.fromkeys(r[1] for r in R if round(r[0],6)==round(R[0][0],6)))
def closest(k):
    """The next best manager who does not have it, and anyone level with him."""
    H=holders(k); R=[r for r in rows(k) if r[1] not in H]; T=list({r[1]:r for r in R if round(r[0],6)==round(R[0][0],6)}.values()); return f'Closest: {names([r[1] for r in T])}{" " if T[0][4].startswith("with ") else ", "}{T[0][4]}{" each" if len(T)>1 else ""}.'
def story(k,m): r=next(r for r in rows(k) if r[1]==m); o=[x for x in holders(k) if x!=m]; s=r[3]+(f' Shared with {names(o)}.' if o else ''); return s[:1].upper()+s[1:]
def of(m): return [(k,n,story(k,m)) for k,n,*_ in STATUES if m in holders(k)]
def tooltip(k,m): n=next(a[1] for a in STATUES if a[0]==k); return f'{n}{"" if n[-1] in "!." else "."} {story(k,m)}\n{closest(k)}'
if __name__=='__main__':
    for k,n,*_ in STATUES: print(f'\n{n}: {names(holders(k))}'); [print('  ',story(k,m)) for m in holders(k)]; print('  ',closest(k))
