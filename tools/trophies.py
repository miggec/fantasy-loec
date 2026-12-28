"""Every trophy, worked out from the database.

    python3 tools/trophies.py                 who has what
    python3 tools/trophies.py 2026 16         what changed hands in that week

Three kinds: AWARDS are won by one manager each season and kept for good. MEDALS go to several managers each season, and are kept too. RECORDS are one trophy each, which moves to whoever holds it now. If it is a tie, everyone level gets a copy.
To add one: draw it in tools/trophies.js, put the pictures in img/trophies/, and add a line here. The Trophy hall and the Manager profiles page do the rest.
"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'db'))
import league
from collections import Counter
from functools import lru_cache
from itertools import combinations
END=(9999,99); Y=league.YEARS
show=lambda o:{'Taco':'the Taco team','Spreadsheet':'the spreadsheet','Ghost':'the ghost'}.get(o,o).replace("'",'’')
def names(L): L=[show(x) for x in L]; return L[0] if len(L)==1 else ', '.join(L[:-1])+' and '+L[-1]
def when(y,w): return f'week {w} of {y}'
def playing(y,w,to): return (y,w)<=to
def ended(y): return league.SEASON[y]['last_week'] or 99          # the week a season finished. ESPN's are not known
def regular(y): return league.SEASON[y]['regular_weeks']
def over(y,to): return league.finished_table(y) and (y,regular(y))<=to
# ---- the records, each as it stood after a week: (holders, what the plate says, the story)
def most(C): n=max(C.values()); return [m for m in league.MANAGER if C[m]==n],n
def total(n): return f'{n:,.0f}' if n==int(n) else f'{n:,.2f}'   # points were whole numbers in 2015
def shared(L,m): return f' Shared with {names([x for x in L if x!=m])}.' if len(L)>1 else ''
@lru_cache(None)
def belt(to=END):
    """Everyone who has held the belt, in order: (manager, season, week, who he took it from). It starts with the champion going into 2017, the first season whose fixtures are all known."""
    h=league.champion(2016); log=[(h,2016,None,None)]
    for y in Y:
        if y<2017: continue
        if not league.played_in(y,h) and playing(y,1,to): log.append((league.champion(y-1),y,1,None)); h=log[-1][0]   # he left with it, so it goes to the champion
        for w in range(1,(league.finished(y) or regular(y))+1):
            g=next((g for g in league.games(y) if g['week']==w and h in(g['a'],g['b'])),None)
            if g and playing(y,w,to) and not league.won(y,w,h): o=league.against(y,w,h); log.append((o,y,w,h)); h=o
        if y==2017 and (y,99)<=to:   # these playoffs have results but no scores
            for a,b,win,_ in league.playoff(y):
                if h in(a,b) and win and win!=h: log.append((win,y,None,h)); h=win
    return log
def playoff_count(to=END):
    """Semi-finals and finals won by each manager."""
    C=Counter(win for y in Y if y<2018 and (y,99)<=to for _,_,win,_ in league.playoff(y) if win)
    C.update(m for y in Y if y>2017 for g in league.games(y) if g['stage'] in('semi','final') and playing(y,g['week'],to) for m in(g['a'],g['b']) if league.won(y,g['week'],m)); return C
def wins_by(m,y): return playoff_count((y,99))[m]
def playoff_wins(to=END):
    L,n=most(playoff_count(to)); return L,f'{n} wins',lambda m:f'{n} playoff wins.{shared(L,m)}'
def high(to=END):
    n=max(p for y in Y for p,_,w in league.season_scores(y) if p and playing(y,w,to)); H=[(m,y,w) for y in Y for p,m,w in league.season_scores(y) if p==n and playing(y,w,to)]; L=list(dict.fromkeys(m for m,_,_ in H))
    return L,f'{n:.2f}',lambda m:f'The highest score of all time: {n:.2f} points in {" and ".join(when(y,w) for o,y,w in H if o==m)}.{shared(L,m)}'
def season(to=END):
    """The most points in a regular season. A season counts once its regular season is over, and one whose scores are lost cannot."""
    S=[(t['points_for'],t['manager'],y) for y in Y if over(y,to) for t in league.table(y) if t['points_for']]; n=max(s[0] for s in S); L=[m for p,m,_ in S if p==n]
    return L,total(n),lambda m:f'The highest-scoring season of all time: {total(n)} points in {" and ".join(str(y) for p,o,y in S if p==n and o==m)}.{shared(L,m)}'
def streak(to=END):
    B=[]
    for m in league.MANAGER:
        n=0
        for y,w,k in league.path(m):
            if not playing(y,w,to): break
            n=n+1 if k else 0; s=(s if n>1 else (y,w)); B.append((n,m,s,(y,w)))
    n=max(b[0] for b in B); T=[b for b in B if b[0]==n]; L=list(dict.fromkeys(b[1] for b in T))
    return L,f'{n} wins',lambda m:'\n'.join(f'{n} in a row, from {when(*a)} to {when(*b)}.' for _,o,a,b in T if o==m)+shared(L,m)
def holder(to=END):
    B=belt(to); m,y,w,x=B[-1]; return [m],'Holder',lambda _:(f'{show(m)} took it from {show(x)} in {when(y,w) if w else f"the {y} playoffs"}.' if x else f'{show(m)} got it as the champion.')+f' It has changed hands {len(B)-1} times.'
# ---- (key, name, what it is for, {year: winner} after a week, what the ? beside its winners says: what is lost or in doubt)
def biggest(y):
    """The biggest win of a season, playoffs and toilet bowl included: (margin, game)."""
    return max(((abs(g['a_points']-g['b_points']),g) for g in league.games(y) if g['a_points'] and g['b_points']),key=lambda x:x[0])
def rough(to=END): return {y:(lambda g:g['a'] if g['a_points']>g['b_points'] else g['b'])(biggest(y)[1]) for y in Y if y>2016 and _final(y,to)}
def _final(y,to): return league.champion(y) and (y,ended(y))<=to
_B=league.week_bests()[0]; assert all(_B['Rob']>_B[m] for m in league.MANAGER if m!='Rob' and not league.played_in(Y[-1],m)) and len(league.seasons_of('Rob'))==3
def out_of_it(y,w,me):
    """Whether he could no longer finish in the top four after week w, even by winning every game he had left and every tie on wins. A choice of three others may finish above him; the rest must fit their remaining wins under his best."""
    G=league.games(y,'regular',done=False); T=[t['manager'] for t in league.table(y) if t['manager']!=me]; past=[g for g in G if g['week']<=w]; left=[(g['a'],g['b']) for g in G if g['week']>w]
    W=Counter(g['a'] if league.won(y,g['week'],g['a']) else g['b'] for g in past); best=W[me]+sum(me in g for g in left)
    def fits(L): return all(sum(a in S and b in S for a,b in left)<=sum(best-W[m] for m in S) for n in range(1,len(L)+1) for S in combinations(L,n))
    return not any(fits([m for m in T if m not in up]) for up in combinations(T,3))
@lru_cache(None)
def kept_out(y):
    """Who ended George's season: (manager, week, stage). He was beaten in the playoffs, or he was beaten by the time he could no longer reach them."""
    G='George'
    if not league.played_in(y,G): return None
    if y<2018:
        for a,b,win,place in league.playoff(y):
            if G in(a,b) and win and win!=G: return win,99,'final' if place==1 else 'semi'
    for g in league.games(y):
        if g['stage'] in('semi','final') and G in(g['a'],g['b']) and not league.won(y,g['week'],G): return league.against(y,g['week'],G),g['week'],g['stage']
    if y<2017: return None   # the fixtures are lost
    for w in league.regular_weeks(y):
        if out_of_it(y,w,G):
            assert not league.finished_table(y) or league.rank(y,G)>4; k=max(x for x in range(1,w+1) if not league.won(y,x,G)); return league.against(y,k,G),w,k
    return None
AWARDS=[
 ('cup','The championship','Winning the final',lambda to=END:{y:league.champion(y) for y in Y if _final(y,to)},'ESPN deleted the first three seasons. The champions of 2015, 2016 and 2017 are confirmed by a member.'),
 ('shield','The league shield','Finishing top of the regular season',lambda to=END:{y:league.first(y) for y in Y if over(y,to)},'It is awarded as soon as the regular season is over.'),
 ('toilet','The toilet bowl','Coming out of the toilet bowl, and getting the first pick',lambda to=END:{y:league.toilet(y) for y in Y if league.toilet(y) and (y,ended(y))<=to},'Sleeper did not record which way the toilet bowl of 2018 went, but the bracket shows that the losers went through.'),
 ('keep-out','Prevented George','Knocking George out of the playoffs, or keeping him from reaching them',lambda to=END:{y:kept_out(y)[0] for y in Y if kept_out(y) and (y,kept_out(y)[1])<=to},'George missed the playoffs in 2016 too, but the fixtures are lost, so nobody knows who has that one.'),
 ('points','Most points','The most points in a regular season',lambda to=END:{y:max(league.table(y),key=lambda t:t['points_for'])['manager'] for y in Y if over(y,to) and all(t['points_for'] for t in league.table(y))},'The points of 2016 are lost.'),
 ('rough','Unnecessary Roughness','The biggest win of a season',rough,'The scores of the 2017 playoffs are lost.'),
]
def finalists(to=END):
    """Who reached each final: whoever won a semi-final."""
    D={}
    for y in Y:
        W=[win for _,_,win,place in league.playoff(y) if win and not place] if y<2018 and (y,99)<=to else [m for g in league.games(y) if g['stage']=='semi' and playing(y,g['week'],to) for m in(g['a'],g['b']) if league.won(y,g['week'],m)] if y>=2018 else []
        if W: D[y]=W
    return D
YARD=.1   # what a yard rushing or receiving is worth
assert all(league.rule(y,k,'scoring')==YARD for y in Y if y>=2018 for k in('rec_yd','rush_yd'))
@lru_cache(None)
def near(to=END):
    """Every defeat by a yard or less, oldest first: (season, week, loser, winner). George's in 2015 was by a whole point, but points came one for every ten yards then and he was one yard short of the next."""
    L=[(2015,99,'George','Rosen')] if league.note('semi-final-2015') and league.beat(2015,'Rosen','George') and league.stat(2015,15,'Calvin Johnson','rec_yd')==19 and (2015,99)<=to else []
    return L+sorted((y,g['week'],*((g['a'],g['b']) if g['a_points']<g['b_points'] else (g['b'],g['a']))) for y in Y for g in league.games(y) if g['a_points'] and g['b_points'] and 0<round(abs(g['a_points']-g['b_points']),2)<=YARD and playing(y,g['week'],to))
def losers(to=END): D={}; [D.setdefault(y,[]).append(m) for y,_,m,_ in near(to)]; return D
MEDALS=[   # {year: [everyone who won one]}
 ('silver','Reached the final','Reaching the final',finalists,'The finals of 2015 to 2017 come from old messages, a screenshot and what members remember, because ESPN deleted those seasons.'),
 ('bronze','Made the playoffs','Making the playoffs',lambda to=END:{y:[t['manager'] for t in league.table(y) if t['rank']<=4] for y in Y if over(y,to)},'Everyone is in the order he finished.'),
 ('almost','The Calvin Johnson Award for Almost Winning','Losing by a yard or less',losers,'Any game with a score counts, consolation games included. George’s comes from what he remembers of 2015. Every other score from that season is lost, and so are all but two games’ from 2016.'),
]
RECORDS=[
 ('season','The Rob Rampton Memorial Trophy','The highest-scoring season ever',season,'It goes on total points in the regular season, which had 14 weeks until 2020 and has had 15 since. It had 13 in 2015. The points of 2016 are lost.'),
 ('belt','Championship belt','Beating whoever has it',holder,'The scores of the 2017 playoffs are lost, but the results are known, so they count.'),
 ('playoffs','Most playoff wins','Winning the most semi-finals and finals',playoff_wins,'The playoffs of 2015 to 2017 come from old messages, a screenshot and what members remember, because ESPN deleted those seasons.'),
 ('score','Giving him the business','The highest score anybody has ever had in one week',high,'The scores of the 2017 playoffs are lost.'),
 ('streak','Longest win streak','The most wins in a row',streak,'The 2017 playoffs do not count, because their scores are lost.'),
]
ORDER=['season','cup','shield','playoffs','belt','streak','score','keep-out','silver','bronze','points','rough','almost','toilet']   # on a manager's shelves
LESSER=ORDER[ORDER.index('keep-out'):]   # medals and lesser awards: always smaller, and kept apart from the winners' trophies
FLOOR={'almost'}   # consolation prizes that stand on the floor with the statuettes in statues.py, not on the rail
def order(m): return (-len(league.titles(m)),-len([y for y in league.lost_finals(m) if not league.doubt(y)]),-len(league.playoffs(m)),list(league.MANAGER).index(m))   # titles, then finals, then playoffs
def story(k,y,m):
    """What a season's award was for, in a line."""
    if k=='cup':
        g=league.final(y); b=g and league.beaten_finalist(y)
        return f'{show(m)} beat {show(b)} {league.score(y,g["week"],m):.2f}–{league.score(y,g["week"],b):.2f} in the final.' if g else 'The score of the final is lost.'
    if k=='shield': return f'Top of the table at {league.record(y,m)}.'
    if k=='points': return f'{total(league.points_for(y,m))} points in the regular season.'
    if k=='rough': d,g=biggest(y); o=league.against(y,g['week'],m); w=show(m); return f'{w[0].upper()+w[1:]} beat {show(o)} {league.score(y,g["week"],m):.2f}–{league.score(y,g["week"],o):.2f} in week {g["week"]}, a win by {d:.2f} points.'
    if k=='keep-out':
        _,w,g=kept_out(y); at='in the final' if g=='final' else 'in the semi-final' if g=='semi' else f'in week {g}'; x=w if g in('final','semi') else g
        return f'{show(m)} beat George '+(f'by one point {at}. The scores are lost.' if y==2015 and league.note('semi-final-2015') else f'{at}. The score is lost.' if x==99 else f'{league.score(y,x,m):.2f}–{league.score(y,x,"George"):.2f} {at}'+('.' if g in('final','semi') else ', and George could no longer make the playoffs.' if g==w else f'. By week {w} George could no longer make the playoffs.'))
    if k=='almost': return ' '.join('He lost to Rosen by one point, one yard short of level.' if w==99 else f'He lost to {show(o)} by {abs(league.margin(z,w,m)):.2f} points in week {w}, {league.score(z,w,o):.2f}–{league.score(z,w,m):.2f}.' for z,w,l,o in near() if (z,l)==(y,m))
    if k=='silver': b=league.beaten_finalist(y) or next((o for a,b,win,place in league.playoff(y) if place==1 and win for o in(a,b) if o!=win),None); return ('' if not b else f'He beat {show(b)} in the final.' if league.champion(y)==m else f'He lost to {show(league.champion(y))} in the final.' if league.champion(y) and b==m else '')
    if k=='bronze': return f'{("First","Second","Third","Fourth")[league.rank(y,m)-1]} in the table at {league.record(y,m)}.'
    if k=='toilet': p=next((r for r in league.R('draft_picks',y+1) if r['pick']==1 and r['manager']==m),None) if y+1 in league.SEASON else None; return f'He took {p["player_name"].replace("'","’")} with the first pick of the {y+1} draft.' if p else ''
    return ''
def game_of(k,y,m):
    """The week of the game a manager won an award in, if it was one game and it is on record. For a bronze medal there is none."""
    if y<2017 and k!='almost': return None
    f=lambda s:next((g['week'] for g in league.games(y) if g['stage']==s and m in(g['a'],g['b'])),None)
    if k=='cup': return f('final')
    if k=='silver': return f('semi')
    if k=='rough': return biggest(y)[1]['week']
    if k=='almost': return next((w for z,w,l,_ in near() if (z,l)==(y,m) and w!=99),None)
    if k=='keep-out': _,w,g=kept_out(y); w=w if g in('final','semi') else g; return None if w==99 else w
    if k=='score': return max((p,w) for p,o,w in league.season_scores(y) if o==m)[1]
    if k=='belt': return next((w for o,z,w,x in reversed(belt((y,99))) if o==m and z==y and w and x),None)
    return None
_W={k:f() for k,_,_,f,_ in AWARDS}; _M={k:f() for k,_,_,f,_ in MEDALS}; _H={k:f() for k,_,_,f,_ in RECORDS}
def now(k): return _W[k][max(_W[k])] if k in _W else _M[k][max(_M[k])][0] if k in _M else _H[k][0][0]   # who has it, or won it last
def of(m):
    """Everything on a manager's shelves: (key, name, plate, story)."""
    L=[]
    for k,n,*_ in AWARDS+MEDALS:
        V=[y for y in sorted(_W.get(k) or _M[k]) for x in([_W[k][y]] if k in _W else _M[k][y]) if x==m]
        if k in LESSER and len(V)>1:   # the thin rail has one of each, with a count
            S=dict.fromkeys(f'{y}: {story(k,y,m)}' if story(k,y,m) else f'{y}' for y in V); times='twice' if len(V)==2 else f'{len(V)} times'
            L.append((k,n,f'×{len(V)}','\n'.join([f'{n} {times}' if k in('silver','bronze') else f'{n}, {times}',*S])))   # a line for each, which the tooltip keeps apart
        else: L+=[(k,n,str(y),f'{n}, {y}. {story(k,y,m)}'.strip()) for y in V]
    L+=[(k,n,_H[k][1],f'{n}. {_H[k][2](m)}') for k,n,*_ in RECORDS if m in _H[k][0]]
    return sorted(L,key=lambda x:ORDER.index(x[0]))
NEWS={'season':r'\bRampton\b','belt':r'\bbelt\b','playoffs':r'\bplayoff wins\b','score':r'\b(?:highest score|giving him the business)\b','streak':r'\b(?:in a row|streak|on the trot|run)\b','almost':r'\bCalvin Johnson Award\b'}   # how a story about each record can be recognised
def news(y,w):
    """The records that were taken, matched or extended in one week: [(key, name, who has it now, who is new)]. The Gazette has to report each of them."""
    out=[]
    for k,n,_,f,_ in RECORDS:
        (A,p,_),(B,q,_)=f((y,w-1)),f((y,w))
        if A!=B or p!=q: out.append((k,n,B,[m for m in B if m not in A] or B))
    if L:=[m for z,x,m,_ in near() if (z,x)==(y,w)]: out.append(('almost','The Calvin Johnson Award',L,L))
    return out
def changes(y,w):
    """What moved in one week, as sentences."""
    a,b=(y,w-1),(y,w); out=[]
    for k,n,_,f,_ in AWARDS:
        for s in sorted(set(f(b))-set(f(a))): out.append(f'{n}, {s}: won by {show(f(b)[s])}. {story(k,s,f(b)[s])}'.strip())
    for k,n,_,f,_ in MEDALS:
        for s in sorted(f(b)):
            N=[m for m in f(b)[s] if m not in f(a).get(s,[])]
            if N: out.append(f'{n}, {s}: {names(N)}.')
    for k,n,_,f,_ in RECORDS:
        (A,p,_),(B,q,t)=f(a),f(b)
        if A!=B: out.append(f'{n}: was with {names(A)}, now with {names(B)}. {t(B[0])}')
        elif p!=q: out.append(f'{n}: {names(B)} kept it and raised it from {p} to {q}.')
    return out
# ---- a season as it stood when it ended, for the Season summaries page. Each one is (key, who, name, story)
def won(k,y):
    """Who won one of the AWARDS in a season."""
    m=_W[k].get(y); return m and (k,m,next(a[1] for a in AWARDS if a[0]==k),story(k,y,m))
def records_of(y):
    """The records that were set, beaten, matched or extended in a season. Only four scores from 2016 are known and none from 2015, so high scores and streaks start in 2017."""
    out=[]
    for k,n,_,f,_ in RECORDS:
        first=2015 if k in('playoffs','season') else 2017
        if k=='belt' or y<first or k=='season' and not league.finished_table(y): continue
        L,v,_=f((y,99)); P,u,_=f((y-1,99)) if y>first else ([],None,0); now_=f(END)[1]
        what=lambda m:{'season':f'{v} points in the regular season','playoffs':v.replace('wins','playoff wins')+' in all','streak':f'{v} in a row'}.get(k) or f'{v} points in {" and ".join(f"week {w}" for p,o,w in league.season_scores(y) if o==m and f"{p:.2f}"==v)}'
        then='It is still the record.' if now_==v else 'It was the first on record.' if u is None else 'It was the highest on record at the time.' if k=='season' else 'It was the record at the time.'
        if u==v: then=f'It matched {names(P)}. '+then
        out+=[(k,m,n,f'{what(m)}. {then}') for m in L if u!=v or m not in P]
    return out
@lru_cache(None)
def moves(k):
    """Every time a record was set, beaten or matched, oldest first: (season, who, week or None, figure, matched, story). One run of wins is one line, and so is one manager in one season. The belt has belt()."""
    f=next(a[3] for a in RECORDS if a[0]==k); out=[]; keys=[]; had,best=[],None
    for y in Y:
        if y<(2015 if k in('playoffs','season') else 2017) or k=='season' and not league.finished_table(y): continue
        for w in ([99] if k=='season' or y<2018 and k=='playoffs' else range(1,(league.finished(y) or regular(y))+1)):
            L,v,t=f((y,w))
            if (L,v)==(had,best): continue
            for m in L:
                if v==best and m in had: continue
                x=t(m).split(' Shared with')[0]; i=(m,x.split(', from ')[1].split(' to ')[0] if k=='streak' else y); r=(y,m,None if w==99 else w,v,v==best,x)
                if i in keys and (k!='score' or i==keys[-1]): j=keys.index(i); del keys[j],out[j]
                keys.append(i); out.append(r)
            had,best=L,v
    return out
def in_playoffs(y):
    """The belt and Prevented George, where they were won in the playoffs: {'semi', 'final' or 'third': [...]}. Also whether the man who ended the season with the belt won it there."""
    D={'semi':[],'final':[],'third':[]}; last=None; belts={k:n for k,n,*_ in RECORDS}
    for m,z,w,x in belt((y,99)):
        if z!=y or not x: continue
        last=league.game(y,w,m)['stage'] if w else 'final' if any(place==1 and win==m and x in(a,b) for a,b,win,place in league.playoff(y)) else 'semi'
        if last in D: D[last].append(('belt',m,belts['belt'],f'{show(m)} took it from {show(x)}.'))
    k=kept_out(y)
    if k and k[2] in('semi','final'): D[k[2]].append(won('keep-out',y))
    return D,last in D
def others(y):
    """Everything else he could have won in a season: not the cup, the shield, the toilet bowl or anything that is on the bracket."""
    D,there=in_playoffs(y); L=records_of(y); on=[x[0] for v in D.values() for x in v]
    if y>=2017 and not there: L.append(('belt',belt((y,99))[-1][0],'Championship belt','He has it now.' if y==Y[-1] else 'He had it when the season ended.'))
    L+=[('almost',m,next(a[1] for a in MEDALS if a[0]=='almost'),story('almost',y,m)) for m in dict.fromkeys(losers().get(y,[]))]
    return L+[x for k in('keep-out','points','rough') if k not in on and (x:=won(k,y))]
if __name__=='__main__':
    if len(sys.argv)==3:
        y,w=map(int,sys.argv[1:])
        if not any(g['week']==w for g in league.games(y)): raise SystemExit(f'Week {w} of {y} has not finished yet, so no trophy can have moved.')
        L=changes(y,w); print('\n'.join(L) if L else f'No trophy changed hands in week {w} of {y}.')
        h=holder((y,w))[0][0]; g=next((g for g in league.R('games',y) if g['week']==w+1 and h in(g['a'],g['b'])),None)
        if g: print(f'Next for the belt: {show(h)} against {show(league.against(y,w+1,h))} in week {w+1}.')
    else:
        for m in sorted(league.MANAGER,key=order): print(f'\n{m}'); [print('  ',t) for *_,t in of(m)]
