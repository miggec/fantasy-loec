"""Copy the league's records from Sleeper into data/.

    SLEEPER_LEAGUE_ID=... python3 tools/db/scrape.py            refresh the live season (this is the daily job)
    SLEEPER_LEAGUE_ID=... python3 tools/db/scrape.py --all      read every Sleeper season again. Finished seasons are compared, never overwritten
    ... --nfl-from 2015                                         also fetch NFL statistics from this season on

The league ID is a secret. Never write it, or any Sleeper account ID, to a file in this repository.
Any season's ID will do: the script walks back through the older seasons and looks for a newer one.
"""
import argparse,datetime as dt,hashlib,hmac,json,os,re,sys,time,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import store
API='https://api.sleeper.app/v1/'
SRC='sleeper'; FANTASY={'QB','RB','WR','TE','K','DEF','FB'}
def get(p,base=API):
    err=None
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(base+p,headers={'User-Agent':'league-history/1.0'}),timeout=60) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            err=e
        except Exception as e: err=e
        time.sleep(2**k)
    raise SystemExit(f'Sleeper did not answer: {type(err).__name__}. Nothing was changed.')   # never print the address, it holds the league ID
def many(L):
    with ThreadPoolExecutor(8) as p: return list(p.map(lambda a:get(*a) if isinstance(a,tuple) else get(a),L))
def stamp(ms): return dt.datetime.fromtimestamp(ms/1000,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if ms else None
def chain(start):
    """Every season of the league, oldest first, starting from any one of them."""
    L=[];i=start
    while i and i!='0':
        l=get(f'league/{i}'); L.append(l); i=l.get('previous_league_id')
    while True:   # has the league rolled over to a new season?
        new=L[0]; y=int(new['season'])+1; found=None
        if y>dt.date.today().year: break
        for r in get(f'league/{new["league_id"]}/rosters'):
            if r['owner_id']:
                found=next((x for x in get(f'user/{r["owner_id"]}/leagues/nfl/{y}') or [] if x.get('previous_league_id')==new['league_id']),None)
                if found: break
        if not found: break
        L.insert(0,get(f'league/{found["league_id"]}'))
    return L[::-1]
USED={'matchups':{'points','custom_points','players','players_points','starters','starters_points','roster_id','matchup_id'},'rosters':{'roster_id','owner_id','players','starters','settings'},'settings':{'wins','losses','ties','fpts','fpts_decimal','fpts_against','fpts_against_decimal','ppts','ppts_decimal','waiver_position','waiver_budget_used'}}
def unused(s):
    """The names of the fields Sleeper sends with the teams and the games that nothing here reads, to see whether it ever says who has an automatic substitute. Names only, with any number in them taken out: a value could be private."""
    out={}
    def look(where,d,known=()):
        for k,v in (d or {}).items():
            if k in known: continue
            n=where+' '+re.sub(r'\d+','#',k); out[n]=out.get(n,False) or v not in(None,'',0,[],{})
            if k=="metadata" and isinstance(v,dict): look(n+' >',v)
    for M in s.match.values():
        for r in M or []: look('matchups',r,USED['matchups'])
    for r in s.rosters: look('rosters',r,USED['rosters']); look('rosters settings',r.get('settings'),USED['settings'])
    return [n+('' if full else ' (empty)') for n,full in sorted(out.items())]
def packed(d): return ' '.join(f'{k}:{store.text(float(v)) if isinstance(v,(int,float)) else v}' for k,v in sorted(d.items()) if v is not None and ' ' not in str(v))
class Season:
    def __init__(s,league,key,owners):
        s.l=league; s.id=league['league_id']; s.y=int(league['season']); s.key=key; s.owners=owners; s.out={}; s.players=set()
    def owner(s,u):
        if not u: return 'Ghost'
        h=hmac.new(s.key,u.encode(),hashlib.sha256).hexdigest()[:20]
        if h not in s.owners: raise SystemExit(f'{s.y}: a Sleeper account we do not know has a team. Ask the commissioner who it is, then add this row to data/owners.csv: {h},<manager>,member')
        return s.owners[h]
    def fetch(s):
        i=s.id; W=range(0,19)
        R=many([f'league/{i}/{x}' for x in('rosters','drafts','winners_bracket','losers_bracket','traded_picks')]+[f'league/{i}/matchups/{w}' for w in W]+[f'league/{i}/transactions/{w}' for w in W])
        s.rosters,s.drafts,s.win,s.lose,s.traded=R[:5]; s.match=dict(zip(W,R[5:24])); s.tx=dict(zip(W,R[24:43]))
        s.picks={d['draft_id']:p for d,p in zip(s.drafts or [],many([f'draft/{d["draft_id"]}/picks' for d in s.drafts or []]))}
    def P(s,p):
        if p in(None,'','0',0): return None
        s.players.add(str(p)); return str(p)
    def build(s):
        l=s.l; st=l['settings']; O=s.out; R=s.M={r['roster_id']:s.owner(r['owner_id']) for r in s.rosters}
        assert len(set(R.values()))==len(R),f'{s.y}: two teams have the same manager'
        ps=st['playoff_week_start']; rounds=lambda B:max((m['r'] for m in B or []),default=0)
        last=ps-1+max(rounds(s.win),rounds(s.lose)); done=st.get('last_scored_leg') or 0; final=l['status']=='complete'
        s.row=dict(season=s.y,platform='Sleeper',status='final' if final else 'live',teams=len(R),regular_weeks=ps-1,playoff_start=ps,playoff_teams=st['playoff_teams'],last_week=last,toilet_rule={0:'losers go through',1:'winners go through'}.get(st.get('playoff_type',0)),src=SRC)
        # settings
        G=[('league',k,v) for k,v in st.items()]+[('scoring',k,v) for k,v in (l['scoring_settings'] or {}).items()]
        slots={}
        for x in l['roster_positions']: slots[x]=slots.get(x,0)+1
        G+=[('slots',k,v) for k,v in slots.items()]+[('draft',k,v) for d in (s.drafts or [])[:1] for k,v in d['settings'].items()]
        O['settings']=[dict(section=a,key=k,value=store.text(float(v)) if isinstance(v,(int,float)) else v,src=SRC) for a,k,v in G if not k.startswith(('last_','daily_waivers_last','leg'))]
        # table
        num=lambda x,k:(x.get(k) or 0)+(x.get(k+'_decimal') or 0)/100
        # brackets
        O['brackets']=[]; stage={}
        for name,B in(('playoffs',s.win),('toilet bowl',s.lose)):
            top=rounds(B)
            for m in B or []:
                a,b=(R.get(m.get(k)) for k in('t1','t2')); src=lambda f:' '.join(f'{ {"w":"through from","l":"out of"}[k]} {v}' for k,v in (f or {}).items()) or None
                O['brackets'].append(dict(bracket=name,match=m['m'],round=m['r'],place=m.get('p'),a=a,b=b,advances=R.get(m.get('w')),other=R.get(m.get('l')),a_from=src(m.get('t1_from')),b_from=src(m.get('t2_from')),src=SRC))
                p=m.get('p'); g=('semi' if name=='playoffs' and not p else {1:'final',3:'third'}.get(p) if name=='playoffs' else {1:'toilet final',3:'toilet third'}.get(p,'toilet'))
                if a and b: stage[ps+m['r']-1,frozenset((a,b))]=g
        # weeks
        O['games'],O['scores'],O['lineups']=[],[],[]; S=[x for x in l['roster_positions'] if x not in('BN','IR','TAXI')]
        for w,M in s.match.items():
            M=M or []
            played=any(r.get('points') or r.get('custom_points') for r in M)
            by={}
            for r in M:
                if r.get('matchup_id'): by.setdefault(r['matchup_id'],[]).append(r)
                if not played: continue
                o=R[r['roster_id']]; c=r.get('custom_points'); raw=round(r.get('points') or 0,2)
                O['scores'].append(dict(week=w,manager=o,points=round(c,2) if c is not None else raw,sleeper_points=raw,overridden=c is not None and round(c,2)!=raw,src='commissioner' if c is not None and round(c,2)!=raw else SRC))
                pp=r.get('players_points') or {}; start=r.get('starters') or []; sp=r.get('starters_points') or []
                if len(sp)!=len(start): sp=[pp.get(p) for p in start]
                n=0
                for k,p in enumerate(start):
                    n+=1; O['lineups'].append(dict(week=w,manager=o,place=n,slot=S[k] if k<len(S) else '?',player=s.P(p),points=sp[k] if s.P(p) else 0,src=SRC))
                for p in sorted(x for x in r.get('players') or [] if x not in start): n+=1; O['lineups'].append(dict(week=w,manager=o,place=n,slot='BN',player=s.P(p),points=pp.get(p),src=SRC))
            for v in by.values():
                if len(v)!=2 or w>last: continue
                v.sort(key=lambda r:R[r['roster_id']]); a,b=(R[r['roster_id']] for r in v)
                pts=[(round(r['custom_points'],2) if r.get('custom_points') is not None else round(r.get('points') or 0,2)) if played else None for r in v]
                g='regular' if w<ps else stage.get((w,frozenset((a,b))))
                if g is None: raise SystemExit(f'{s.y} week {w}: {a} v {b} is not in either bracket')
                O['games'].append(dict(week=w,a=a,b=b,a_points=pts[0],b_points=pts[1],stage=g,status='final' if final or w<=done else 'provisional' if played else 'scheduled',src=SRC))
        # table, from the games. Sleeper's own totals are kept beside them
        pf,pa={o:0 for o in R.values()},{o:0 for o in R.values()}
        for g in O['games']:
            if g['stage']=='regular' and g['status']=='final':
                for o,x,z in((g['a'],g['a_points'],g['b_points']),(g['b'],g['b_points'],g['a_points'])): pf[o]+=x; pa[o]+=z
        T=sorted(s.rosters,key=lambda r:(-r['settings']['wins']-.5*r['settings'].get('ties',0),-round(pf[R[r['roster_id']]],2)))
        O['teams']=[dict(manager=(o:=R[r['roster_id']]),rank=i+1,wins=(q:=r['settings'])['wins'],losses=q['losses'],ties=q.get('ties',0),points_for=round(pf[o],2),points_against=round(pa[o],2),sleeper_points_for=num(q,'fpts'),sleeper_points_against=num(q,'fpts_against'),max_points=num(q,'ppts') or None,waiver_position=q.get('waiver_position'),budget_used=q.get('waiver_budget_used'),src=SRC) for i,r in enumerate(T)]
        # draft
        O['draft'],O['draft_picks']=[],[]; held={(p['round'],p['roster_id']):p['owner_id'] for p in s.traded or [] if int(p['season'])==s.y}
        for n,d in enumerate(s.drafts or [],1):
            O['draft'].append(dict(key=n,type=d['type'],status=d['status'],rounds=d['settings'].get('rounds'),started=stamp(d.get('start_time')),finished=stamp(d.get('last_picked')),pick_seconds=d['settings'].get('pick_timer'),src=SRC))
            P=s.picks[d['draft_id']] or []
            for p,o in zip(P,store.holders([(p['round'],p['draft_slot'],p['roster_id']) for p in P],held)):
                p['roster_id']=o
                m=p.get('metadata') or {}; O['draft_picks'].append(dict(pick=p['pick_no'],round=p['round'],slot=p['draft_slot'],manager=R[p['roster_id']],player=s.P(p['player_id']),player_name=f"{m.get('first_name','')} {m.get('last_name','')}".strip(),keeper=bool(p.get('is_keeper')),src=SRC))
        # transactions
        for k in('transactions','transaction_moves','transaction_picks','transaction_budget'): O[k]=[]
        acc={r['owner_id']:R[r['roster_id']] for r in s.rosters if r['owner_id']}; seen=set()
        for w,L in s.tx.items():
            for t in L or []:
                if t['transaction_id'] in seen: continue
                seen.add(t['transaction_id']); i=f"{s.y}-{hmac.new(s.key,t['transaction_id'].encode(),hashlib.sha256).hexdigest()[:10]}"; q=t.get('settings') or {}; note=(t.get('metadata') or {}).get('notes')
                O['transactions'].append(dict(tx=i,type={'free_agent':'free agent'}.get(t['type'],t['type']),status=t['status'],week=t['leg'],created=stamp(t['created']),updated=stamp(t.get('status_updated')),started_by=acc.get(t.get('creator')),bid=q.get('waiver_bid'),order=q.get('seq'),failure=note if t['status']!='complete' else None,src=SRC))
                for a,k in(('add','adds'),('drop','drops')):
                    for p,r in (t.get(k) or {}).items(): O['transaction_moves'].append(dict(tx=i,action=a,player=s.P(p),manager=R[r],src=SRC))
                for p in t.get('draft_picks') or []: O['transaction_picks'].append({'tx':i,'season':int(p['season']),'round':p['round'],'original':R[p['roster_id']],'from':R[p['previous_owner_id']],'to':R[p['owner_id']],'src':SRC})
                for b in t.get('waiver_budget') or []: O['transaction_budget'].append({'tx':i,'from':R[b['sender']],'to':R[b['receiver']],'amount':b['amount'],'src':SRC})
        O['traded_picks']=[{'season':int(p['season']),'round':p['round'],'original':R[p['roster_id']],'from':R[p['previous_owner_id']],'owner':R[p['owner_id']],'src':SRC} for p in s.traded or []]
        return s
    def champion(s):
        w=next((m for m in s.out['brackets'] if m['bracket']=='playoffs' and m['place']==1),{}); t=next((m for m in s.out['brackets'] if m['bracket']=='toilet bowl' and m['place']==1),{})
        if not w.get('advances'): return None
        toilet=t.get('advances')
        if not toilet and t:   # Sleeper stopped before the last game of 2020
            g=next((g for g in s.out['games'] if g['stage']=='toilet final' and g['status']=='final'),None)
            if g: lo,hi=sorted((g['a'],g['b']),key=lambda o:g['a_points'] if o==g['a'] else g['b_points']); toilet=lo if s.row['toilet_rule'].startswith('losers') else hi
        return dict(season=s.y,champion=w['advances'],toilet_bowl=toilet,src=SRC)
def changes(y,rows):
    """Scores of finished weeks that Sleeper has changed since we last looked. They are accepted while the season is live, and logged."""
    done={g['week'] for g in store.read('games',y) if g['status']=='final'}; new={(r['week'],r['manager']):r for r in rows}
    return [dict(date=dt.date.today().isoformat(),file=store.path('scores',y),key=f"week {r['week']} {r['manager']}",column='points',old=store.text(r['points']),new=store.text(new[k]['points']),reason='Sleeper changed the score after the week had finished.',source=new[k]['src'],approved_by='automatic')
        for r in store.read('scores',y) for k in[(r['week'],r['manager'])] if r['week'] in done and k in new and new[k]['points']!=r['points']]
def nfl(y,players,only=None):
    """The NFL schedule, statistics and projections of one season."""
    W=list(only or range(1,19)); sc=get(f'schedule/nfl/regular/{y}','https://api.sleeper.app/') or []
    sc=list({(g['week'],g['home']):g for g in sc}.values())   # Sleeper lists some old games twice
    store.write('nfl_games',[dict(week=g['week'],home=g['home'],away=g['away'],date=g.get('date'),status=g.get('status'),src='sleeper-nfl') for g in sc],y)
    R=many([f'{k}/nfl/regular/{y}/{w}' for w in W for k in('stats','projections')]); used=set()
    def fan(p): x=players.get(p); return bool(x and FANTASY&(set(x.get('fantasy_positions') or [])|{x.get('position')}))
    for n,w in enumerate(W):
        a,b=R[2*n] or {},R[2*n+1] or {}
        A={p:{k:v for k,v in d.items() if not k.startswith('pos_rank')} for p,d in a.items() if fan(p) and d.get('gp')}
        B={p:{k:v for k,v in d.items() if 'adp' not in k} for p,d in b.items() if fan(p) and d.get('pts_half_ppr')}
        for t,D in(('stats',A),('projections',B)):
            if D: store.write(t,[dict(player=p,stats=packed(d),src='sleeper-nfl') for p,d in D.items()],y,w); used|=set(D)
    return used
def player_teams(y,only=None):
    """Which NFL team each player in a line-up was on, week by week. Sleeper says so for anybody who was at a game. For the rest (a bye, an injury) it is worked out, and left out if it is not certain."""
    L={(r['week'],r['player']) for r in store.read('lineups',y) if r['player']}; W=sorted({w for w,_ in L}&set(only or range(1,19))); q='&'.join('position[]='+p for p in sorted(FANTASY))
    if not W: return
    R=many([(f'{k}/nfl/{y}/{w}?season_type=regular&{q}','https://api.sleeper.com/') for w in W for k in('stats','projections')]); old=store.read('player_teams',y)
    seen={(r['week'],r['player']):r['team'] for r in old if r['src']=='sleeper-nfl' and r['week'] not in W}; hint={(r['week'],r['player']):r['team'] for r in old if r['src']!='sleeper-nfl'}
    for n,w in enumerate(W):
        for D,X in((seen,R[2*n]),(hint,R[2*n+1])): D.update({(w,r['player_id']):r['team'] for r in X or [] if r.get('team')})
    out=[]
    for w,p in L:
        t=seen.get((w,p)); src='sleeper-nfl'
        if not t:
            near=[next((seen[i,p] for i in I if (i,p) in seen),None) for I in(range(w-1,0,-1),range(w+1,19))]; src='nfl-teams'
            t=near[0] if near[0]==near[1] else hint.get((w,p)) if hint.get((w,p)) in near else None
        if t: out.append(dict(week=w,player=p,team=t,src=src))
    store.write('player_teams',out,y)
def player_rows(players,ids):
    out=[]
    for i in sorted(ids):
        p=players.get(i) or {}; n=p.get('full_name') or f"{p.get('first_name','')} {p.get('last_name','')}".strip() or i; num=lambda k:int(p[k]) if str(p.get(k) or '').isdigit() else None
        out.append(dict(player=i,name=n,position=p.get('position'),positions=' '.join(p.get('fantasy_positions') or []) or None,nfl_team=p.get('team'),number=num('number'),status=p.get('status'),birth_date=p.get('birth_date') or None,rookie_year=int(r) if str(r:=(p.get('metadata') or {}).get('rookie_year') or '').isdigit() and int(r)>1900 else None,years_exp=num('years_exp'),college=p.get('college') or None,high_school=p.get('high_school') or None,height=p.get('height') or None,weight=num('weight'),gsis_id=(p.get('gsis_id') or '').strip() or None,espn_id=store.text(p.get('espn_id')) or None,src='sleeper-nfl'))
    return out
def main():
    a=argparse.ArgumentParser(); a.add_argument('--all',action='store_true'); a.add_argument('--nfl-from',type=int); a=a.parse_args()
    lid=os.environ.get('SLEEPER_LEAGUE_ID'); lid or sys.exit('Set SLEEPER_LEAGUE_ID first.')
    L=chain(lid); key=L[0]['league_id'].encode(); owners={r['owner_key']:r['manager'] for r in store.read('owners')}
    have={r['season']:r for r in store.read('seasons')}; champs={r['season']:r for r in store.read('champions')}; locked={f['file'].split('/')[1] for f in store.read('locks') if f['file'].startswith('seasons/')}
    for l in L[-1:]:   # a new season waits until its first week has been scored
        if int(l['season']) not in have and not l['settings'].get('last_scored_leg'): print(l['season'],'has not started yet'); L=L[:-1]
    todo=[l for l in L if a.all or str(l['season']) not in locked]
    players=get('players/nfl'); state=get('state/nfl'); ids=set(); diff=[]; logged=[]
    for l in todo:
        s=Season(l,key,owners); s.fetch(); s.build(); print(s.y,'fields not used:',', '.join(unused(s)) or 'none'); lock=str(s.y) in locked
        for t,rows in s.out.items():
            if lock:
                C=[c[0] for c in store.cols(t)]; f=lambda R:sorted(tuple(store.text(r.get(c)) for c in C) for r in R); x,y=f(store.read(t,s.y)),f(rows)
                if x!=y: diff.append((s.y,t,[r for r in x if r not in y][:5],[r for r in y if r not in x][:5]))
            else:
                if t=='scores': logged+=changes(s.y,rows)
                store.write(t,rows,s.y)
        ids|=s.players
        if not lock:
            have[s.y]=s.row; c=s.champion()
            if c: champs[s.y]=c
        print(s.y,'compared' if lock else 'written',{k:len(v) for k,v in s.out.items()})
    if logged: C={tuple(r[k] for k in('date','file','key','column')):r for r in store.read('corrections')+logged}; store.write('corrections',C.values()); print(len(logged),'earlier scores changed, see corrections.csv')
    store.write('seasons',have.values()); store.write('champions',champs.values())
    live=[int(l['season']) for l in todo if str(l['season']) not in locked]
    span=range(a.nfl_from,int(L[-1]['season'])+1) if a.nfl_from else live
    for y in span:
        now=int(state['season'])==y and state.get('season_type')=='regular'; wk=state.get('week') or 18
        only=None if a.nfl_from or not now else [w for w in range(max(1,wk-2),min(18,wk+1)+1)]
        ids|=nfl(y,players,only); player_teams(y,only)
        print(y,'NFL statistics')
    old={r['player']:r for r in store.read('players')}
    old.update({r['player']:r for r in player_rows(players,ids|{k for k in old if k in players})}); store.write('players',old.values())
    for y,t,x,z in diff: print(f'\nCHANGED ON SLEEPER, NOT APPLIED: {y} {t}\n  ours   {x}\n  theirs {z}')
    if diff: print('\nFinished seasons are locked. To accept one of these, follow "Correcting a finished season" in data/README.md.'); sys.exit(3)
if __name__=='__main__': main()
