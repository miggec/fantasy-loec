"""Questions you can ask the database. Pages use these functions, and never carry a figure of their own.

Seasons are years, weeks are numbers, managers are first names and players are full names, as in "champion(2019)" or "pts(2020, 16, 'Andy Dalton')".
"""
import os,sys
from collections import defaultdict,Counter
from datetime import datetime
from functools import lru_cache
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import store
R=lru_cache(None)(store.read)
SEASON={r['season']:r for r in R('seasons')}; YEARS=sorted(SEASON); MANAGER={r['manager']:r for r in R('managers')}; CURRENT=[m for m,r in MANAGER.items() if r['current']]
PLAYER={r['player']:r for r in R('players')}; CHAMPION={r['season']:r for r in R('champions')}
PLAYED=('regular','semi','final','third')          # stages that count as proper games
def champion(y): return (CHAMPION.get(y) or {}).get('champion')
def toilet(y): return (CHAMPION.get(y) or {}).get('toilet_bowl')
def unsure(y): return CHAMPION[y]['src']=='member-unsure'   # we have been told who won, but it is not confirmed
def doubt(y): return any(b['src']=='member-unsure' for b in R('brackets',y))   # part of the bracket is not confirmed
def playoff(y): return [(b['a'],b['b'],b['advances'],b['place']) for b in R('brackets',y) if b['bracket']=='playoffs' and b['place']!=3]   # the semi-finals and the final
def placing(y,n): return next(((b['advances'],b['other']) for b in R('brackets',y) if b['place']==n and b['bracket']!='toilet bowl'),None)   # who won and lost the game for third or fifth place, for the years without scores
def beat(y,a,b): return any(win==a and {a,b}=={x,z} for x,z,win,_ in playoff(y))
def is_live(y): return SEASON[y]['status']=='live'
# ---- the table
@lru_cache(None)
def table(y): return sorted(R('teams',y),key=lambda r:r['rank'])
def team(y,m): return next((r for r in table(y) if r['manager']==m),None)
def played_in(y,m): return team(y,m) is not None
def rank(y,m): return team(y,m)['rank']
def wins(y,m): return team(y,m)['wins']
def losses(y,m): return team(y,m)['losses']
def record(y,m): t=team(y,m); return f"{t['wins']}–{t['losses']}"
def points_for(y,m): return team(y,m)['points_for']
def first(y): return table(y)[0]['manager']
def last(y): return table(y)[-1]['manager']
def with_record(y,r): return [t['manager'] for t in table(y) if record(y,t['manager'])==r]
def scoring_rank(y,m): return 1+sum(t['points_for']>points_for(y,m) for t in table(y))
# ---- games and scores
COUNT_PLAYED=set()   # (season, week) that is over but that Sleeper has not called final yet. Only tools/commentary.py sets this
@lru_cache(None)
def games(y,stage=None,done=True): return [g for g in R('games',y) if (stage is None or g['stage']==stage) and (not done or g['status']=='final' or (y,g['week']) in COUNT_PLAYED)]
@lru_cache(None)
def _s(y): return {(r['week'],r['manager']):r['points'] for r in R('scores',y)}
def score(y,w,m): return _s(y)[w,m]
def game(y,w,m): return next(g for g in R('games',y) if g['week']==w and m in(g['a'],g['b']))
def against(y,w,m): g=game(y,w,m); return g['b'] if g['a']==m else g['a']
def margin(y,w,m): return round(score(y,w,m)-score(y,w,against(y,w,m)),2)
def won(y,w,m): return margin(y,w,m)>0
def of_stage(y,stage): return games(y,stage)
def final(y): return (games(y,'final') or [None])[0]
def final_week(y): return final(y)['week']
def semi_week(y): return SEASON[y]['playoff_start']
def beaten_finalist(y): f=final(y); return f and next(o for o in(f['a'],f['b']) if o!=champion(y))
def winning(g): return max(g['a_points'],g['b_points'])
def losing(g): return min(g['a_points'],g['b_points'])
def finals(): return [final(y) for y in YEARS if final(y)]
def after(y,w): return {r['manager']:r for r in R('standings',y) if r['week']==w}   # the table after week w, from a screenshot
def whole(y): return len(games(y,'regular'))*2>=SEASON[y]['teams'] and all(any(g['week']==w for g in R('games',y)) for w in range(1,SEASON[y]['regular_weeks']+1))   # False if only a few games are known
def all_games(): return [(y,g) for y in YEARS for g in games(y)]
def season_scores(y,regular=False):
    """(points, manager, week) for every game that counts in a season."""
    return [(p,o,g['week']) for g in games(y) if g['stage']=='regular' or not regular for o,p in((g['a'],g['a_points']),(g['b'],g['b_points']))]
def high(y): return max(season_scores(y))
def low(y): return min(season_scores(y))
def table_after(y,w):
    W=Counter(); P=defaultdict(float)
    for g in games(y,'regular'):
        if g['week']<=w:
            for o,p,q in((g['a'],g['a_points'],g['b_points']),(g['b'],g['b_points'],g['a_points'])): W[o]+=p>q; P[o]+=p
    return [(o,W[o],w-W[o]) for o in sorted(P,key=lambda o:(-W[o],-P[o]))]
def record_after(y,w,m): r=next(x for x in table_after(y,w) if x[0]==m); return f'{r[1]}–{r[2]}'
def rank_after(y,w,m): return [x[0] for x in table_after(y,w)].index(m)+1
def points_after(y,w,m): return round(sum(p for p,o,k in season_scores(y,True) if o==m and k<=w),2)
def wins_after(y,w,m): return next(x[1] for x in table_after(y,w) if x[0]==m)
def path(m,stages=PLAYED):
    """Every game a manager has played, in order: (season, week, won)."""
    return [(y,g['week'],won(y,g['week'],m)) for y in YEARS for g in sorted(games(y),key=lambda g:g['week']) if g['stage'] in stages and m in(g['a'],g['b'])]
def run(m,y,w,stages=PLAYED):
    """How many games in a row he had won, up to and including this one."""
    n=0
    for a,b,k in path(m,stages):
        if (a,b)>(y,w): break
        n=n+1 if k else 0
    return n
def losing_run(m,y,w,stages=PLAYED):
    """How many games in a row he had lost, up to and including this one."""
    n=0
    for a,b,k in path(m,stages):
        if (a,b)>(y,w): break
        n=0 if k else n+1
    return n
def semi_winner(y,a,b): g=next((g for g in games(y,'semi') if {g['a'],g['b']}=={a,b}),None); return g and (a if won(y,g['week'],a) else b)   # None if they did not meet in that semi-final
def _semis(m,since): return [(y,won(y,g['week'],m)) for y in YEARS if y>=since for g in games(y,'semi') if m in(g['a'],g['b'])]
def semis_won(m,since=0): return [y for y,k in _semis(m,since) if k]
def semis_lost(m,since=0): return [y for y,k in _semis(m,since) if not k]
def finals_since(m,y): return sum(z>=y for z in titles(m)+lost_finals(m))   # finals played
def per_start(y,m,n,a,b): i=pid(n); L=[r['points'] or 0 for (w,o),v in _l(y).items() if o==m and a<=w<=b for r in v if r['player']==i and r['slot']!='BN']; return sum(L)/len(L)   # a player's average as a starter, week a to week b
def meetings(a,b): return [(y,g['week'],a if won(y,g['week'],a) else b,g['stage']) for y,g in all_games() if {g['a'],g['b']}=={a,b}]   # (season, week, winner, stage), oldest first
def series(a,b): return [m for m in meetings(a,b) if whole(m[0])]   # only the seasons whose fixtures are all known (2017 on), as on the Rivals page
def beat_in(y,a,b): return next(w for w in regular_weeks(y) if any(g['week']==w and {g['a'],g['b']}=={a,b} for g in games(y)) and won(y,w,a))   # the week he beat him
def h2h(a,b): M=meetings(a,b); return f'{sum(m[2]==a for m in M)}–{sum(m[2]==b for m in M)}'
def run_over(a,b): W=[m[2] for m in meetings(a,b)][::-1]; return next((i for i,x in enumerate(W) if x!=a),len(W))   # how many of their games in a row a has won, up to the last one
def favourite(m):
    """The player he has had on his team for the most weeks since 2018, on the bench or not: ([player, more than one if level], weeks)."""
    C=defaultdict(int)
    for y in YEARS:
        if y<2018: continue
        for (w,o),v in _l(y).items():
            if o==m:
                for p in {r['player'] for r in v if r['player']}: C[p]+=1
    n=max(C.values(),default=0); return sorted(name(p) for p in C if C[p]==n),n
def nemesis(m,least=5):
    """The current manager he has the lowest share of wins against, if it is under half: ([manager, more than one if level], won, lost). They must have met a few times."""
    S={o:[x[2]==m for x in series(m,o)] for o in CURRENT if o!=m}; S={o:(sum(s),len(s)) for o,s in S.items() if len(s)>=least and sum(s)*2<len(s)}
    if not S: return [],0,0
    k=min(((w/n,-n) for w,n in S.values())); L=sorted(o for o,(w,n) in S.items() if (w/n,-n)==k); w,n=S[L[0]]; return L,w,n-w
def average(y,m): L=[p for p,o,_ in season_scores(y,True) if o==m]; return round(sum(L)/len(L),2)   # points per game, regular season
def rule(y,key,section='slots'): return next((float(r['value']) for r in R('settings',y) if r['section']==section and r['key']==key),0)   # a Sleeper setting, 0 if it was not there
def keepers(y): return [r['player_name'] for r in R('draft_picks',y) if r['keeper']]
def all_scores(): return [(p,y) for y in YEARS for p,_,_ in season_scores(y) if p]
def regular_weeks(y): return range(1,min(SEASON[y]['regular_weeks'],finished(y))+1)
def perfect_wins(y,m): return sum(best_possible(y,w,m)>score(y,w,against(y,w,m)) for w in regular_weeks(y))   # how many he would have won with the best line-up every week, against what his opponents really scored
def bench_waste(y,m): return round(sum(best_possible(y,w,m)-score(y,w,m) for w in regular_weeks(y)))   # points left on the bench over the season
def idle(y,w,m): return [name(r['player']) for r in did_not_play(y,w,m) if r['player']]   # starters who did not play
def position_used(y,m,pos): return {r['player'] for (w,o),v in _l(y).items() if o==m and w<=finished(y) for r in v if r['player'] and PLAYER[r['player']]['position']==pos}   # everyone he has had in his team at a position
def stat(y,w,n,k): i=pid(n); d=dict(x.rsplit(':',1) for x in next((r['stats'] for r in R('stats',y,w) if r['player']==i),'').split()); return int(float(d.get(k,0)))   # a figure from the NFL's own statistics, such as rec_yd or pass_td
def held(y,m,n): i=pid(n); return [w for (w,o),v in sorted(_l(y).items()) if o==m and any(r['player']==i for r in v)]   # the weeks he had the player
def on_day(t): d=datetime.strptime(t['created'][:10],'%Y-%m-%d'); return f'{d:%A} {d.day} {d:%B}'   # the day of a move, as in Thursday 17 December
def weekday(y,w,n): d=next(g['date'] for g in R('nfl_games',y) if g['week']==w and PLAYER[pid(n)]['nfl_team'] in(g['home'],g['away'])); return f'{datetime.strptime(d,"%Y-%m-%d"):%A}'   # the day he played
@lru_cache(None)
def off(y,w): N=R('nfl_games',y); return {t for g in N for t in(g['home'],g['away'])}-{t for g in N if g['week']==w for t in(g['home'],g['away'])}   # the NFL teams with no game that week
def bye(y,w,n): i=pid(n); return PLAYER[i]['nfl_team'] in off(y,w) and not any(r['player']==i for r in R('stats',y,w))   # whether a player's team had the week off. It goes by the team he is with now, so it is for this season only
def failed(y,w,n): return [t for t in _tx(y) if t['status']!='complete' and t['type']=='waiver' and t['week']==w and any(p==n for p,_ in t['adds'])]   # the claims for a player that did not get him
def losing_bids(y,w,n): return sorted((t['bid'] or 0 for t in failed(y,w,n)),reverse=True)
def swap(y,w,m,off,on): return round(margin(y,w,m)+pts(y,w,on)-pts(y,w,off),2)   # the margin if he had started one and not the other
def week_scores(y,w): return sorted(((score(y,w,m),m) for m in managers(y)),reverse=True)
def longest_run(m,y=None,stages=PLAYED):
    n=best=0
    for a,_,k in path(m,stages):
        if y is None or a==y: n=n+1 if k else 0; best=max(best,n)
    return best
def lowest_weeks(y,m):
    rk=R('weekly_ranks',y)
    if rk: return sum(r['beaten']==0 for r in rk if r['manager']==m)
    return sum(min((score(y,w,o),o) for o in managers(y))[1]==m for w in range(1,SEASON[y]['regular_weeks']+1))
def managers(y): return [t['manager'] for t in table(y)]
# ---- players and line-ups
@lru_cache(None)
def _names():
    ids=defaultdict(set)
    used={r['player'] for y in YEARS for t in('lineups','draft_picks','transaction_moves') for r in R(t,y) if r.get('player')}
    for i in used: ids[PLAYER[i]['name']].add(i)
    return ids
def pid(name):
    x=_names().get(name)
    if not x: raise KeyError(f'no player called {name} has ever been on a team')
    if len(x)>1: raise KeyError(f'there are {len(x)} players called {name}')
    return next(iter(x))
def name(i): return PLAYER[i]['name']
@lru_cache(None)
def _l(y): d=defaultdict(list); [d[r['week'],r['manager']].append(r) for r in R('lineups',y)]; return d
def lineup(y,w,m): return _l(y)[w,m]
POSITION={'QB':'quarterback','RB':'running back','FB':'fullback','WR':'wide receiver','TE':'tight end','K':'kicker'}
def intro(n):
    """A player as a sports reporter first names him: Browns running back Raheim Sanders. The team is the one he is with now, so it is for this week's news only."""
    p=PLAYER[pid(n)]; t=next((r['name'].split()[-1] for r in PLAYER.values() if r['position']=='DEF' and r['nfl_team']==p['nfl_team']),None) if p['nfl_team'] else None
    if not t or p['position'] not in POSITION: raise KeyError(f'{n} has no NFL team or no position in the data, so write who he is by hand')
    return f"{t} {POSITION[p['position']]} {n}"
def _row(y,w,n): i=pid(n); return next((r for k,v in _l(y).items() if k[0]==w for r in v if r['player']==i),None)
def pts(y,w,n): return _row(y,w,n)['points']
def on_team(y,w,n): r=_row(y,w,n); return r and r['manager']
def started(y,w,n): r=_row(y,w,n); return bool(r and r['slot']!='BN')
def starter_points(y,m,n): i=pid(n); return round(sum(r['points'] or 0 for (w,o),v in _l(y).items() if o==m and w<=finished(y) for r in v if r['player']==i and r['slot']!='BN'),2)
def all_starts(): return [(r['points'] or 0,y,r['week'],r['manager'],name(r['player'])) for y in YEARS for r in R('lineups',y) if r['slot']!='BN' and r['player'] and r['week']<=SEASON[y]['last_week']]
def did_not_play(y,w,m):
    s={r['player'] for r in R('stats',y,w)}; return [r for r in lineup(y,w,m) if r['slot']!='BN' and r['player'] not in s]
ELIGIBLE={'FLEX':{'RB','WR','TE','FB'},'SUPER_FLEX':{'QB','RB','WR','TE','FB'},'RB':{'RB','FB'}}
def best_possible(y,w,m):
    """The most he could have scored that week with the players he had."""
    L=[r for r in lineup(y,w,m) if r['player']]; left=sorted(L,key=lambda r:-(r['points'] or 0)); tot=0
    for s in sorted((r['slot'] for r in lineup(y,w,m) if r['slot']!='BN'),key=lambda s:{'FLEX':1,'SUPER_FLEX':2}.get(s,0)):
        r=next((r for r in left if set((PLAYER[r['player']]['positions'] or PLAYER[r['player']]['position'] or '').split())&ELIGIBLE.get(s,{s})),None)
        if r and (r['points'] or 0)>0: left.remove(r); tot+=r['points']
    return round(tot,2)
def finished(y): return SEASON[y]['last_week'] if not is_live(y) else max(g['week'] for g in games(y))
# ---- drafts, trades and moves
def pick(y,n): i=pid(n); return next((r for r in R('draft_picks',y) if r['player']==i),None)
def drafted_by(y,n): r=pick(y,n); return r and r['manager']
def draft_round(y,n): return pick(y,n)['round']
def kept(y,n): r=pick(y,n); return bool(r and r['keeper'])
def picks(y,m): return [r['player_name'] for r in sorted(R('draft_picks',y),key=lambda r:r['round']) if r['manager']==m]
def draft_days(y): d=R('draft',y)[0]; f=lambda s:datetime.strptime(s,'%Y-%m-%dT%H:%M:%SZ'); return round((f(d['finished'])-f(d['started'])).total_seconds()/86400)
@lru_cache(None)
def _tx(y):
    t={r['tx']:dict(r,adds=[],drops=[],picks=[]) for r in R('transactions',y)}
    for r in R('transaction_moves',y): t[r['tx']][r['action']+'s'].append((name(r['player']),r['manager']))
    for r in R('transaction_picks',y): t[r['tx']]['picks'].append(r)
    return sorted(t.values(),key=lambda r:r['created'])
def moves(y,m=None,kind=('waiver','free agent')): return [t for t in _tx(y) if t['status']=='complete' and t['type'] in kind and (m is None or any(o==m for _,o in t['adds']+t['drops']))]
def trades(y): return [t for t in _tx(y) if t['status']=='complete' and t['type']=='trade']
def player_trades(y): return [t for t in trades(y) if t['adds']]
def got(y,m,n):
    """When and how a manager got a player during a season: a list of transactions, oldest first."""
    return [t for t in _tx(y) if t['status']=='complete' and (n,m) in t['adds']]
def dropped(y,m,n): return [t for t in _tx(y) if t['status']=='complete' and (n,m) in t['drops']]
def paid(y,m,n): return next((t['bid'] for t in got(y,m,n) if t['type']=='waiver'),None)
def month(t): return datetime.strptime(t['created'][:10],'%Y-%m-%d').strftime('%B')
def traded_for(y,m,n): return next((t for t in got(y,m,n) if t['type']=='trade'),None)
def note(i): return next(r for r in R('notes') if r['note']==i) and True
# ---- careers
def titles(m): return [y for y in YEARS if champion(y)==m]
def lost_finals(m): return [y for y in YEARS if any(place==1 and win and win!=m and m in(a,b) for a,b,win,place in playoff(y))]
def seasons_of(m): return [y for y in YEARS if played_in(y,m)]
def newcomers(y): return [m for m in managers(y) if not any(played_in(z,m) for z in YEARS if z<y)]
def leavers(y): return [m for m in managers(y) if y+1 in SEASON and not played_in(y+1,m)]
# ---- a manager's habits, for the Manager profiles page. Line-ups and moves are on record since 2018
SLEEPER=[y for y in YEARS if y>=2018]
def total(m): return sum(wins(y,m) for y in seasons_of(m)),sum(losses(y,m) for y in seasons_of(m))
def playoffs(m): return [y for y in seasons_of(m) if rank(y,m)<=4 and finished_table(y)]   # the top four every year since 2015
def finished_table(y): return not is_live(y) or finished(y)>=SEASON[y]['regular_weeks']   # whether the regular season is over
def close_games(m,k=5): L=[margin(y,g['week'],m) for y,g in all_games() if m in(g['a'],g['b']) and abs(margin(y,g['week'],m))<k]; return sum(x>0 for x in L),sum(x<0 for x in L)   # won and lost by less than k points
def playoff_wins(m,since=0): return sum(won(y,g['week'],m) for y in YEARS if y>=since for g in games(y) if g['stage'] in('semi','final') and m in(g['a'],g['b']))
def bench_losses(m): return sum(perfect_wins(y,m)-sum(won(y,w,m) for w in regular_weeks(y)) for y in SLEEPER if played_in(y,m))   # defeats he would have won with his best line-up
def accuracy(m): Y=[(y,w) for y in SLEEPER if played_in(y,m) for w in regular_weeks(y)]; return 100*sum(score(y,w,m) for y,w in Y)/sum(best_possible(y,w,m) for y,w in Y)   # the share of the points his players scored that he started, regular season
def defence(m): L=[r['points'] or 0 for y in SLEEPER for (w,o),v in _l(y).items() if o==m and w<=finished(y) for r in v if r['slot']=='DEF']; return sum(L)/len(L)   # points per game from his defences
def quarterbacks(m): return len({r['player'] for y in SLEEPER for (w,o),v in _l(y).items() if o==m and w in regular_weeks(y) for r in v if r['slot']!='BN' and r['player'] and PLAYER[r['player']]['position']=='QB'})   # how many he has started, regular season
def signed(m,n): return sum((n,m) in t['adds'] for y in SLEEPER for t in moves(y))   # how often he has picked a player up
def all_moves(m,a=2018,b=9999): return sum(len(moves(y,m)) for y in SLEEPER if a<=y<=b)
def lost_claims(m): return sum(t['type']=='waiver' and t['status']!='complete' and any(o==m for _,o in t['adds']) for y in SLEEPER for t in _tx(y))
def bids(y,m): return [t['bid'] for t in _tx(y) if t['type']=='waiver' and t['bid'] and any(o==m for _,o in t['adds'])]   # every bid above nothing, won or lost
def spent(y,m): return round(sum(t['bid'] or 0 for t in moves(y,m,('waiver',)) if any(o==m for _,o in t['adds'])))
def night_signings(): return [(m,n,y) for y in SLEEPER for t in moves(y,kind=('free agent',)) if 2<=int(t['created'][11:13])<5 for n,m in t['adds']]   # free agents signed between two and five in the morning, Greenwich time
@lru_cache(None)
def best_pickup(): return max((starter_points(y,m,n),m,n,y) for y in SLEEPER for t in moves(y) for n,m in t['adds'] if len(_names()[n])==1)
@lru_cache(None)
def one_man():
    """What each player has scored for each manager as a starter: {(manager, player): [starts, points]}."""
    d=defaultdict(lambda:[0,0])
    for p,y,w,m,n in all_starts():
        if w<=finished(y): d[m,n][0]+=1; d[m,n][1]+=p
    return d
@lru_cache(None)
def week_bests(a=0,b=9999):
    """How many times each manager has had the best and the worst score of a regular-season week, and how many weeks there were."""
    hi,lo,n=Counter(),Counter(),0
    for y in YEARS:
        if not a<=y<=b: continue
        for w in range(1,min(SEASON[y]['regular_weeks'],finished(y) or 99)+1):
            L={r['manager']:r['beaten'] for r in R('weekly_ranks',y) if r['week']==w} or {m:p for p,m in week_scores(y,w)}; n+=1
            for m,x in L.items(): hi[m]+=x==max(L.values()); lo[m]+=x==min(L.values())
    return hi,lo,n
@lru_cache(None)
def luck(m):
    """Wins above what his scores deserved: against everyone every week, instead of one opponent. From 2017, when the scores begin."""
    t=0
    for y in YEARS:
        if y<2017 or not played_in(y,m): continue
        for w in range(1,min(SEASON[y]['regular_weeks'],finished(y) or 99)+1): L=[p for p,_ in week_scores(y,w)]; s=score(y,w,m); t+=won(y,w,m)-sum(s>p for p in L)/(len(L)-1)
    return t
def lead(f,who=None): return max(who or CURRENT,key=f)   # who has the most of something
# ---- the old extract, for the pages that have not been moved over yet
def legacy():
    f=lambda y:[[t['manager'],t['wins'],t['losses'],t['ties'],t['points_for'],t['points_against']] for t in table(y)]
    G=[[y,g['week'],g['a'],g['a_points'],g['b'],g['b_points']] for y in YEARS if whole(y) for g in games(y) if not (y==2020 and g['week']==17)]
    k=[[y,r['manager'],name(r['player']).replace(' Sr.',''),r['round'],round(sum(q['points'] or 0 for (w,o),v in _l(y).items() if o==r['manager'] and w<=min(finished(y),SEASON[y]['playoff_start']+1) for q in v if q['player']==r['player'] and q['slot']!='BN'),1)] for y in YEARS for r in R('draft_picks',y) if r['keeper']]
    t=[[x['created'][:10],{m:[n.replace(' Sr.','').replace(' III','') for n,o in x['adds'] if o==m] for m in dict.fromkeys(o for _,o in x['adds']+x['drops'])},sorted({o for _,o in x['adds']+x['drops']})] for y in YEARS for x in player_trades(y)]
    rk={str(y):[{r['manager']:r['beaten'] for r in R('weekly_ranks',y) if r['week']==w} for w in range(1,SEASON[y]['regular_weeks']+1)] for y in YEARS if R('weekly_ranks',y)}
    gh=[[g['week'],score(2021,g['week'],'Ghost'),against(2021,g['week'],'Ghost'),score(2021,g['week'],against(2021,g['week'],'Ghost'))] for g in games(2021,'regular') if 'Ghost' in(g['a'],g['b'])]
    d15=[[next(name(r['player']).split()[-1] if PLAYER[r['player']]['position']=='DEF' else name(r['player']).replace("'",'’') for r in R('draft_picks',2015) if r['round']==n and r['slot']==s) for s in range(1,7)] for n in range(1,17)]
    return dict(stand={str(y):f(y) for y in YEARS},games=G,trades=t,keep=k,ghost=sorted(gh),moves={m:[len(moves(y,m)) for y in YEARS if y>=2018] for m in CURRENT},ranks=rk,draft15=d15)
